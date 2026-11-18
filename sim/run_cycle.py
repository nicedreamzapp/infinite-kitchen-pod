#!/usr/bin/env python3
"""Mini Cell digital twin, Phase 0.

Two 6-axis arms on one 7 ft rail cook, plate and wash one plate (steak, asparagus, mash) in a
MuJoCo scene of the 8 ft x 3.5 ft cell. Motion is kinematic (IK to taught station points);
the rail lease scheduler from the design doc is enforced for real, and MuJoCo's collision
checker between the two arms is the independent referee.

  python run_cycle.py                     one plate: log, renders/cycle.mp4, renders/cell-overview.png
  python run_cycle.py --service 30        continuous service for 30 simulated minutes, numbers only
  python run_cycle.py --service 30 --interval 90
  python run_cycle.py --overview          just the labeled overview still (and the web copies)
"""
import argparse
import functools
import math
import os
import sys
import time

import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_cell import (IN, STATIONS, st_world, COUNTER_TOP, ZONE_C, ZONE_D, BAND, SEG_IN, N_SEG,
                        CARRIAGE_HALF, N_POOL, TURNTABLE_R, WINDOW_TRAY_TRAVEL, W, build)  # noqa: E402

XML = os.path.join(HERE, "cell.xml")
RENDERS = os.path.join(HERE, "renders")

DT = 0.05            # control tick, seconds
CARRIAGE_V = 0.5     # m/s along the rail
TOOL_V = 0.45        # m/s cartesian tool speed
TOOL_V_SLOW = 0.2    # final approach
TUCK_T = 1.2         # seconds to fold / unfold
GRASP_T = 0.7        # seconds to close or open the gripper
LIFT = 0.16          # approach height above a pick or place point
MIN_GAP = SEG_IN * IN            # carriages may never be closer than one 12 in segment, center to center
LEASE_HALF = MIN_GAP / 2         # a carriage leases every segment under a 12 in footprint (wider than the 250 mm carriage),
                                 # so two carriages holding disjoint leases are always MIN_GAP apart center to center
TUCK_Q = np.array([0.0, -0.2, 2.8, 0.0, 0.54, 0.0])   # folded above the rail
REST_Q = np.array([0.0, 0.6, 1.5, 0.0, 1.0, 0.0])     # IK posture bias
HOME_X = {"C": 24.0 * IN, "D": 78.0 * IN}
HOLD_OFFSET = {"C": np.array([0, 0, -0.018]), "D": np.array([0, 0, -0.008])}

SEAR_SIDE = 75.0     # seconds per side on the broiler (design: 60 to 90)
GRILL_TOTAL = 150.0
DISHWASHER_T = 150.0 # 2.5 minute high temp cycle
MASH_DELAY = 15.0    # turntable index + mash dispense after the plate lands (design: t = 15)
EAT_T = 60.0         # customer time before the plate comes back through the return slot (service mode)

DOWN = np.array([0.0, 0.0, -1.0])
FWD = np.array([0.0, -1.0, 0.0])    # toward the glass


def smooth(s):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(s, 0.0), 1.0))


def rz(yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def quat_from_yaw_roll(yaw, roll):
    qz = np.array([math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)])
    qx = np.array([math.cos(roll / 2), math.sin(roll / 2), 0, 0])
    out = np.zeros(4)
    mujoco.mju_mulQuat(out, qz, qx)
    return out


# ----------------------------------------------------------------------------------------------
# Scene: model, data, object puppetry
# ----------------------------------------------------------------------------------------------
class Obj:
    def __init__(self, scene, name):
        self.name = name
        self.scene = scene
        self.bid = scene.model.body(name).id
        self.qadr = scene.model.jnt_qposadr[scene.model.body_jntadr[self.bid]]
        self.pos = scene.data.qpos[self.qadr:self.qadr + 3].copy()
        self.yaw = 0.0
        self.roll = 0.0
        self.parent = None       # None | ("tool", Arm) | ("body", body_id) | ("obj", Obj)
        self.offset = np.zeros(3)
        self.children = []
        self.washed = False

    def attach(self, parent, offset=None):
        self.detach()
        self.parent = parent
        self.offset = np.zeros(3) if offset is None else np.asarray(offset, float)
        if parent[0] == "obj":
            parent[1].children.append(self)

    def detach(self):
        if self.parent and self.parent[0] == "obj":
            self.parent[1].children.remove(self)
        self.parent = None

    def hide(self):
        self.detach()
        self.pos = np.array([-5.0, 0.0, -5.0])

    def resolve(self):
        if self.parent is None:
            return
        kind, ref = self.parent
        if kind == "tool":
            self.pos = ref.tool_pos() + self.offset
        elif kind == "body":
            d = self.scene.data
            R = d.xmat[ref].reshape(3, 3)
            self.pos = d.xpos[ref] + R @ self.offset
            self.yaw = math.atan2(R[1, 0], R[0, 0])
        elif kind == "obj":
            ref.resolve()
            self.pos = ref.pos + rz(ref.yaw) @ self.offset
            self.yaw = ref.yaw

    def write(self):
        q = self.scene.data.qpos
        q[self.qadr:self.qadr + 3] = self.pos
        q[self.qadr + 3:self.qadr + 7] = quat_from_yaw_roll(self.yaw, self.roll)


class Scene:
    def __init__(self):
        if not os.path.exists(XML):
            with open(XML, "w") as f:
                f.write(build())
        self.model = mujoco.MjModel.from_xml_path(XML)
        self.data = mujoco.MjData(self.model)
        self.scratch = mujoco.MjData(self.model)
        m = self.model
        self.objs = {}
        for name in [f"plate{i}" for i in range(N_POOL + 1)] + [f"steak{i}" for i in range(N_POOL)] + \
                    [f"basket{i}" for i in range(N_POOL + 1)] + [f"asparagus{i}" for i in range(N_POOL + 1)] + \
                    [f"mash{i}" for i in range(N_POOL)] + [f"butter{i}" for i in range(N_POOL)]:
            self.objs[name] = Obj(self, name)
        self.turntable_bid = m.body("turntable").id
        self.turntable_qadr = m.jnt_qposadr[m.joint("turntable_j").id]
        self.tray_bid = m.body("window_tray").id
        self.tray_qadr = m.jnt_qposadr[m.joint("window_tray_j").id]
        self.armC_bodies = self._subtree("carriageC")
        self.armD_bodies = self._subtree("carriageD")

    def _subtree(self, root):
        m = self.model
        rid = m.body(root).id
        out = set()
        for b in range(m.nbody):
            k = b
            while k != 0:
                if k == rid:
                    out.add(b)
                    break
                k = m.body_parentid[k]
        return out

    def geom_alpha(self, geom, a):
        self.model.geom_rgba[self.model.geom(geom).id, 3] = a

    def geom_color(self, geom, rgb):
        self.model.geom_rgba[self.model.geom(geom).id, :3] = rgb

    def forward(self):
        mujoco.mj_kinematics(self.model, self.data)
        for o in self.objs.values():
            o.resolve()
        for o in self.objs.values():
            o.write()
        mujoco.mj_forward(self.model, self.data)

    def arm_contacts(self):
        """Contacts between arm C (carriage + links) and arm D. The only collision pairs enabled in the model."""
        d, m = self.data, self.model
        n = 0
        for i in range(d.ncon):
            c = d.contact[i]
            b1, b2 = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
            if (b1 in self.armC_bodies and b2 in self.armD_bodies) or (b2 in self.armC_bodies and b1 in self.armD_bodies):
                n += 1
        return n


# ----------------------------------------------------------------------------------------------
# IK
# ----------------------------------------------------------------------------------------------
class ArmIK:
    def __init__(self, scene, prefix):
        m = scene.model
        self.scene = scene
        self.jids = [m.joint(f"{prefix}_j{k}").id for k in range(1, 7)]
        self.qadr = np.array([m.jnt_qposadr[j] for j in self.jids])
        self.dadr = np.array([m.jnt_dofadr[j] for j in self.jids])
        self.lo = m.jnt_range[self.jids, 0]
        self.hi = m.jnt_range[self.jids, 1]
        self.site = m.site(f"{prefix}_tool").id
        self.rail_qadr = m.jnt_qposadr[m.joint(f"rail{prefix}").id]

    def fk(self, q, cx, data=None):
        d = data or self.scene.scratch
        d.qpos[self.rail_qadr] = cx
        d.qpos[self.qadr] = q
        mujoco.mj_kinematics(self.scene.model, d)
        mujoco.mj_comPos(self.scene.model, d)
        return d.site_xpos[self.site].copy(), d.site_xmat[self.site].reshape(3, 3).copy()

    def solve(self, q0, cx, target, zdir=DOWN, iters=80):
        m = self.scene.model
        d = self.scene.scratch
        q = np.clip(np.array(q0, float), self.lo, self.hi)
        jacp = np.zeros((3, m.nv))
        jacr = np.zeros((3, m.nv))
        err = 1.0
        for it in range(iters):
            p, R = self.fk(q, cx, d)
            e_pos = target - p
            z = R[:, 2]
            e_rot = np.cross(z, zdir)
            err = np.linalg.norm(e_pos)
            if err < 5e-4 and np.linalg.norm(e_rot) < 0.05:
                break
            mujoco.mj_jacSite(m, d, jacp, jacr, self.site)
            J = np.vstack([jacp[:, self.dadr], 0.3 * jacr[:, self.dadr]])
            e = np.concatenate([e_pos, 0.3 * e_rot])
            lam = 0.02 if err > 0.05 else 0.005
            JJt = J @ J.T + lam * np.eye(6)
            dq = J.T @ np.linalg.solve(JJt, e)
            # posture bias in the nullspace keeps the elbow up and the wrist rolls near zero
            Jp = J.T @ np.linalg.solve(JJt, J)
            dq += (np.eye(6) - Jp) @ (0.04 * (REST_Q - q))
            step = np.clip(dq, -0.25, 0.25)
            q = np.clip(q + step, self.lo, self.hi)
        return q, err


# ----------------------------------------------------------------------------------------------
# Rail lease scheduler (design doc section 3)
# ----------------------------------------------------------------------------------------------
class Rail:
    def __init__(self, cell):
        self.cell = cell
        self.seg_owner = [None] * N_SEG
        self.plating = None
        self.last_plating = None
        self.handoffs = 0
        self.waits = 0
        self.wait_time = 0.0
        self.band_segs = set(range(int(BAND[0] // SEG_IN), int(math.ceil(BAND[1] / SEG_IN))))

    @staticmethod
    def segs_for_span(x0, x1):
        a = int(math.floor(min(x0, x1) / (SEG_IN * IN)))
        b = int(math.floor(max(x0, x1) / (SEG_IN * IN)))
        return set(range(max(0, a), min(N_SEG - 1, b) + 1))

    def occupied(self, x):
        return self.segs_for_span(x - LEASE_HALF, x + LEASE_HALF)

    def path_segs(self, arm, x_from, x_to):
        segs = self.segs_for_span(min(x_from, x_to) - LEASE_HALF, max(x_from, x_to) + LEASE_HALF)
        # one buffer segment beyond the destination, in the direction of travel, unless that segment lies past
        # the arm's own zone: the mechanical end stop at the zone limit is the buffer there, and leasing a segment
        # the carriage can never enter would only block the other arm's home (and can deadlock the cell)
        seg_len = SEG_IN * IN
        if x_to > x_from:
            b = min(N_SEG - 1, max(segs) + 1)
            if b * seg_len < arm.zone[1] * IN:
                segs.add(b)
        elif x_to < x_from:
            b = max(0, min(segs) - 1)
            if (b + 1) * seg_len > arm.zone[0] * IN:
                segs.add(b)
        return segs

    def other(self, arm):
        return self.cell.arms["D" if arm.name == "C" else "C"]

    def can_grant_segs(self, arm, segs):
        for s in segs:
            if self.seg_owner[s] not in (None, arm.name):
                return False, f"seg {s} held by {self.seg_owner[s]}"
        # band rule: a rail lease inside the shared band needs the other arm tucked or out of the band
        if segs & self.band_segs:
            o = self.other(arm)
            o_in_band = bool(self.occupied(o.cx) & self.band_segs)
            if o_in_band and not o.tucked:
                return False, f"{o.name} is reaching inside the band"
        return True, ""

    def grant_segs(self, arm, segs):
        for s in segs:
            self.seg_owner[s] = arm.name

    def release_unused(self, arm):
        keep = self.occupied(arm.cx)
        for s in range(N_SEG):
            if self.seg_owner[s] == arm.name and s not in keep:
                self.seg_owner[s] = None
        for s in keep:
            self.seg_owner[s] = arm.name

    def can_grant_plating(self, arm):
        if self.plating not in (None, arm.name):
            return False, f"plating held by {self.plating}"
        o = self.other(arm)
        if not o.tucked and bool(self.occupied(o.cx) & self.band_segs):
            return False, f"{o.name} not tucked inside the band"
        return True, ""

    def grant_plating(self, arm):
        if self.plating == arm.name:
            return
        self.plating = arm.name
        if self.last_plating and self.last_plating != arm.name:
            self.handoffs += 1
            self.cell.log(f"LEASE plating handoff {self.last_plating} -> {arm.name}")
        else:
            self.cell.log(f"LEASE plating -> {arm.name}")
        self.last_plating = arm.name

    def release_plating(self, arm):
        if self.plating == arm.name:
            self.plating = None
            self.cell.log(f"LEASE plating released by {arm.name}")

    def status(self):
        segs = "".join((o or ".") for o in self.seg_owner)
        return f"segs[{segs}] plating={self.plating or '-'}"


# ----------------------------------------------------------------------------------------------
# Arm controller: generator based motion primitives
# ----------------------------------------------------------------------------------------------
class Arm:
    def __init__(self, cell, name, zone):
        self.cell = cell
        self.scene = cell.scene
        self.name = name
        self.ik = ArmIK(self.scene, name)
        self.zone = zone
        self.zone_lo = zone[0] * IN + CARRIAGE_HALF[0]
        self.zone_hi = zone[1] * IN - CARRIAGE_HALF[0]
        self.cx = HOME_X[name]
        self.q = TUCK_Q.copy()
        self.tucked = True
        self.held = []
        self.job = None
        self.job_name = ""
        self.action = "idle"
        self.waiting = False
        self.dwelling = False
        self.busy_time = 0.0
        self.wait_time = 0.0
        self.pending = []        # [(ready_t, order, name, fn, gate, repeat)]
        self.ik_misses = 0

    # --- state ---
    def tool_pos(self):
        return self.scene.data.site_xpos[self.ik.site].copy()

    def apply(self):
        d = self.scene.data
        d.qpos[self.ik.rail_qadr] = self.cx
        d.qpos[self.ik.qadr] = self.q

    def hold(self, obj, offset=None):
        obj.attach(("tool", self), HOLD_OFFSET[self.name] if offset is None else offset)
        self.held.append(obj)

    def release(self):
        for o in self.held:
            o.detach()
        self.held = []

    def at_home(self):
        return abs(self.cx - HOME_X[self.name]) < 1e-3

    # --- primitives ---
    def say(self, text):
        self.action = text
        self.cell.log(f"{self.name}  {text}")

    def dwell(self, seconds):
        n = max(1, int(round(seconds / DT)))
        self.dwelling = True
        for _ in range(n):
            yield
        self.dwelling = False

    def move_joints(self, q_target, duration):
        q0 = self.q.copy()
        n = max(1, int(round(duration / DT)))
        for i in range(1, n + 1):
            self.q = q0 + smooth(i / n) * (q_target - q0)
            yield

    def tuck(self):
        if not self.tucked:
            yield from self.move_joints(TUCK_Q, TUCK_T)
            self.tucked = True

    def goto(self, pos, zdir=DOWN, speed=TOOL_V):
        pos = np.asarray(pos, float)
        q_t, err = self.ik.solve(REST_Q if self.tucked else self.q, self.cx, pos, zdir)
        if err > 0.005:
            self.ik_misses += 1
            self.cell.log(f"IK miss {self.name}: {err * 1000:.1f} mm short of {np.round(pos, 3)}")
        p0 = self.tool_pos()
        dist = float(np.linalg.norm(pos - p0))
        dur = max(0.35, dist / speed)
        if self.tucked:
            dur = max(dur, TUCK_T)
        self.tucked = False
        yield from self.move_joints(q_t, dur)

    def wait_until(self, cond, reason):
        if cond():
            return
        self.waiting = True
        self.cell.log(f"WAIT {self.name} for {reason}")
        t0 = self.cell.t
        while not cond():
            yield
        self.waiting = False
        self.cell.log(f"GO   {self.name} after {self.cell.t - t0:.1f}s ({reason})")

    def travel(self, x_target):
        """Tuck, take rail leases for the path plus one buffer segment, drive, release what is not occupied."""
        x_target = float(np.clip(x_target, self.zone_lo, self.zone_hi))
        if abs(x_target - self.cx) < 0.01:
            return
        yield from self.tuck()
        rail = self.cell.rail
        segs = rail.path_segs(self, self.cx, x_target)
        ok, why = rail.can_grant_segs(self, segs)
        if not ok:
            rail.waits += 1
            self.waiting = True
            self.cell.log(f"WAIT {self.name} rail segs {sorted(segs)}: {why}")
            t0 = self.cell.t
            while not ok:
                yield
                ok, why = rail.can_grant_segs(self, segs)
            rail.wait_time += self.cell.t - t0
            self.waiting = False
            self.cell.log(f"GO   {self.name} rail segs {sorted(segs)} after {self.cell.t - t0:.1f}s")
        rail.grant_segs(self, segs)
        x0 = self.cx
        n = max(1, int(round(abs(x_target - x0) / CARRIAGE_V / DT)))
        for i in range(1, n + 1):
            self.cx = x0 + smooth(i / n) * (x_target - x0)
            yield
        rail.release_unused(self)

    def take_plating(self):
        rail = self.cell.rail
        ok, why = rail.can_grant_plating(self)
        if not ok:
            rail.waits += 1
            self.waiting = True
            self.cell.log(f"WAIT {self.name} plating lease: {why}")
            t0 = self.cell.t
            while not ok:
                yield
                ok, why = rail.can_grant_plating(self)
            rail.wait_time += self.cell.t - t0
            self.waiting = False
            self.cell.log(f"GO   {self.name} plating lease after {self.cell.t - t0:.1f}s")
        rail.grant_plating(self)

    def drop_plating(self):
        self.cell.rail.release_plating(self)

    def reach_station(self, pos):
        """Drive the carriage so the station point is in comfortable reach."""
        x = float(np.clip(pos[0], self.zone_lo, self.zone_hi))
        if abs(x - self.cx) > 0.03:
            yield from self.travel(x)

    def pick(self, obj, pos, zdir=DOWN, approach=None):
        pos = np.asarray(pos, float)
        approach = np.array([0, 0, LIFT]) if approach is None else np.asarray(approach, float)
        yield from self.reach_station(pos)
        yield from self.goto(pos + approach, zdir)
        yield from self.goto(pos, zdir, TOOL_V_SLOW)
        yield from self.dwell(GRASP_T)
        self.hold(obj)
        yield from self.goto(pos + approach, zdir, TOOL_V_SLOW)

    def place(self, pos, zdir=DOWN, approach=None, keep=False):
        pos = np.asarray(pos, float)
        approach = np.array([0, 0, LIFT]) if approach is None else np.asarray(approach, float)
        yield from self.reach_station(pos)
        yield from self.goto(pos + approach, zdir)
        yield from self.goto(pos, zdir, TOOL_V_SLOW)
        yield from self.dwell(GRASP_T)
        held = list(self.held)
        if not keep:
            self.release()
        yield from self.goto(pos + approach, zdir, TOOL_V_SLOW)
        return held

    def go_home(self):
        yield from self.travel(HOME_X[self.name])
        yield from self.tuck()

    # --- scheduling ---
    def add_job(self, ready_t, order, name, fn, gate=None, repeat=False):
        self.pending.append((ready_t, order, name, fn, gate or (lambda: True), repeat))

    def tick(self):
        if self.job is None:
            t = self.cell.t
            ready = [p for p in self.pending if p[0] <= t and p[4]()]
            if ready:
                ready.sort(key=lambda p: p[0])
                p = ready[0]
                self.pending.remove(p)
                self.job_name = p[2]
                self.job = p[3]()
                self.job_spec = p
            elif not self.at_home() or not self.tucked:
                self.job_name = "home"
                self.job = self.go_home()
                self.action = "returning home"
        if self.job is not None:
            try:
                next(self.job)
            except StopIteration:
                self.job = None
                self.action = "idle"
                self.waiting = False
                spec = getattr(self, "job_spec", None)
                if spec is not None and spec[5] and self.job_name != "home":
                    self.pending.append((self.cell.t, None, spec[2], spec[3], spec[4], True))
                self.job_name = ""
                self.job_spec = None
            if self.job is not None and not self.waiting:
                self.busy_time += DT
            elif self.waiting:
                self.wait_time += DT
        self.apply()


# ----------------------------------------------------------------------------------------------
# The cell: stations state, orders, jobs, background animations, metrics
# ----------------------------------------------------------------------------------------------
class Order:
    counter = 0

    def __init__(self, t):
        Order.counter += 1
        self.n = Order.counter
        self.t0 = t
        self.steak = self.basket = self.asparagus = self.plate = self.mash = self.butter = None
        self.lane = self.bslot = None
        self.steak_on = None
        self.steak_off = None
        self.mash_done = False
        self.plated = False
        self.served = None


class Cell:
    def __init__(self, scene, quiet=False):
        self.scene = scene
        self.quiet = quiet
        self.t = 0.0
        self.lines = []
        self.rail = Rail(self)
        self.arms = {"C": Arm(self, "C", ZONE_C), "D": Arm(self, "D", ZONE_D)}
        self.anims = []
        self.collision_ticks = 0
        self.min_gap = 9.0
        self.T = COUNTER_TOP
        o = scene.objs
        # pools and station state
        self.free_plates = [o[f"plate{i}"] for i in range(N_POOL)]       # visual bodies
        self.clean_stack = [o[f"plate{i}"] for i in range(N_POOL)]       # bottom to top on the drying rack
        self.free_steaks = [o[f"steak{i}"] for i in range(N_POOL)]
        self.free_baskets = [(o[f"basket{i}"], o[f"asparagus{i}"]) for i in range(N_POOL)]
        self.free_mash = [o[f"mash{i}"] for i in range(N_POOL)]
        self.free_butter = [o[f"butter{i}"] for i in range(N_POOL)]
        for i in range(N_POOL):
            o[f"asparagus{i}"].attach(("obj", o[f"basket{i}"]), [0, 0, 0.012])
        o[f"asparagus{N_POOL}"].hide()
        self.lanes = {k: None for k in ["lane1", "lane2", "lane3", "lane4"]}
        self.bslots = {k: None for k in ["bslot1", "bslot2"]}
        self.turntable_plate = None
        self.turntable_angle = 0.0
        self.tray_plate = None
        self.tray_pos = 0.0
        self.tray_busy = False
        self.chute = [o[f"plate{N_POOL}"]]                               # a dirty plate already came back
        self.dirty_shelf = [o[f"basket{N_POOL}"]]                        # last order's basket on the shelf
        self.rack = []                                                   # dirty objects on the loading rack
        self.washing = []                                                # objects inside the machine, running
        self.done_inside = []                                            # washed, waiting to be pulled out
        self.wash_end = None
        self.wash_runs = 0
        self.clean_baskets = []
        self.orders = []
        self.served = []
        self.steak_overdwell_max = 0.0
        self.rack_cap = 4

    def log(self, msg):
        line = f"t={self.t:7.1f}s  {msg}"
        self.lines.append(line)
        if not self.quiet:
            print(line)

    def pt(self, name, dz=0.0, dx=0.0, dy=0.0):
        x, y, z = st_world(name)
        return np.array([x + dx, y + dy, z + dz])

    # --- stations as helpers ---
    def turntable_point(self, local_offset):
        """World point for an offset in the plate frame on the turntable (rotates with the table)."""
        c = self.pt("turntable", dz=0.012)
        return c + rz(self.turntable_angle) @ np.asarray(local_offset, float)

    def nozzle_offset(self, which):
        """Plate-frame offset of the mash or butter nozzle at the current turntable angle."""
        tx, ty, _ = st_world("turntable")
        nx = tx + (-0.07 if which == "mash" else 0.07)
        ny = ty + 0.04
        return rz(-self.turntable_angle) @ np.array([nx - tx, ny - ty, 0.0])

    # --- background animations ---
    def anim_turntable(self, delta, seconds=2.0):
        a0 = self.turntable_angle
        n = max(1, int(seconds / DT))
        for i in range(1, n + 1):
            self.turntable_angle = a0 + smooth(i / n) * delta
            yield

    def anim_mash(self, order):
        """Index the turntable under the mash nozzle, drop a portion, index on (design: t = 15 s)."""
        plate = order.plate
        yield from self.anim_turntable(2 * math.pi / 3)
        if not self.free_mash:
            return
        mash = self.free_mash.pop(0)
        order.mash = mash
        x, y, z = st_world("turntable")
        top = np.array([x - 0.07, y + 0.04, self.T + 0.10])
        land = np.array([x - 0.07, y + 0.04, self.T + 0.012 + 0.024 + 0.02])
        mash.detach()
        n = int(1.0 / DT)
        for i in range(1, n + 1):
            mash.pos = top + (i / n) * (land - top)
            yield
        mash.attach(("obj", plate), rz(-plate.yaw) @ (land - plate.pos))
        self.log("STATION mash dispensed 150 g")
        yield from self.anim_turntable(2 * math.pi / 3)
        order.mash_done = True

    def anim_butter(self, order):
        if not self.free_butter or order.steak is None:
            return
        b = self.free_butter.pop(0)
        order.butter = b
        x, y, z = st_world("turntable")
        top = np.array([x + 0.07, y + 0.04, self.T + 0.08])
        land = order.steak.pos + np.array([0, 0, 0.023])
        b.detach()
        n = int(0.6 / DT)
        for i in range(1, n + 1):
            b.pos = top + (i / n) * (land - top)
            yield
        b.attach(("obj", order.steak), [0, 0, 0.023])
        self.log("STATION butter puck dropped on the steak")

    def anim_tray(self, order, eat_time):
        """Tray slides out to the customer, plate leaves, tray returns; later the plate comes back down the chute."""
        self.tray_busy = True
        n = int(2.0 / DT)
        for i in range(1, n + 1):
            self.tray_pos = smooth(i / n) * WINDOW_TRAY_TRAVEL
            yield
        yield from self.wait(1.5)
        plate = self.tray_plate
        self.tray_plate = None
        order.served = self.t
        self.served.append(order)
        self.log(f"SERVED order {order.n} at the window ({self.t - order.t0:.0f}s after it was placed)")
        # the customer takes the plate; the food is gone, the plate comes back dirty later
        for ch in list(plate.children):
            for g in list(ch.children):
                g.hide()
            ch.hide()
        plate.hide()
        self.recycle_food(order)
        for i in range(1, n + 1):
            self.tray_pos = (1 - smooth(i / n)) * WINDOW_TRAY_TRAVEL
            yield
        self.tray_busy = False
        if eat_time is None:
            self.free_plates.append(plate)
            return
        yield from self.wait(eat_time)
        yield from self.anim_return(plate)

    def anim_return(self, plate):
        top = self.pt("chute_top", dz=0.08)
        land = self.pt("chute_land", dz=0.004)
        plate.detach()
        plate.yaw = 0.0
        n = int(1.5 / DT)
        for i in range(1, n + 1):
            plate.pos = top + smooth(i / n) * (land - top)
            yield
        self.chute.append(plate)
        self.log("STATION dirty plate came back down the return chute")

    def anim_wash(self):
        self.wash_end = self.t + DISHWASHER_T
        self.wash_runs += 1
        self.log(f"STATION dishwasher started ({len(self.washing)} items, {DISHWASHER_T:.0f}s)")
        inside = self.pt("dw_inside")
        for k, obj in enumerate(self.washing):
            obj.detach()
            obj.pos = inside + np.array([0, 0, 0.02 * k])
        yield from self.wait(DISHWASHER_T)
        for obj in self.washing:
            obj.washed = True
            self.done_inside.append(obj)
        self.washing = []
        self.wash_end = None
        self.log("STATION dishwasher done (180F rinse), ready to unrack")

    def wait(self, seconds):
        for _ in range(max(1, int(seconds / DT))):
            yield

    def start_anim(self, gen):
        self.anims.append(gen)

    # --- cook arm jobs ---
    def c_basket_to_grill(self, order):
        C = self.arms["C"]

        def job():
            slot = next(k for k, v in self.bslots.items() if v is None)
            basket, asp = self.free_baskets.pop(0)
            order.basket, order.asparagus, order.bslot = basket, asp, slot
            self.bslots[slot] = order
            C.say(f"order {order.n}: basket from cold drawer to {slot}")
            yield from C.pick(basket, basket.pos.copy())
            yield from C.place(self.pt(slot, dz=0.003))
            order.basket_on = self.t
        return job

    def c_steak_to_grill(self, order):
        C = self.arms["C"]

        def job():
            lane = next(k for k, v in self.lanes.items() if v is None)
            steak = self.free_steaks.pop(0)
            order.steak, order.lane = steak, lane
            self.lanes[lane] = order
            C.say(f"order {order.n}: bag from bath, slit, steak to {lane}")
            yield from C.pick(steak, steak.pos.copy())
            s = self.pt("slitter", dz=0.08)
            yield from C.goto(s + np.array([-0.07, 0, 0.0]))
            yield from C.goto(s + np.array([0.07, 0, 0.0]), speed=0.15)
            self.scene.geom_alpha(f"{steak.name}_bag", 0.0)
            self.log("STATION bag slit open on the fixed blade")
            yield from C.place(self.pt(lane, dz=0.015))
            order.steak_on = self.t
            self.log(f"STATION {lane}: steak on at 980F, {SEAR_SIDE:.0f}s per side")
        return job

    def c_flip(self, order):
        C = self.arms["C"]

        def job():
            C.say(f"order {order.n}: flip steak and basket")
            steak = order.steak
            p = self.pt(order.lane, dz=0.015)
            yield from C.pick(steak, p)
            n = int(0.8 / DT)
            for i in range(1, n + 1):
                steak.roll = smooth(i / n) * math.pi
                yield
            self.scene.geom_color(f"{steak.name}_meat", [0.40, 0.20, 0.12])   # seared side now up
            yield from C.place(p)
            basket = order.basket
            pb = self.pt(order.bslot, dz=0.003)
            yield from C.pick(basket, pb)
            for i in range(1, n + 1):
                basket.roll = smooth(i / n) * math.pi
                yield
            basket.roll = 0.0
            yield from C.place(pb)
        return job

    def c_plate(self, order):
        C = self.arms["C"]

        def job():
            steak = order.steak
            overdwell = self.t - (order.steak_on + GRILL_TOTAL)
            self.steak_overdwell_max = max(self.steak_overdwell_max, overdwell)
            C.say(f"order {order.n}: steak off {order.lane}, to the plate (cooked tongs)")
            yield from C.pick(steak, self.pt(order.lane, dz=0.015))
            self.lanes[order.lane] = None
            order.steak_off = self.t
            yield from C.tuck()
            yield from C.take_plating()
            land = self.turntable_point([0.0, -0.055, 0.027])
            yield from C.place(land)
            plate = order.plate
            steak.attach(("obj", plate), rz(-plate.yaw) @ (steak.pos - plate.pos))
            self.start_anim(self.anim_butter(order))
            C.say(f"order {order.n}: basket from {order.bslot}, asparagus onto the plate")
            basket = order.basket
            yield from C.pick(basket, self.pt(order.bslot, dz=0.003))
            self.bslots[order.bslot] = None
            yield from C.tuck()
            tip = self.turntable_point([0.0, 0.06, 0.11])
            yield from C.reach_station(tip)
            yield from C.goto(tip)
            n = int(0.8 / DT)
            for i in range(1, n + 1):
                basket.roll = smooth(i / n) * 2.4
                yield
            asp = order.asparagus
            asp.attach(("obj", plate), [0.0, 0.055, 0.017])
            self.log("STATION asparagus tipped onto the plate")
            for i in range(1, n + 1):
                basket.roll = (1 - smooth(i / n)) * 2.4
                yield
            C.say(f"order {order.n}: dirty basket and tongs to the shelf, release plating")
            yield from C.place(self.pt("dirty_shelf", dz=0.012))
            self.dirty_shelf.append(basket)
            order.plated = True
            yield from C.tuck()
            C.drop_plating()
        return job

    # --- dish arm jobs ---
    def d_plate_to_turntable(self, order):
        D = self.arms["D"]

        def job():
            plate = self.clean_stack.pop()
            order.plate = plate
            D.say(f"order {order.n}: clean plate from the drying rack to the turntable")
            yield from D.pick(plate, plate.pos.copy(), FWD, approach=[0, 0.14, 0.0])
            yield from D.tuck()
            yield from D.take_plating()
            c = self.pt("turntable", dz=0.012 + 0.004)
            yield from D.place(c)
            plate.attach(("body", self.scene.turntable_bid), [0, 0, 0.016])
            self.turntable_plate = plate
            yield from D.tuck()
            D.drop_plating()
            self.start_anim(self.anim_mash(order))
        return job

    def d_wash_dirty_plate(self):
        D = self.arms["D"]

        def job():
            plate = self.chute.pop(0)
            D.say("dirty plate from the return chute: scrape, dip, into the dishwasher rack")
            yield from D.pick(plate, plate.pos.copy())
            s = self.pt("scrape", dz=0.09)
            yield from D.goto(s)
            n_scrub = 12                                   # about 4 s: each short arc takes goto's 0.35 s floor
            for i in range(1, n_scrub + 1):
                a = 2 * math.pi * i / n_scrub
                yield from D.goto(s + np.array([0.02 * math.cos(a), 0.02 * math.sin(a), 0.0]), speed=0.5)
            self.log("STATION plate scraped over the waste chute")
            dip = self.pt("dip", dz=0.02)
            yield from D.reach_station(dip)
            yield from D.goto(dip + np.array([0, 0, 0.18]))
            yield from D.goto(dip, speed=TOOL_V_SLOW)
            yield from D.dwell(2.0)
            yield from D.goto(dip + np.array([0, 0, 0.18]), speed=TOOL_V_SLOW)
            self.log("STATION plate dipped")
            p = self.pt("rack", dz=0.004 + 0.012 * len(self.rack))
            yield from D.place(p)
            plate.washed = False
            self.rack.append(plate)
            yield from D.tuck()
            self.maybe_start_wash()
        return job

    def d_tools_to_dip(self):
        D = self.arms["D"]

        def job():
            basket = self.dirty_shelf.pop(0)
            D.say("dirty basket from the shelf: dip tank, then the dishwasher rack")
            yield from D.take_plating()
            yield from D.pick(basket, basket.pos.copy())
            yield from D.tuck()
            D.drop_plating()
            dip = self.pt("dip", dz=0.03)
            yield from D.reach_station(dip)
            yield from D.goto(dip + np.array([0, 0, 0.18]))
            yield from D.goto(dip, speed=TOOL_V_SLOW)
            yield from D.dwell(3.0)
            yield from D.goto(dip + np.array([0, 0, 0.18]), speed=TOOL_V_SLOW)
            self.log("STATION basket dipped in sanitizer")
            p = self.pt("rack", dz=0.004 + 0.012 * len(self.rack))
            yield from D.place(p)
            basket.washed = False
            self.rack.append(basket)
            yield from D.tuck()
            self.maybe_start_wash()
        return job

    def d_plate_to_window(self, order, eat_time):
        D = self.arms["D"]

        def job():
            plate = order.plate
            D.say(f"order {order.n}: finished plate from the turntable to the window tray")
            yield from D.take_plating()
            yield from D.pick(plate, plate.pos.copy())
            self.turntable_plate = None
            yield from D.tuck()
            D.drop_plating()
            tray = self.pt("window_tray", dz=0.005 + 0.004)
            yield from D.place(tray)
            plate.attach(("body", self.scene.tray_bid), [0, 0, 0.009])
            self.tray_plate = plate
            yield from D.tuck()
            self.start_anim(self.anim_tray(order, eat_time))
        return job

    def d_unrack(self):
        D = self.arms["D"]

        def job():
            D.say("rack out of the dishwasher: plates to the drying rack (clean stack)")
            opening = self.pt("rack", dz=0.10)
            while self.done_inside:
                obj = self.done_inside.pop()
                obj.pos = opening.copy()
                yield from D.pick(obj, obj.pos.copy(), approach=[0, 0, 0.10])
                if obj.name.startswith("plate"):
                    p = self.pt("dry_rack") + np.array([0, 0, 0.004 + 0.0115 * len(self.clean_stack)])
                    yield from D.place(p, FWD, approach=[0, 0.14, 0.0])
                    self.clean_stack.append(obj)
                else:
                    p = self.pt("dry_rack") + np.array([-0.165, 0, 0.03 + 0.03 * len(self.clean_baskets)])
                    yield from D.place(p, FWD, approach=[0, 0.14, 0.0])
                    obj.yaw = math.pi / 2
                    self.clean_baskets.append(obj)
                    self.restock_basket(obj)
            yield from D.tuck()
            self.maybe_start_wash()
        return job

    def restock_basket(self, basket):
        """Stand-in for morning prep: a washed basket gets asparagus and goes back to the cold drawer."""
        idx = int(basket.name[len("basket"):])
        asp = self.scene.objs[f"asparagus{idx}"]
        k = idx                                            # every basket has its own slot in the cold well
        cx, cy, cz = st_world("cold_well")
        basket.detach()
        basket.roll = 0.0
        basket.yaw = 0.0
        basket.pos = np.array([cx, cy + (0.05 if k % 2 else -0.05), cz + 0.03 * (k // 2)])
        asp.attach(("obj", basket), [0, 0, 0.012])
        self.clean_baskets.remove(basket)
        self.free_baskets.append((basket, asp))
        self.log("STATION washed basket restocked with asparagus (prep)")

    def recycle_food(self, order):
        """After the customer takes the plate the food bodies go back to their pools (bath, hopper, dropper)."""
        s = order.steak
        if s is not None:
            self.scene.geom_alpha(f"{s.name}_bag", 0.35)
            self.scene.geom_color(f"{s.name}_meat", [0.62, 0.12, 0.12])
            s.roll = 0.0
            k = int(s.name[len("steak"):])                 # every steak has its own slot in the bath
            bx, by, bz = st_world("bath")
            s.pos = np.array([bx, by + (0.045 if k % 2 else -0.045), bz - 0.05 + 0.03 * (k // 2)])
            self.free_steaks.append(s)
        if order.mash is not None:
            order.mash.hide()
            self.free_mash.append(order.mash)
        if order.butter is not None:
            order.butter.hide()
            self.free_butter.append(order.butter)

    def maybe_start_wash(self):
        if self.rack and self.wash_end is None and not self.done_inside:
            self.washing = self.rack
            self.rack = []
            self.start_anim(self.anim_wash())

    def rack_loadable(self):
        return len(self.rack) < self.rack_cap

    # --- orders ---
    def place_order(self, eat_time, demand_t=None):
        order = Order(self.t if demand_t is None else demand_t)   # t0 is when the customer ordered, not when the cell started it
        self.orders.append(order)
        C, D = self.arms["C"], self.arms["D"]
        t0 = self.t
        C.add_job(t0, order, "basket", self.c_basket_to_grill(order),
                  gate=lambda: self.free_baskets and any(v is None for v in self.bslots.values()))
        C.add_job(t0 + 15, order, "steak", self.c_steak_to_grill(order),
                  gate=lambda: order.basket is not None and self.free_steaks and any(v is None for v in self.lanes.values()))
        C.add_job(t0 + 15, order, "flip", self.c_flip(order),
                  gate=lambda: order.steak_on is not None and self.t >= order.steak_on + SEAR_SIDE)
        C.add_job(t0 + 15, order, "plate", self.c_plate(order),
                  gate=lambda: order.steak_on is not None and self.t >= order.steak_on + GRILL_TOTAL
                  and self.turntable_plate is order.plate and order.mash_done)
        D.add_job(t0, order, "plate_in", self.d_plate_to_turntable(order),
                  gate=lambda: self.turntable_plate is None and self.clean_stack and self.rail.plating is None)
        D.add_job(t0, order, "plate_out", self.d_plate_to_window(order, eat_time),
                  gate=lambda: order.plated and not self.tray_busy and self.tray_plate is None)
        self.log(f"ORDER {order.n} placed")
        return order

    def schedule_dish_housekeeping(self, t_wash=0.0, t_tools=0.0):
        """Standing jobs that repeat whenever there is something in the chute, on the shelf or in the rack."""
        D = self.arms["D"]
        D.add_job(t_wash, None, "wash", self.d_wash_dirty_plate(), gate=lambda: bool(self.chute) and self.rack_loadable(), repeat=True)
        D.add_job(t_tools, None, "tools", self.d_tools_to_dip(),
                  gate=lambda: bool(self.dirty_shelf) and self.rack_loadable() and self.rail.plating is None, repeat=True)
        D.add_job(0.0, None, "unrack", self.d_unrack(), gate=lambda: bool(self.done_inside), repeat=True)

    # --- main step ---
    def step(self):
        self.t += DT
        for name in ("C", "D"):
            self.arms[name].tick()
        keep = []
        for g in self.anims:
            try:
                next(g)
                keep.append(g)
            except StopIteration:
                pass
        self.anims = keep
        d = self.scene.data
        d.qpos[self.scene.turntable_qadr] = self.turntable_angle
        d.qpos[self.scene.tray_qadr] = self.tray_pos
        self.scene.forward()
        gap = abs(self.arms["D"].cx - self.arms["C"].cx)
        self.min_gap = min(self.min_gap, gap)
        if gap < MIN_GAP - 1e-6 or self.scene.arm_contacts() > 0:
            self.collision_ticks += 1
            self.log(f"COLLISION gap={gap:.3f} contacts={self.scene.arm_contacts()}")


# ----------------------------------------------------------------------------------------------
# Rendering helpers
# ----------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def load_font(size):
    from PIL import ImageFont
    for p in ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/SFNS.ttf",
              "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def project(scene, cam_name, p, w, h):
    m, d = scene.model, scene.data
    cid = m.camera(cam_name).id
    R = d.cam_xmat[cid].reshape(3, 3)
    c = d.cam_xpos[cid]
    pc = R.T @ (np.asarray(p) - c)
    if pc[2] >= -1e-6:
        return None
    f = (h / 2) / math.tan(math.radians(m.cam_fovy[cid]) / 2)
    u = w / 2 + f * pc[0] / (-pc[2])
    v = h / 2 - f * pc[1] / (-pc[2])
    return u, v


def draw_pill(draw, xy, text, font, fill=(18, 18, 22, 210), fg=(240, 240, 240)):
    x, y = xy
    tw = draw.textlength(text, font=font)
    th = font.size
    pad = 6
    draw.rounded_rectangle([x - pad, y - pad + 1, x + tw + pad, y + th + pad], radius=7, fill=fill)
    draw.text((x, y), text, font=font, fill=fg)


def hud(frame, cell, speed):
    from PIL import Image, ImageDraw
    img = Image.fromarray(frame).convert("RGBA")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    f1 = load_font(22)
    f2 = load_font(18)
    C, D = cell.arms["C"], cell.arms["D"]
    lines = [
        (f"Mini Cell digital twin   t = {cell.t:5.0f} s   {speed:.0f}x", f1),
        (f"Arm C (cook):  {C.action}" + ("   [waiting]" if C.waiting else ""), f2),
        (f"Arm D (dish):  {D.action}" + ("   [waiting]" if D.waiting else ""), f2),
        (f"Rail leases {cell.rail.status()}   handoffs {cell.rail.handoffs}   collisions {cell.collision_ticks}", f2),
    ]
    y = 14
    for text, font in lines:
        draw_pill(dr, (16, y), text, font)
        y += font.size + 16
    img = Image.alpha_composite(img, ov)
    return np.asarray(img.convert("RGB"))


def overview_png(scene, cell, path, width=1600, height=900, cam="overview"):
    from PIL import Image, ImageDraw
    r = mujoco.Renderer(scene.model, height, width)
    r.update_scene(scene.data, camera=cam)
    frame = r.render()
    r.close()
    img = Image.fromarray(frame).convert("RGBA")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    font = load_font(17)
    big = load_font(26)
    small = load_font(15)
    placed = []
    for name, s in STATIONS.items():
        if not s["label"]:
            continue
        x, y, z = st_world(name)
        uv = project(scene, cam, (x, y, z + 0.02), width, height)
        if uv is None:
            continue
        u, v = uv
        lx, ly = u + 10, v - 46
        tw = dr.textlength(s["label"], font=font) + 14
        moved = True
        while moved:   # push the label up until it clears every placed label
            moved = False
            for (px, py, pw) in placed:
                if lx < px + pw and px < lx + tw and abs(py - ly) < 30:
                    ly = py - 32
                    moved = True
        placed.append((lx, ly, tw))
        dr.ellipse([u - 4, v - 4, u + 4, v + 4], fill=(255, 120, 40, 255))
        dr.line([u, v, lx - 2, ly + 20], fill=(255, 120, 40, 200), width=2)
        draw_pill(dr, (lx, ly), s["label"], font)
    draw_pill(dr, (24, 22), "Infinite Kitchen Mini Cell, Phase 0 digital twin (MuJoCo)", big, fill=(18, 18, 22, 225))
    draw_pill(dr, (24, 66), "8 ft x 3.5 ft glass cell, 7 ft rail, two 6-axis arms (626 mm reach), cook zone 0 to 60 in, dish zone 48 to 84 in", small)
    img = Image.alpha_composite(img, ov).convert("RGB")
    img.save(path)
    return img


def web_copies(img):
    from PIL import Image
    root = os.path.dirname(HERE)
    web = os.path.join(root, "Images", "web")
    os.makedirs(web, exist_ok=True)
    big = os.path.join(web, "mini-cell-sim.jpg")
    small = os.path.join(web, "mini-cell-sim-sm.jpg")
    img.convert("RGB").save(big, quality=88, optimize=True)
    w, h = img.size
    img.convert("RGB").resize((800, int(h * 800 / w)), Image.LANCZOS).save(small, quality=86, optimize=True)
    return big, small


# ----------------------------------------------------------------------------------------------
# Runs
# ----------------------------------------------------------------------------------------------
def reach_check(scene, cell):
    """Every station point must be reachable by the arm that owns it."""
    bad = []
    for name, s in STATIONS.items():
        x, y, z = st_world(name)
        if name in ("window", "chute_top", "dw_inside", "holster_red", "holster_blue"):
            continue
        for arm_name, zone in (("C", ZONE_C), ("D", ZONE_D)):
            if not (zone[0] <= s["x"] <= zone[1]):
                continue
            arm = cell.arms[arm_name]
            cx = float(np.clip(x, arm.zone_lo, arm.zone_hi))
            zdir = FWD if name == "dry_rack" else DOWN
            q, err = arm.ik.solve(REST_Q, cx, np.array([x, y, z + 0.02]), zdir, iters=150)
            if err > 0.004:
                bad.append((name, arm_name, err))
    return bad


def run_single(video=True, overview=False, fps=30, speed=12.0, quiet=False):
    scene = Scene()
    cell = Cell(scene, quiet=quiet)
    bad = reach_check(scene, cell)
    for b in bad:
        print(f"REACH WARNING {b[0]} by arm {b[1]}: {b[2] * 1000:.1f} mm short")
    scene.forward()
    cell.schedule_dish_housekeeping(t_wash=35.0, t_tools=110.0)
    order = cell.place_order(eat_time=None)
    os.makedirs(RENDERS, exist_ok=True)
    frames = []
    writer = None
    overview_img = None
    if video:
        import imageio
        writer = imageio.get_writer(os.path.join(RENDERS, "cycle.mp4"), fps=fps, codec="libx264",
                                    quality=8, macro_block_size=1, ffmpeg_log_level="error")
        renderer = mujoco.Renderer(scene.model, 720, 1280)
    frame_every = max(1, int(round(speed / fps / DT)))
    tick = 0
    best_overview_t = None
    t_start = time.time()
    while True:
        cell.step()
        tick += 1
        C, D = cell.arms["C"], cell.arms["D"]
        if overview and overview_img is None and cell.t > 60 and C.dwelling and not D.tucked and not D.waiting:
            best_overview_t = cell.t
            overview_img = overview_png(scene, cell, os.path.join(RENDERS, "cell-overview.png"))
            web_copies(overview_img)
        if writer is not None and tick % frame_every == 0 and (order.served is None or cell.t < order.served + 12):
            renderer.update_scene(scene.data, camera="cycle")
            last_frame = hud(renderer.render(), cell, speed)
            writer.append_data(last_frame)
        done = (order.served is not None and not cell.chute and not cell.dirty_shelf and not cell.rack
                and not cell.washing and not cell.done_inside and all(a.job is None for a in cell.arms.values())
                and all(a.at_home() for a in cell.arms.values()) and not cell.anims)
        if done or cell.t > 900:
            break
    if writer is not None:
        for _ in range(fps):   # hold the last frame for a second
            writer.append_data(last_frame)
        writer.close()
        renderer.close()
    wall = time.time() - t_start
    with open(os.path.join(RENDERS, "cycle-log.txt"), "w") as f:
        f.write("\n".join(cell.lines) + "\n")
    res = summarize(cell, label="one plate")
    res["wall_s"] = wall
    res["overview_t"] = best_overview_t
    res["served_at"] = order.served
    res["steak_on"] = order.steak_on
    res["steak_off"] = order.steak_off
    return res


def run_service(minutes=30.0, interval=100.0, quiet=True, overview=False):
    scene = Scene()
    cell = Cell(scene, quiet=quiet)
    scene.forward()
    cell.schedule_dish_housekeeping()
    total = minutes * 60.0
    next_order = 0.0
    demand = []                  # orders placed by customers that the cell has not started yet
    max_queue = 0
    t_start = time.time()
    overview_t = None
    C, D = cell.arms["C"], cell.arms["D"]
    while cell.t < total:
        while cell.t >= next_order:              # demand arrives on its own clock, whether or not the cell has room
            demand.append(next_order)
            next_order += interval
        max_queue = max(max_queue, len(demand))
        if demand and len(cell.orders) - len(cell.served) < 6:
            cell.place_order(eat_time=EAT_T, demand_t=demand.pop(0))
        cell.step()
        # overview still: both arms grasping at once, once the cell is in steady state
        if overview and overview_t is None and cell.t > 300 and C.dwelling and D.dwelling:
            overview_t = cell.t
            img = overview_png(scene, cell, os.path.join(RENDERS, "cell-overview.png"))
            web_copies(img)
            if not quiet:
                print(f"overview still captured at t = {cell.t:.0f} s")
    wall = time.time() - t_start
    res = summarize(cell, label=f"service {minutes:.0f} min, one order every {interval:.0f} s")
    res["wall_s"] = wall
    res["overview_t"] = overview_t
    res["max_queue"] = max_queue
    res["queue_left"] = len(demand)
    with open(os.path.join(RENDERS, "service-log.txt"), "w") as f:
        f.write("\n".join(cell.lines) + "\n")
    return res


def summarize(cell, label):
    C, D = cell.arms["C"], cell.arms["D"]
    hours = cell.t / 3600.0
    served = len(cell.served)
    cycle_times = [o.served - o.t0 for o in cell.served]
    res = dict(
        label=label,
        sim_s=cell.t,
        served=served,
        plates_per_hour=served / hours if hours > 0 else 0.0,
        mean_cycle_s=float(np.mean(cycle_times)) if cycle_times else 0.0,
        max_cycle_s=float(np.max(cycle_times)) if cycle_times else 0.0,
        util_C=C.busy_time / cell.t,
        util_D=D.busy_time / cell.t,
        busy_C=C.busy_time,
        busy_D=D.busy_time,
        wait_C=C.wait_time,
        wait_D=D.wait_time,
        lease_waits=cell.rail.waits,
        lease_wait_s=cell.rail.wait_time,
        handoffs=cell.rail.handoffs,
        collisions=cell.collision_ticks,
        min_gap_in=cell.min_gap / IN,
        steak_overdwell_max=cell.steak_overdwell_max,
        ik_misses=C.ik_misses + D.ik_misses,
        wash_runs=cell.wash_runs,
    )
    return res


def print_summary(res):
    print()
    print(f"== {res['label']} ==")
    print(f"simulated time        {res['sim_s']:.0f} s   (wall {res.get('wall_s', 0):.1f} s)")
    print(f"plates served         {res['served']}   ->  {res['plates_per_hour']:.1f} plates/hour")
    if res["served"]:
        print(f"order to window       mean {res['mean_cycle_s']:.0f} s, max {res['max_cycle_s']:.0f} s")
    if "max_queue" in res:
        print(f"orders waiting        max {res['max_queue']}, still waiting at the end {res['queue_left']}")
    print(f"arm C utilization     {100 * res['util_C']:.0f}%  (busy {res['busy_C']:.0f} s, waiting on leases/gates {res['wait_C']:.0f} s)")
    print(f"arm D utilization     {100 * res['util_D']:.0f}%  (busy {res['busy_D']:.0f} s, waiting on leases/gates {res['wait_D']:.0f} s)")
    print(f"lease handoffs        {res['handoffs']}   lease waits {res['lease_waits']} ({res['lease_wait_s']:.0f} s total)")
    print(f"collisions            {res['collisions']}   (min carriage gap {res['min_gap_in']:.1f} in, rule is {SEG_IN:.0f} in)")
    print(f"steak overdwell max   {res['steak_overdwell_max']:.0f} s past the 150 s sear")
    print(f"IK misses             {res['ik_misses']}    dishwasher runs {res['wash_runs']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--service", type=float, metavar="MINUTES", help="continuous service for N simulated minutes")
    ap.add_argument("--interval", type=float, default=100.0, help="seconds between orders in service mode")
    ap.add_argument("--overview", action="store_true", help="only render the labeled overview still (from a short service run); the only mode that writes renders/cell-overview.png and the Images/web copies")
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--speed", type=float, default=12.0, help="video time-lapse factor")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    os.makedirs(RENDERS, exist_ok=True)
    if args.overview:
        res = run_service(minutes=12, interval=args.interval, quiet=True, overview=True)
        print(f"overview still captured at t = {res['overview_t']} s -> {os.path.join(RENDERS, 'cell-overview.png')} + Images/web copies")
        return
    if args.service is not None:
        res = run_service(minutes=args.service, interval=args.interval, quiet=args.quiet, overview=False)
        print_summary(res)
        return
    res = run_single(video=not args.no_video, speed=args.speed, quiet=args.quiet)
    print_summary(res)


if __name__ == "__main__":
    main()
