#!/usr/bin/env python3
"""Generates sim/cell.xml (MuJoCo MJCF) for the Mini Cell digital twin.

The layout lives here as a table in inches so it can be edited against the design doc
(research/mini-cell-design-fable.md). Run `python build_cell.py` to regenerate cell.xml.

Frame: x runs along the rail (0 at the left end of the station run, inches in the design
doc), "depth" is measured from the back wall toward the glass, z is up from the floor.
World y = -depth, so a viewer in front of the glass sees x increasing left to right, exactly
like the sketch in the design doc. MuJoCo units are meters; geom sizes are half extents.
"""
import math
import os

IN = 0.0254

# Cell envelope (design: 8 ft long, 3.5 ft deep, 7 ft tall; stations use 0 to 84 in of it)
CELL_X0, CELL_X1 = -6 * IN, 90 * IN
CELL_D0, CELL_D1 = 0.0, 42 * IN
CELL_H = 84 * IN

COUNTER_TOP = 36 * IN                       # counter height
COUNTER_D0, COUNTER_D1 = 0.17, 0.17 + 30 * IN   # 30 in deep counter in front of the rail
RAIL_Z = 38 * IN                            # rail centerline height
RAIL_D = 0.05                               # rail centerline distance from the back wall
RAIL_X0, RAIL_X1 = 0.0, 84 * IN             # 7 ft of travel
CARRIAGE_HALF = (0.125, 0.045, 0.07)        # 250 mm wide carriage block
CARRIAGE_D = 0.12
CARRIAGE_Z = RAIL_Z
ARM_BASE_Z = CARRIAGE_HALF[2]               # arm base sits on top of the carriage block
SHOULDER_Z = CARRIAGE_Z + ARM_BASE_Z + 0.06 + 0.063

SHELF_Z = 60 * IN                           # drying rack / clean plate stack height
WINDOW_X0, WINDOW_X1 = 54 * IN, 72 * IN     # glass opening: a 10 in plate needs more than the 6 in slot
WINDOW_TRAY_TRAVEL = 0.42                   # the pass-through tray slides this far out to the customer

# Arm zones in inches along the rail (design section 1)
ZONE_C = (0.0, 60.0)
ZONE_D = (48.0, 84.0)
BAND = (48.0, 60.0)             # shared plating band
SEG_IN = 12.0                   # rail lease segment length
N_SEG = 7

# PiPER-like link lengths (626 mm reach = 285 + 250 + 91)
L_BASE = 0.123
L_UPPER = 0.285
L_FORE = 0.250
L_WRIST = 0.060
TOOL_LEN = {"C": 0.135, "D": 0.105}

TURNTABLE_R = 0.135

# Station working points: x in inches along the rail, depth in meters from the back wall,
# z in meters above the counter top. label=None means the point is a sub-feature of a labeled station.
STATIONS = {
    # cold (0 to 12): top loading cold well (back row) and sous vide bath (front row)
    "cold_well":    dict(x=6.0,  d=0.30, z=-0.07, label="Cold drawer"),
    "bath":         dict(x=6.0,  d=0.58, z=-0.05, label="Sous vide bath"),
    # grill (12 to 36)
    "slitter":      dict(x=12.2, d=0.42, z=0.06,  label="Bag slitter"),
    "holster_red":  dict(x=14.5, d=0.22, z=0.05,  label=None),
    "holster_blue": dict(x=17.5, d=0.22, z=0.05,  label=None),
    "lane1":        dict(x=15.5, d=0.47, z=0.035, label="IR charbroiler, 4 lanes"),
    "lane2":        dict(x=19.5, d=0.47, z=0.035, label=None),
    "lane3":        dict(x=23.5, d=0.47, z=0.035, label=None),
    "lane4":        dict(x=27.5, d=0.47, z=0.035, label=None),
    "bslot1":       dict(x=31.5, d=0.47, z=0.035, label="Basket slots"),
    "bslot2":       dict(x=34.5, d=0.47, z=0.035, label=None),
    # sides (36 to 48)
    "mash":         dict(x=39.0, d=0.26, z=0.15,  label="Mash dispenser"),
    "butter":       dict(x=45.0, d=0.23, z=0.12,  label="Butter dropper"),
    # plating (48 to 60)
    "turntable":    dict(x=52.0, d=0.46, z=0.012, label="Plating turntable"),
    "dirty_shelf":  dict(x=51.0, d=0.27, z=0.0,   label="Dirty tool shelf"),
    # window (60 to 66)
    "window_tray":  dict(x=62.5, d=0.58, z=0.005, label="Pass-through tray"),
    "window":       dict(x=63.0, d=1.02, z=0.0,   label="Window"),
    "chute_top":    dict(x=70.0, d=0.86, z=0.12,  label=None),
    "chute_land":   dict(x=72.5, d=0.58, z=0.02,  label="Dirty return chute"),
    # wash (66 to 84)
    "scrape":       dict(x=71.0, d=0.28, z=0.10,  label="Scrape brush"),
    "dip":          dict(x=80.5, d=0.58, z=-0.02, label="Dip tank"),
    "rack":         dict(x=79.0, d=0.30, z=0.045, label="Dishwasher rack"),
    "dw_inside":    dict(x=79.0, d=0.45, z=-0.35, label=None),
    "dry_rack":     dict(x=80.0, d=0.36, z=SHELF_Z - COUNTER_TOP, label="Drying rack / clean plates"),
}

N_POOL = 6   # plates, steaks, baskets, mash, butter bodies available for in-flight orders

MATERIALS = """
    <material name="stainless" rgba="0.72 0.73 0.75 1" specular="0.9" shininess="0.8" reflectance="0.15"/>
    <material name="darksteel" rgba="0.30 0.31 0.33 1" specular="0.6" shininess="0.5"/>
    <material name="cabinet" rgba="0.42 0.43 0.45 1" specular="0.3" shininess="0.3"/>
    <material name="rail" rgba="0.18 0.19 0.21 1" specular="0.8" shininess="0.7"/>
    <material name="carriage" rgba="0.90 0.55 0.10 1" specular="0.5" shininess="0.4"/>
    <material name="armC" rgba="0.93 0.93 0.95 1" specular="0.7" shininess="0.6"/>
    <material name="armD" rgba="0.80 0.86 0.95 1" specular="0.7" shininess="0.6"/>
    <material name="joint" rgba="0.15 0.15 0.17 1" specular="0.6" shininess="0.6"/>
    <material name="glass" rgba="0.70 0.85 0.95 0.13" specular="1.0" shininess="1.0" reflectance="0.05"/>
    <material name="frame" rgba="0.10 0.10 0.11 1" specular="0.4" shininess="0.4"/>
    <material name="wall" rgba="0.88 0.88 0.86 1" specular="0.05" shininess="0.1" emission="0.12"/>
    <material name="floor" texture="floortex" texrepeat="6 6" rgba="0.55 0.55 0.57 1" specular="0.1" shininess="0.1"/>
    <material name="grill" rgba="0.08 0.08 0.09 1" specular="0.3" shininess="0.3"/>
    <material name="grate" rgba="0.45 0.45 0.47 1" specular="0.7" shininess="0.6"/>
    <material name="ember" rgba="1.0 0.45 0.10 1" emission="0.9"/>
    <material name="water" rgba="0.35 0.60 0.85 0.55" specular="1.0" shininess="1.0"/>
    <material name="coldwell" rgba="0.75 0.82 0.88 1" specular="0.6" shininess="0.6"/>
    <material name="plate" rgba="0.86 0.87 0.88 1" specular="0.9" shininess="0.9" reflectance="0.1"/>
    <material name="rim" rgba="0.70 0.71 0.73 1" specular="0.9" shininess="0.9"/>
    <material name="steak_raw" rgba="0.62 0.12 0.12 1" specular="0.3" shininess="0.3"/>
    <material name="bag" rgba="0.85 0.85 0.9 0.35" specular="1.0" shininess="1.0"/>
    <material name="basket" rgba="0.55 0.55 0.58 1" specular="0.7" shininess="0.6"/>
    <material name="asparagus" rgba="0.30 0.55 0.18 1" specular="0.2" shininess="0.2"/>
    <material name="mash" rgba="0.95 0.90 0.72 1" specular="0.1" shininess="0.1"/>
    <material name="butter" rgba="0.98 0.86 0.35 1" specular="0.4" shininess="0.4"/>
    <material name="redtong" rgba="0.85 0.15 0.12 1"/>
    <material name="bluetong" rgba="0.15 0.35 0.85 1"/>
    <material name="brush" rgba="0.35 0.32 0.30 1"/>
    <material name="hole" rgba="0.03 0.03 0.03 1"/>
    <material name="stop" rgba="0.85 0.10 0.10 1"/>
    <material name="camera" rgba="0.12 0.12 0.12 1"/>
    <material name="light_fixture" rgba="1 1 0.95 1" emission="0.6"/>
"""


def W(depth):
    """Layout depth (from the back wall) to world y."""
    return -depth


def box(name, x0, x1, d0, d1, z0, z1, material, extra=""):
    """Box from layout coords (d0, d1 are depths from the back wall)."""
    cx, cy, cz = (x0 + x1) / 2, W((d0 + d1) / 2), (z0 + z1) / 2
    sx, sy, sz = (x1 - x0) / 2, (d1 - d0) / 2, (z1 - z0) / 2
    return (f'    <geom name="{name}" type="box" pos="{cx:.4f} {cy:.4f} {cz:.4f}" '
            f'size="{sx:.4f} {sy:.4f} {sz:.4f}" material="{material}" {extra}/>\n')


def cyl(name, x, d, z, r, half, material, extra=""):
    return (f'    <geom name="{name}" type="cylinder" pos="{x:.4f} {W(d):.4f} {z:.4f}" '
            f'size="{r:.4f} {half:.4f}" material="{material}" {extra}/>\n')


def st(name):
    """Station working point in layout coords (x m, depth m, z m)."""
    s = STATIONS[name]
    return s["x"] * IN, s["d"], COUNTER_TOP + s["z"]


def st_world(name):
    """Station working point in world coords (x, y, z) for the controller."""
    x, depth, z = st(name)
    return x, W(depth), z


def look_at_xyaxes(pos, target, up=(0, 0, 1)):
    """MuJoCo cameras look along -z of their frame; return xyaxes for a camera at pos looking at target."""
    f = [t - p for t, p in zip(target, pos)]
    n = math.sqrt(sum(c * c for c in f))
    f = [c / n for c in f]
    r = [f[1] * up[2] - f[2] * up[1], f[2] * up[0] - f[0] * up[2], f[0] * up[1] - f[1] * up[0]]
    n = math.sqrt(sum(c * c for c in r))
    r = [c / n for c in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    return " ".join(f"{c:.5f}" for c in r + u)


def arm_xml(prefix, material, tool):
    """6-axis arm with PiPER-like proportions. Joints: yaw, shoulder, elbow, forearm roll, wrist pitch, wrist roll.
    Pitch axes are +x, so positive pitch leans the arm forward over the counter (toward -y)."""
    p = prefix
    ct, ca = ("1", "2") if prefix == "C" else ("2", "1")   # arm C only collides with arm D
    col = f'contype="{ct}" conaffinity="{ca}"'
    if tool == "tongs":
        gripper = (
            f'          <geom name="{p}_tongA" type="box" pos="0.012 0 0.06" size="0.006 0.014 0.075" material="bluetong" {col}/>\n'
            f'          <geom name="{p}_tongB" type="box" pos="-0.012 0 0.06" size="0.006 0.014 0.075" material="bluetong" {col}/>\n'
        )
    else:  # two-prong fork for plate rims
        gripper = (
            f'          <geom name="{p}_forkBar" type="box" pos="0 0 0.02" size="0.05 0.008 0.006" material="darksteel" {col}/>\n'
            f'          <geom name="{p}_forkA" type="box" pos="0.045 0 0.06" size="0.006 0.006 0.045" material="darksteel" {col}/>\n'
            f'          <geom name="{p}_forkB" type="box" pos="-0.045 0 0.06" size="0.006 0.006 0.045" material="darksteel" {col}/>\n'
        )
    tool_len = TOOL_LEN[prefix]
    return f"""
      <body name="{p}_base" pos="0 0 {ARM_BASE_Z:.4f}">
        <geom name="{p}_base" type="cylinder" pos="0 0 0.03" size="0.058 0.03" material="{material}" {col}/>
        <body name="{p}_link1" pos="0 0 0.06">
          <joint name="{p}_j1" type="hinge" axis="0 0 1" range="-2.6 2.6" damping="2"/>
          <geom name="{p}_link1" type="cylinder" pos="0 0 0.0315" size="0.046 0.0315" material="{material}" {col}/>
          <body name="{p}_link2" pos="0 0 {L_BASE - 0.06:.4f}">
            <joint name="{p}_j2" type="hinge" axis="1 0 0" range="-1.6 1.8" damping="2"/>
            <geom name="{p}_shoulder" type="cylinder" zaxis="1 0 0" size="0.045 0.05" material="joint" {col}/>
            <geom name="{p}_link2" type="capsule" fromto="0 0 0 0 0 {L_UPPER:.4f}" size="0.036" material="{material}" {col}/>
            <body name="{p}_link3" pos="0 0 {L_UPPER:.4f}">
              <joint name="{p}_j3" type="hinge" axis="1 0 0" range="-0.2 2.97" damping="2"/>
              <geom name="{p}_elbow" type="cylinder" zaxis="1 0 0" size="0.04 0.045" material="joint" {col}/>
              <geom name="{p}_link3" type="capsule" fromto="0 0 0 0 0 {L_FORE:.4f}" size="0.03" material="{material}" {col}/>
              <body name="{p}_link4" pos="0 0 {L_FORE:.4f}">
                <joint name="{p}_j4" type="hinge" axis="0 0 1" range="-2.9 2.9" damping="1"/>
                <geom name="{p}_link4" type="cylinder" pos="0 0 0" size="0.03 0.02" material="joint" {col}/>
                <body name="{p}_link5" pos="0 0 0">
                  <joint name="{p}_j5" type="hinge" axis="1 0 0" range="-1.9 1.9" damping="1"/>
                  <geom name="{p}_wrist" type="cylinder" zaxis="1 0 0" size="0.028 0.034" material="joint" {col}/>
                  <geom name="{p}_link5" type="capsule" fromto="0 0 0 0 0 {L_WRIST:.4f}" size="0.024" material="{material}" {col}/>
                  <body name="{p}_link6" pos="0 0 {L_WRIST:.4f}">
                    <joint name="{p}_j6" type="hinge" axis="0 0 1" range="-3.0 3.0" damping="1"/>
                    <geom name="{p}_flange" type="cylinder" pos="0 0 0.012" size="0.03 0.012" material="joint" {col}/>
{gripper}                    <site name="{p}_tool" pos="0 0 {tool_len:.4f}" size="0.008" rgba="1 0 0 0"/>
                  </body>
                </body>
              </body>
            </body>
          </body>
        </body>
      </body>
"""


def free_body(name, x, d, z, inner):
    return f"""
    <body name="{name}" pos="{x:.4f} {W(d):.4f} {z:.4f}">
      <joint type="free" limited="false"/>
{inner}    </body>
"""


NC = 'contype="0" conaffinity="0"'


def plate_xml(i, x, d, z):
    inner = (f'      <geom name="plate{i}_disc" type="cylinder" size="0.127 0.004" material="plate" {NC}/>\n'
             f'      <geom name="plate{i}_rim" type="cylinder" pos="0 0 0.004" size="0.127 0.0025" material="rim" {NC}/>\n'
             f'      <geom name="plate{i}_well" type="cylinder" pos="0 0 0.0045" size="0.117 0.0025" material="plate" {NC}/>\n')
    return free_body(f"plate{i}", x, d, z, inner)


def steak_xml(i, x, d, z):
    inner = (f'      <geom name="steak{i}_meat" type="box" size="0.065 0.045 0.015" material="steak_raw" {NC}/>\n'
             f'      <geom name="steak{i}_bag" type="box" size="0.085 0.06 0.02" material="bag" {NC}/>\n')
    return free_body(f"steak{i}", x, d, z, inner)


def basket_xml(i, x, d, z):
    inner = (f'      <geom name="basket{i}_floor" type="box" size="0.085 0.045 0.002" material="basket" {NC}/>\n'
             f'      <geom name="basket{i}_w1" type="box" pos="0 0.045 0.012" size="0.085 0.002 0.012" material="basket" {NC}/>\n'
             f'      <geom name="basket{i}_w2" type="box" pos="0 -0.045 0.012" size="0.085 0.002 0.012" material="basket" {NC}/>\n'
             f'      <geom name="basket{i}_w3" type="box" pos="0.085 0 0.012" size="0.002 0.045 0.012" material="basket" {NC}/>\n'
             f'      <geom name="basket{i}_w4" type="box" pos="-0.085 0 0.012" size="0.002 0.045 0.012" material="basket" {NC}/>\n'
             f'      <geom name="basket{i}_lid" type="box" pos="0 0 0.024" size="0.085 0.045 0.0015" material="basket" {NC}/>\n'
             f'      <geom name="basket{i}_handle" type="capsule" fromto="-0.03 -0.045 0.03 0.03 -0.045 0.03" size="0.006" material="basket" {NC}/>\n')
    return free_body(f"basket{i}", x, d, z, inner)


def asparagus_xml(i, x, d, z):
    inner = ""
    for k in range(5):
        yo = -0.028 + k * 0.014
        inner += (f'      <geom name="asp{i}_{k}" type="capsule" fromto="-0.075 {yo:.3f} 0 0.075 {yo:.3f} 0" '
                  f'size="0.006" material="asparagus" {NC}/>\n')
    return free_body(f"asparagus{i}", x, d, z, inner)


def mash_xml(i, x, d, z):
    inner = f'      <geom name="mash{i}" type="ellipsoid" size="0.045 0.04 0.022" material="mash" {NC}/>\n'
    return free_body(f"mash{i}", x, d, z, inner)


def butter_xml(i, x, d, z):
    inner = f'      <geom name="butter{i}" type="cylinder" size="0.018 0.008" material="butter" {NC}/>\n'
    return free_body(f"butter{i}", x, d, z, inner)


def build():
    T = COUNTER_TOP
    g = ""   # static geometry

    # Floor, back wall, glass box
    g += '    <geom name="floor" type="plane" pos="0 0 0" size="6 6 0.1" material="floor"/>\n'
    g += box("back_wall", CELL_X0, CELL_X1, -0.03, 0.0, 0.0, CELL_H, "wall")
    g += box("roof", CELL_X0, CELL_X1, -0.03, CELL_D1, CELL_H, CELL_H + 0.03, "frame")
    for i, (x, d) in enumerate([(CELL_X0, CELL_D1), (CELL_X1, CELL_D1), (CELL_X0, CELL_D0), (CELL_X1, CELL_D0)]):
        g += box(f"post{i}", x - 0.014, x + 0.014, d - 0.014, d + 0.014, 0, CELL_H, "frame")
    for i, x in enumerate([WINDOW_X0, WINDOW_X1]):
        g += box(f"winpost{i}", x - 0.008, x + 0.008, CELL_D1 - 0.012, CELL_D1 + 0.012, 0, CELL_H, "frame")
    g += box("frame_front_top", CELL_X0, CELL_X1, CELL_D1 - 0.02, CELL_D1 + 0.02, CELL_H - 0.04, CELL_H, "frame")
    g += box("frame_left_top", CELL_X0 - 0.02, CELL_X0 + 0.02, CELL_D0, CELL_D1, CELL_H - 0.04, CELL_H, "frame")
    g += box("frame_right_top", CELL_X1 - 0.02, CELL_X1 + 0.02, CELL_D0, CELL_D1, CELL_H - 0.04, CELL_H, "frame")
    g += box("frame_front_bottom", CELL_X0, CELL_X1, CELL_D1 - 0.02, CELL_D1 + 0.02, 0.0, 0.04, "frame")
    win_top = T + 0.55
    g += box("glass_front_L", CELL_X0, WINDOW_X0, CELL_D1 - 0.004, CELL_D1 + 0.004, 0.0, CELL_H, "glass")
    g += box("glass_front_R", WINDOW_X1, CELL_X1, CELL_D1 - 0.004, CELL_D1 + 0.004, 0.0, CELL_H, "glass")
    g += box("glass_front_win_top", WINDOW_X0, WINDOW_X1, CELL_D1 - 0.004, CELL_D1 + 0.004, win_top, CELL_H, "glass")
    g += box("glass_front_win_bot", WINDOW_X0, WINDOW_X1, CELL_D1 - 0.004, CELL_D1 + 0.004, 0.0, T - 0.03, "glass")
    g += box("glass_left", CELL_X0 - 0.004, CELL_X0 + 0.004, CELL_D0, CELL_D1, 0.0, CELL_H, "glass")
    g += box("glass_right", CELL_X1 - 0.004, CELL_X1 + 0.004, CELL_D0, CELL_D1, 0.0, CELL_H, "glass")
    g += box("glass_top", CELL_X0, CELL_X1, CELL_D0, CELL_D1, CELL_H - 0.004, CELL_H + 0.004, "glass")
    for i, x in enumerate([18, 48, 76]):
        g += box(f"fixture{i}", x * IN - 0.25, x * IN + 0.25, 0.45, 0.6, CELL_H - 0.05, CELL_H - 0.03, "light_fixture")

    # Counter: cabinet + stainless top
    g += box("cabinet", 0, 84 * IN, COUNTER_D0, COUNTER_D1 - 0.02, 0.08, T - 0.03, "cabinet")
    g += box("toe_kick", 0, 84 * IN, COUNTER_D0 + 0.05, COUNTER_D1 - 0.08, 0.0, 0.08, "frame")
    g += box("counter_top", 0, 84 * IN, COUNTER_D0, COUNTER_D1, T - 0.03, T, "stainless")
    g += box("backsplash", 0, 84 * IN, COUNTER_D0, COUNTER_D0 + 0.01, T, T + 0.1, "stainless")

    # Rail along the back wall, 12 in segment marks, end stops at each arm's zone limit
    g += box("rail", RAIL_X0, RAIL_X1, RAIL_D - 0.025, RAIL_D + 0.025, RAIL_Z - 0.025, RAIL_Z + 0.025, "rail")
    g += box("rail_rack", RAIL_X0, RAIL_X1, RAIL_D + 0.025, RAIL_D + 0.035, RAIL_Z - 0.012, RAIL_Z + 0.012, "darksteel")
    g += box("rail_mount", RAIL_X0, RAIL_X1, 0.0, RAIL_D - 0.025, RAIL_Z - 0.02, RAIL_Z + 0.02, "darksteel")
    for i in range(N_SEG + 1):
        x = i * SEG_IN * IN
        g += box(f"segmark{i}", x - 0.004, x + 0.004, RAIL_D + 0.025, RAIL_D + 0.045, RAIL_Z + 0.027, RAIL_Z + 0.04, "stop")
    g += box("endstop_C", ZONE_C[1] * IN - 0.01, ZONE_C[1] * IN + 0.01, RAIL_D - 0.03, RAIL_D + 0.06, RAIL_Z + 0.025, RAIL_Z + 0.06, "stop")
    g += box("endstop_D", ZONE_D[0] * IN - 0.01, ZONE_D[0] * IN + 0.01, RAIL_D - 0.03, RAIL_D + 0.06, RAIL_Z - 0.06, RAIL_Z - 0.025, "stop")

    # COLD (0 to 12): top loading cold well (back row), sous vide bath (front row), drawer front
    cx, cd, cz = st("cold_well")
    g += box("cold_well_cav", cx - 0.1, cx + 0.1, cd - 0.12, cd + 0.12, T - 0.12, T + 0.001, "coldwell")
    g += box("cold_well_lip", cx - 0.11, cx + 0.11, cd - 0.13, cd + 0.13, T, T + 0.012, "stainless")
    g += box("cold_well_lipcut", cx - 0.1, cx + 0.1, cd - 0.12, cd + 0.12, T + 0.0005, T + 0.0125, "coldwell")
    g += box("cold_drawer_front", 0.02, 12 * IN - 0.02, COUNTER_D1 - 0.02, COUNTER_D1 + 0.005, 0.12, T - 0.05, "stainless")
    g += box("cold_drawer_handle", 0.08, 12 * IN - 0.08, COUNTER_D1 + 0.005, COUNTER_D1 + 0.02, T - 0.12, T - 0.10, "darksteel")
    bx, bd, bz = st("bath")
    g += box("bath_tub", bx - 0.1, bx + 0.1, bd - 0.12, bd + 0.12, T - 0.16, T - 0.001, "darksteel")
    g += box("bath_water", bx - 0.095, bx + 0.095, bd - 0.115, bd + 0.115, T - 0.15, T - 0.02, "water")
    g += box("bath_lip", bx - 0.11, bx + 0.11, bd - 0.13, bd + 0.13, T, T + 0.012, "stainless")
    g += box("bath_lipcut", bx - 0.1, bx + 0.1, bd - 0.12, bd + 0.12, T + 0.0005, T + 0.0125, "water")
    g += box("circulator", bx + 0.06, bx + 0.11, bd - 0.13, bd - 0.07, T - 0.05, T + 0.16, "frame")

    # GRILL (12 to 36): black IR charbroiler, 4 steak lanes + 2 basket slots, glowing emitter under the grates
    gx0, gx1 = 13.2 * IN, 35.8 * IN
    gd0, gd1 = 0.25, 0.70
    g += box("grill_body", gx0, gx1, gd0, gd1, T, T + 0.02, "grill")
    g += box("grill_emitter", gx0 + 0.02, gx1 - 0.02, gd0 + 0.02, gd1 - 0.02, T + 0.02, T + 0.024, "ember")
    for i, name in enumerate(["lane1", "lane2", "lane3", "lane4", "bslot1", "bslot2"]):
        lx = st(name)[0]
        w = 0.045 if i < 4 else 0.034
        for k in range(-2, 3):
            g += box(f"grate_{name}_{k}", lx + k * (w / 2.2) - 0.004, lx + k * (w / 2.2) + 0.004, gd0 + 0.03, gd1 - 0.03,
                     T + 0.024, T + 0.034, "grate")
    for i, xdiv in enumerate([17.5, 21.5, 25.5, 29.5, 33.0]):
        g += box(f"grill_div{i}", xdiv * IN - 0.003, xdiv * IN + 0.003, gd0 + 0.02, gd1 - 0.02, T + 0.02, T + 0.04, "darksteel")
    g += box("grill_hood", gx0, gx1, gd0 - 0.02, gd0 + 0.03, T, T + 0.12, "darksteel")
    sx, sd, sz = st("slitter")
    g += box("slitter_block", sx - 0.02, sx + 0.02, sd - 0.05, sd + 0.05, T, T + 0.05, "darksteel")
    g += box("slitter_blade", sx - 0.001, sx + 0.001, sd - 0.04, sd + 0.04, T + 0.05, T + 0.08, "stainless")
    for name, mat in [("holster_red", "redtong"), ("holster_blue", "bluetong")]:
        hx, hd, hz = st(name)
        g += box(f"{name}_cup", hx - 0.02, hx + 0.02, hd - 0.02, hd + 0.02, T, T + 0.06, "darksteel")
        g += box(f"{name}_tongs", hx - 0.012, hx + 0.012, hd - 0.006, hd + 0.006, T + 0.04, T + 0.22, mat)
    g += box("grill_cam", 24 * IN - 0.03, 24 * IN + 0.03, 0.0, 0.05, T + 0.95, T + 0.99, "camera")
    g += box("grill_cam_arm", 24 * IN - 0.01, 24 * IN + 0.01, 0.0, 0.3, T + 0.99, T + 1.01, "darksteel")
    g += box("grill_cam_head", 24 * IN - 0.03, 24 * IN + 0.03, 0.27, 0.33, T + 0.92, T + 0.99, "camera")

    # SIDES (36 to 48): heated mash hopper with a piston nozzle over the turntable, chilled butter dropper
    mx, md, mz = st("mash")
    tx, td, tz = st("turntable")
    g += cyl("mash_hopper", mx, md, T + 0.17, 0.08, 0.15, "stainless")
    g += cyl("mash_lid", mx, md, T + 0.325, 0.085, 0.008, "darksteel")
    g += box("mash_stand", mx - 0.06, mx + 0.06, md - 0.06, md + 0.06, T, T + 0.02, "darksteel")
    mash_nozzle = (tx - 0.07, td - 0.04)
    g += box("mash_pipe_v", mx + 0.08, mx + 0.11, md - 0.015, md + 0.015, T + 0.10, T + 0.22, "stainless")
    g += box("mash_pipe_h", mx + 0.08, mash_nozzle[0] + 0.015, md - 0.015, md + 0.015, T + 0.19, T + 0.22, "stainless")
    g += box("mash_pipe_h2", mash_nozzle[0] - 0.015, mash_nozzle[0] + 0.015, md - 0.015, mash_nozzle[1] + 0.015, T + 0.19, T + 0.22, "stainless")
    g += cyl("mash_nozzle", mash_nozzle[0], mash_nozzle[1], T + 0.15, 0.02, 0.04, "darksteel")
    ux, ud, uz = st("butter")
    g += box("butter_box", ux - 0.05, ux + 0.05, ud - 0.05, ud + 0.05, T, T + 0.16, "coldwell")
    g += box("butter_box_top", ux - 0.052, ux + 0.052, ud - 0.052, ud + 0.052, T + 0.16, T + 0.17, "darksteel")
    butter_nozzle = (tx + 0.07, td - 0.04)
    g += box("butter_pipe_h", ux, butter_nozzle[0] + 0.01, ud - 0.01, ud + 0.01, T + 0.14, T + 0.16, "stainless")
    g += box("butter_pipe_h2", butter_nozzle[0] - 0.01, butter_nozzle[0] + 0.01, ud - 0.01, butter_nozzle[1] + 0.01, T + 0.14, T + 0.16, "stainless")
    g += cyl("butter_nozzle", butter_nozzle[0], butter_nozzle[1], T + 0.115, 0.015, 0.03, "darksteel")

    # PLATING (48 to 60): turntable (moving body, below) and the dirty tool shelf at the back
    g += cyl("turntable_base", tx, td, T + 0.005, 0.06, 0.005, "darksteel")
    dx, dd, dz = st("dirty_shelf")
    g += box("dirty_shelf", dx - 0.1, dx + 0.1, dd - 0.07, dd + 0.07, T, T + 0.01, "darksteel")
    g += box("dirty_shelf_lip", dx - 0.1, dx + 0.1, dd + 0.06, dd + 0.07, T + 0.01, T + 0.03, "darksteel")

    # WINDOW (60 to 66): pass-through sill (a tray slides out to the customer), return slot and chute into the wash
    g += box("window_sill", WINDOW_X0, WINDOW_X1, COUNTER_D1 - 0.02, CELL_D1 + 0.12, T - 0.03, T, "stainless")
    wtx, wtd, wtz = st("window_tray")
    g += box("tray_slide", wtx - 0.02, wtx + 0.02, wtd - 0.14, CELL_D1 + 0.1, T, T + 0.004, "darksteel")
    ctx, ctd, ctz = st("chute_top")
    g += box("return_slot", ctx - 0.15, ctx + 0.15, CELL_D1 - 0.02, CELL_D1 + 0.02, T, T + 0.05, "hole")
    clx, cld, clz = st("chute_land")
    p0 = (ctx, ctd, ctz + 0.06)
    p1 = (clx - 0.02, cld + 0.06, clz + 0.03)
    dvec = [b - a for a, b in zip(p0, p1)]
    L = math.sqrt(sum(c * c for c in dvec))
    mid = [(a + b) / 2 for a, b in zip(p0, p1)]
    g += (f'    <geom name="chute" type="box" pos="{mid[0]:.4f} {W(mid[1]):.4f} {mid[2]:.4f}" '
          f'zaxis="{dvec[0]:.4f} {W(dvec[1]):.4f} {dvec[2]:.4f}" size="0.15 0.01 {L/2:.4f}" material="stainless"/>\n')
    g += (f'    <geom name="chute_rail" type="box" pos="{mid[0]:.4f} {W(mid[1]):.4f} {mid[2] + 0.04:.4f}" '
          f'zaxis="{dvec[0]:.4f} {W(dvec[1]):.4f} {dvec[2]:.4f}" size="0.15 0.003 {L/2:.4f}" material="glass"/>\n')
    g += box("chute_tray", clx - 0.125, clx + 0.125, cld - 0.125, cld + 0.125, T, T + 0.012, "darksteel")

    # WASH (66 to 84): scrape brush over a waste chute (back row), dip tank (front), dishwasher rack (back),
    # undercounter dishwasher, drying rack above it (clean plate stack)
    sx, sd, sz = st("scrape")
    g += box("waste_hole", sx - 0.07, sx + 0.07, sd - 0.07, sd + 0.07, T - 0.001, T + 0.002, "hole")
    g += box("brush_post", sx - 0.015, sx + 0.015, sd - 0.015, sd + 0.015, T, T + 0.06, "darksteel")
    g += (f'    <geom name="brush" type="cylinder" pos="{sx:.4f} {W(sd):.4f} {T + 0.10:.4f}" zaxis="0 1 0" '
          f'size="0.05 0.07" material="brush"/>\n')
    g += box("brush_guard", sx - 0.09, sx + 0.09, sd - 0.08, sd + 0.08, T + 0.17, T + 0.18, "darksteel")
    g += box("brush_guard_post", sx + 0.07, sx + 0.09, sd - 0.015, sd + 0.015, T, T + 0.17, "darksteel")
    px, pd, pz = st("dip")
    g += box("dip_tank", px - 0.075, px + 0.075, pd - 0.11, pd + 0.11, T, T + 0.12, "stainless")
    g += box("dip_water", px - 0.065, px + 0.065, pd - 0.10, pd + 0.10, T + 0.005, T + 0.10, "water")
    g += box("dishwasher_body", 76 * IN, 84 * IN - 0.01, COUNTER_D0 + 0.02, COUNTER_D1 - 0.01, 0.08, T - 0.031, "stainless")
    g += box("dishwasher_door", 76.5 * IN, 84 * IN - 0.03, COUNTER_D1 - 0.01, COUNTER_D1 + 0.01, 0.12, T - 0.06, "darksteel")
    g += box("dishwasher_handle", 77.5 * IN, 83 * IN, COUNTER_D1 + 0.01, COUNTER_D1 + 0.025, T - 0.11, T - 0.09, "stainless")
    g += box("dishwasher_panel", 77 * IN, 79 * IN, COUNTER_D1 + 0.005, COUNTER_D1 + 0.012, T - 0.18, T - 0.14, "ember")
    rx, rd, rz = st("rack")
    g += box("rack_slide", rx - 0.125, rx + 0.125, rd - 0.125, rd + 0.125, T, T + 0.008, "darksteel")
    for k in range(-2, 3):
        g += box(f"rack_wire_x{k}", rx - 0.12, rx + 0.12, rd + k * 0.05 - 0.003, rd + k * 0.05 + 0.003, T + 0.008, T + 0.03, "grate")
        g += box(f"rack_wire_y{k}", rx + k * 0.05 - 0.003, rx + k * 0.05 + 0.003, rd - 0.12, rd + 0.12, T + 0.008, T + 0.03, "grate")
    drx, drd, drz = st("dry_rack")
    g += box("dry_shelf", 70 * IN, 84 * IN, 0.15, drd + 0.17, drz - 0.012, drz, "stainless")
    g += box("dry_shelf_lip", 70 * IN, 84 * IN, drd + 0.16, drd + 0.17, drz, drz + 0.03, "darksteel")
    g += box("dry_bracket_L", 70 * IN, 70 * IN + 0.02, 0.0, drd + 0.17, drz - 0.012, drz, "darksteel")
    g += box("dry_bracket_R", 84 * IN - 0.02, 84 * IN, 0.0, drd + 0.17, drz - 0.012, drz, "darksteel")
    g += box("dry_wall_strip", 70 * IN, 84 * IN, 0.0, 0.02, drz - 0.25, drz, "darksteel")

    # Moving bodies: turntable, window tray, carriages with arms, object pools
    bodies = f"""
    <body name="turntable" pos="{tx:.4f} {W(td):.4f} {tz:.4f}">
      <joint name="turntable_j" type="hinge" axis="0 0 1" damping="1" limited="false"/>
      <geom name="turntable_disc" type="cylinder" size="{TURNTABLE_R} 0.012" material="stainless" {NC}/>
      <geom name="turntable_mark" type="box" pos="0 -0.12 0.012" size="0.01 0.012 0.001" material="stop" {NC}/>
    </body>
    <body name="window_tray" pos="{wtx:.4f} {W(wtd):.4f} {wtz:.4f}">
      <joint name="window_tray_j" type="slide" axis="0 -1 0" range="0 {WINDOW_TRAY_TRAVEL}" damping="1"/>
      <geom name="window_tray" type="box" size="0.13 0.13 0.005" material="stainless" {NC}/>
      <geom name="window_tray_lip" type="box" pos="0 -0.125 0.008" size="0.13 0.005 0.008" material="darksteel" {NC}/>
    </body>
"""
    for p, mat, tool, zone in [("C", "armC", "tongs", ZONE_C), ("D", "armD", "fork", ZONE_D)]:
        lo = zone[0] * IN + CARRIAGE_HALF[0]
        hi = zone[1] * IN - CARRIAGE_HALF[0]
        ct, ca = ("1", "2") if p == "C" else ("2", "1")
        bodies += f"""
    <body name="carriage{p}" pos="0 {W(CARRIAGE_D):.4f} {CARRIAGE_Z:.4f}">
      <joint name="rail{p}" type="slide" axis="1 0 0" range="{lo:.4f} {hi:.4f}" damping="5"/>
      <geom name="carriage{p}_block" type="box" size="{CARRIAGE_HALF[0]} {CARRIAGE_HALF[1]} {CARRIAGE_HALF[2]}" material="carriage" contype="{ct}" conaffinity="{ca}"/>
      <geom name="carriage{p}_clamp" type="box" pos="0 0.05 0" size="0.11 0.02 0.04" material="darksteel" contype="{ct}" conaffinity="{ca}"/>
      <geom name="carriage{p}_motor" type="cylinder" pos="0.09 0.0 -0.06" zaxis="0 1 0" size="0.03 0.03" material="joint" {NC}/>
{arm_xml(p, mat, tool)}    </body>
"""
    drx, drd, drz = st("dry_rack")
    for i in range(N_POOL):
        bodies += plate_xml(i, drx, drd, drz + 0.004 + i * 0.0115)
    bodies += plate_xml(N_POOL, clx, cld, clz + 0.004)            # dirty plate waiting at the chute
    bx, bd, bz = st("bath")
    for i in range(N_POOL):
        bodies += steak_xml(i, bx, bd + (0.045 if i % 2 else -0.045), bz - 0.05 + 0.03 * (i // 2))
    cx, cd, cz = st("cold_well")
    for i in range(N_POOL):
        bodies += basket_xml(i, cx, cd + (0.05 if i % 2 else -0.05), cz + 0.03 * (i // 2))
        bodies += asparagus_xml(i, cx, cd + (0.05 if i % 2 else -0.05), cz + 0.03 * (i // 2) + 0.012)
    bodies += basket_xml(N_POOL, dx, dd, dz + 0.012)              # previous order's dirty basket on the shelf
    bodies += asparagus_xml(N_POOL, cx, cd, cz - 10.0)            # spare, parked under the floor
    mx, md, mz = st("mash")
    for i in range(N_POOL):
        bodies += mash_xml(i, mx, md, -5.0 - i)
    ux, ud, uz = st("butter")
    for i in range(N_POOL):
        bodies += butter_xml(i, ux, ud, -5.0 - i)

    cam_over_pos = (0.05, -3.45, 2.25)
    cam_over = look_at_xyaxes(cam_over_pos, (1.10, -0.45, 0.90))
    cam_cycle_pos = (0.55, -3.1, 2.0)
    cam_cycle = look_at_xyaxes(cam_cycle_pos, (1.10, -0.45, 0.95))
    cam_front_pos = (1.07, -3.6, 1.55)
    cam_front = look_at_xyaxes(cam_front_pos, (1.07, -0.4, 0.95))
    cameras = f"""
    <camera name="overview" pos="{cam_over_pos[0]} {cam_over_pos[1]} {cam_over_pos[2]}" xyaxes="{cam_over}" fovy="36"/>
    <camera name="cycle" pos="{cam_cycle_pos[0]} {cam_cycle_pos[1]} {cam_cycle_pos[2]}" xyaxes="{cam_cycle}" fovy="38"/>
    <camera name="front" pos="{cam_front_pos[0]} {cam_front_pos[1]} {cam_front_pos[2]}" xyaxes="{cam_front}" fovy="38"/>
"""

    xml = f"""<mujoco model="mini_cell">
  <!-- Generated by sim/build_cell.py. Edit the layout table there, not this file. -->
  <compiler angle="radian" autolimits="true"/>
  <option gravity="0 0 0" timestep="0.01"/>
  <visual>
    <global offwidth="1920" offheight="1080"/>
    <quality shadowsize="4096" offsamples="8"/>
    <headlight ambient="0.22 0.22 0.23" diffuse="0.25 0.25 0.25" specular="0.05 0.05 0.05"/>
    <map shadowclip="3" shadowscale="0.6"/>
    <rgba haze="0.9 0.92 0.95 1"/>
  </visual>
  <asset>
    <texture name="floortex" type="2d" builtin="checker" rgb1="0.50 0.50 0.52" rgb2="0.44 0.44 0.46" width="256" height="256"/>
    <texture name="sky" type="skybox" builtin="gradient" rgb1="0.93 0.94 0.96" rgb2="0.75 0.78 0.84" width="256" height="256"/>
{MATERIALS}  </asset>
  <default>
    <geom condim="1" friction="0.5" contype="0" conaffinity="0"/>
    <joint limited="true"/>
  </default>
  <worldbody>
    <light name="key" pos="0.4 -2.4 3.2" dir="0.15 0.55 -0.8" directional="true" diffuse="0.55 0.53 0.50" specular="0.3 0.3 0.3" castshadow="true"/>
    <light name="fill" pos="2.6 -2.0 2.4" dir="-0.4 0.5 -0.7" directional="true" diffuse="0.30 0.32 0.36" specular="0.05 0.05 0.05" castshadow="false"/>
    <light name="cell1" pos="{18 * IN} -0.5 {CELL_H - 0.08}" dir="0 0 -1" diffuse="0.30 0.28 0.25" specular="0.1 0.1 0.1" castshadow="false" cutoff="70"/>
    <light name="cell2" pos="{48 * IN} -0.5 {CELL_H - 0.08}" dir="0 0 -1" diffuse="0.30 0.28 0.25" specular="0.1 0.1 0.1" castshadow="false" cutoff="70"/>
    <light name="cell3" pos="{76 * IN} -0.5 {CELL_H - 0.08}" dir="0 0 -1" diffuse="0.30 0.28 0.25" specular="0.1 0.1 0.1" castshadow="false" cutoff="70"/>
{cameras}
{g}{bodies}  </worldbody>
</mujoco>
"""
    return xml


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cell.xml")
    with open(out, "w") as f:
        f.write(build())
    print("wrote", out)
