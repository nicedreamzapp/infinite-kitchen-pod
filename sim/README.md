# Mini Cell digital twin (Phase 0)

A MuJoCo simulation of the Mini Cell from `research/mini-cell-design-fable.md`: an 8 ft x 3.5 ft x 7 ft glass cell with a 7 ft rail along the back wall, two carriages on that one rail, and a 6-axis arm on each (AgileX PiPER proportions, 626 mm reach: 285 + 250 + 91 mm links). The cook arm (C) owns 0 to 60 in of the rail, the dish arm (D) owns 48 to 84 in, and the only place they both work is the plating turntable in the shared 48 to 60 in band.

It does three things:

1. Runs the design's timed one-plate cycle (steak from the sous vide bath, slit, sear, flip, plate; asparagus basket; mash and butter from the dispensers; dirty plate scraped, dipped, washed, racked back to the clean stack) and renders it.
2. Enforces the rail lease scheduler from section 3 of the design for real (12 in segments, a 12 in lease footprint per carriage so two carriages holding disjoint leases are always a segment apart center to center, one buffer segment ahead of every move except past the arm's own end stop, a station lease on the plating band, the "other arm tucked" rule) and logs every grant, wait and handoff. MuJoCo's collision checker between the two arms is the independent referee; the carriage gap is also checked every tick.
3. Runs continuous service and reports plates per hour, arm utilization, lease waits and steak overdwell.

Motion is kinematic: taught station points, damped least squares IK on the six joints, carriage moves at 0.5 m/s, tool at 0.45 m/s. Objects are puppeted to the tool, no grasp physics.

## What we depend on

MuJoCo (open source, Apache 2, runs offline), numpy, pillow, imageio with its bundled ffmpeg for the mp4. Nothing calls out to a service. The whole scene is generated from one Python table, so there is no CAD or asset dependency either.

## Files

| File | What |
|---|---|
| `build_cell.py` | The layout table (stations in inches along the rail, depth from the back wall in meters) and the MJCF generator. Edit this, then run it. |
| `cell.xml` | Generated MJCF: cell, counter, rail with two prismatic carriages, two 6-DOF arms, every station as labeled geometry, plates, steaks, baskets, asparagus, mash, butter, a turntable and a sliding pass-through tray. |
| `run_cycle.py` | The controller: IK, the rail lease scheduler, the two arms' jobs, the order flow, metrics, renders. |
| `renders/cell-overview.png` | Labeled 3/4 view, 1600 px wide, taken during service with both arms working. Also copied to `Images/web/mini-cell-sim.jpg` and `Images/web/mini-cell-sim-sm.jpg` (800 px). |
| `renders/cycle.mp4` | One plate cycle, 1280x720, 12x time lapse, about 20 s, with a HUD showing each arm's job and the lease state. |
| `renders/cycle-log.txt`, `renders/service-log.txt` | Every arm action, station event, lease grant, wait and handoff with a timestamp. |

## How to run

```bash
cd sim
python3.13 -m venv .venv            # 3.11 to 3.13 all work; 3.14 has no mujoco wheel yet
.venv/bin/pip install mujoco numpy imageio imageio-ffmpeg pillow

.venv/bin/python build_cell.py                        # regenerate cell.xml from the layout table
.venv/bin/python run_cycle.py                         # one plate: log + renders/cycle.mp4 (about 10 s wall time)
.venv/bin/python run_cycle.py --service 60 --interval 120   # 60 simulated minutes, an order every 120 s (about 17 s wall time)
.venv/bin/python run_cycle.py --overview              # just the labeled still + the Images/web copies
```

Only `--overview` writes `renders/cell-overview.png` and the two `Images/web` copies (the first moment after 5 minutes when both arms are grasping); `--service` writes the log and the numbers and leaves the images alone. `--speed 8` slows the video down, `--no-video` skips rendering. Offscreen rendering on macOS works with the default GL backend; no `MUJOCO_GL` setting is needed.

## The layout as built

Stations along the rail (x in inches, as in the design sketch), with the row they sit in on the 30 in deep counter:

| x (in) | Station | Row |
|---|---|---|
| 0 to 12 | cold well (back), sous vide bath (front), drawer front below | back / front |
| 12 to 36 | bag slitter at the left edge, red and blue tong holsters, 24 in IR charbroiler with 4 steak lanes (15.5, 19.5, 23.5, 27.5) and 2 basket slots (31.5, 34.5) | front |
| 36 to 48 | heated mash hopper with a piston nozzle over the turntable, chilled butter dropper | back |
| 48 to 60 | plating turntable (center 52 in), dirty tool shelf (back) | front / back |
| 60 to 66 | pass-through tray that slides out through the window, return slot and chute down into the wash | front |
| 66 to 84 | scrape brush over the waste chute (back), dirty return chute landing (front), dip tank (front), dishwasher loading rack (back), undercounter high temp dishwasher, drying rack above at 60 in that is also the clean plate stack | both |

Rail: 84 in of travel at 38 in height, 7 lease segments of 12 in, carriages 250 mm wide with a 12 in lease footprint, mechanical end stop marks at 60 in (C) and 48 in (D). Arm bases sit on top of the carriages, shoulder at 1.16 m.

Two things had to move from the sketch to make the geometry close:

- A 10 in plate does not fit through a 6 in window slot. The counter slot stays 6 in (60 to 66), but the glass opening is 18 in wide (54 to 72) and the plate leaves on a tray that slides out through it, because the arm cannot reach the sill 38 in from the rail.
- 18 in of wash zone cannot hold a chute landing, a brush, a dip tank and a dishwasher rack side by side. They sit in two rows (back row at 0.28 to 0.30 m from the wall, front row at 0.58 m), all inside the 626 mm reach.

## What it measures

- Plates served per hour, order to window time (mean and max).
- Arm utilization: seconds each arm is executing a job and not blocked, over total time. Waiting on a lease or a gate (a plate not yet on the turntable, no free lane) is counted separately.
- Lease handoffs on the plating station (C to D, D to C), the number of rail or station lease requests that had to wait, and the total wait.
- Collisions: ticks where MuJoCo reports contact between the two arms or carriages, or the carriage centers are closer than 12 in. Must be 0.
- Steak overdwell: seconds a steak stayed on the broiler past the 150 s sear because the cook arm was blocked.
- IK misses: station points more than 5 mm out of reach. Must be 0.

## Results from this run (2026-11-18)

One plate, scripted cycle (`run_cycle.py`):

| | |
|---|---|
| order to window | 219 s (design table says 215) |
| steak on the broiler | t = 26 s, flipped at t = 101, off at t = 176 |
| cook arm C | 71 s of motion (design estimate: about 90) |
| dish arm D | 107 s of motion including the previous order's dirty plate and basket (design estimate: about 70 for the per-order part) |
| plating lease | 2 handoffs (D to C at t = 181, C to D at t = 203), 4 waits totaling 16 s |
| collisions | 0, minimum carriage gap 24 in (rule: 12 in) |
| steak overdwell | 0 s |
| full tail including the third dishwasher run and restocking | 542 s |

Continuous service, 60 simulated minutes each (`--service 60`):

| | an order every 120 s (30/h demand) | an order every 100 s (36/h demand) |
|---|---|---|
| plates served | 29 per hour | 32 per hour |
| order to window | mean 226 s, max 232 s (flat queue) | mean 368 s, max 506 s (saturated: six orders in flight the whole hour) |
| arm C utilization | 57 % (124 s blocked) | 63 % (318 s blocked) |
| arm D utilization | 59 % (56 s blocked) | 65 % (213 s blocked) |
| plating lease handoffs | 58 | 64 |
| lease waits | 79, 180 s total | 153, 531 s total |
| collisions | 0 (min gap 24 in) | 0 (min gap 24 in) |
| steak overdwell max | 0 s | 11 s |
| dishwasher runs | 21 | 20 |

Runs at 80, 90 and 110 s intervals land on the same ceiling: 32 plates an hour from one grill module with this layout and this scheduler (31 at 110 s), with orders backing up at 90 s and below. At 140 s the cell serves 25 an hour and at 160 s 22 an hour, each with a flat queue. So the measured number is 29 an hour at the 30 an hour order rate and 32 at the ceiling: the low end of the design doc's "30 to 40 plates an hour steady" estimate, before any tuning.

What the lease log says about the ceiling:

- Segment 3 (36 to 48 in) is the contested one. Of the 79 waits at the 120 s interval, 28 are C waiting for segment 3 while D holds it and 21 are D waiting for it while C holds it. D's 12 in lease footprint at the turntable (carriage at 52.9 in, the left end of its zone) reaches 47 in, and C's footprint at the basket slots (31.5 and 34.5 in) reaches 40.5 in, so both arms lease segment 3 for work that is not in it. Moving the basket slots left of 30 in, or starting D's zone at 50 in instead of 48, removes most of those waits for free.
- Next (20) is D waiting for the plating station lease while C plates. That is the design working as intended: one arm in the band at a time.
- At saturated demand the cook arm is sometimes blocked at the moment it should pull the steak, so steaks sit up to 11 s past the sear (27 s in the 110 s run). A resting shelf at the right end of the grill, or letting C pull early and hold, fixes that; the sim counts it so it is visible.
- Neither arm is saturated at the ceiling (63 and 65 % busy, the dish arm a little busier), so the ceiling is the four grill lanes plus the segment 3 waits, not arm speed. The cheapest win is the segment 3 fix; the next is a fifth lane or a second grill module. If a third arm ever goes on this rail, the design's "arm i is left of arm i+1" rule is already in the scheduler.

## What is not modeled yet

- Grasping is kinematic: an object is attached to the tool when the gripper closes. Phase 1's fork gripper and magnetic tool changer are the real test of that.
- The cook arm uses one pair of tongs; the red/blue tool change at the holsters is not animated (the holsters are in the scene).
- No vision, no doneness model: the broiler is a 75 s per side timer, the dishwasher a 150 s timer.
- Steaks returning from the window are recycled into the bath and washed baskets are restocked with asparagus in the cold well, standing in for the human prep step.
- Arm dynamics, payload, heat near the broiler: none. The arm never tilts its tongs more than a few degrees at full reach.

## How it grows into the full pod

The things the design says stay identical at every size are the things that are already parameters here:

- Stations are rows in one table (`STATIONS` in `build_cell.py`), addressed by name. Adding an oven or wok slot is a new row and a job that reaches for it. Recipes are the job generators in `run_cycle.py`; they talk to station names ("lane1", "turntable", "rack"), not coordinates.
- The rail is `RAIL_X1`, `N_SEG` and one zone pair per arm. A 12 to 14 ft rail with a third arm is a longer rail, one more carriage and arm (the `arm_xml` function with a new prefix) and one more zone; the `Rail` class already enforces non-passing order through the segment leases and takes any number of arms.
- Station leases: today there is one, "plating". The two-station module adds a handoff table between the new arm and its neighbours as a second station lease, same code path.
- The 20 ft or U-shaped pod rail is the same scheduler with more segments; the metrics (plates per hour, utilization, waits, handoffs, collisions) are the same report.

What Phase 0 was for, per the design doc: the timed cycle verified (219 s to window against the table's 215), plates per hour measured (29 to 32 per hour for one grill module), a clean video, and a layout that is now frozen with two real corrections (the window width and the two-row wash zone) that the sketch did not have.
