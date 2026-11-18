# The Mini Cell: the smallest slice of the Infinite Kitchen that cooks, plates and washes

Status: first-principles design, 2026-11-18. Nothing built yet. Written to be the thing we build first, and to stay true as the design grows into the 120 sq ft pod.

The brief: cook steak, asparagus and mashed potatoes on a grill, plate it, wash the dishes and tools, with two arms on one rail, in a glass box people will stand and watch. Same rail, same tool changer, same station interface, same recipe files as the full pod, so the demo is a slice of the product and the pod is just more slices.

## 1. Layout along the rail

One straight rail along the back wall, 7 ft of travel inside an 8 ft long, 3.5 ft deep, 7 ft tall glass cell (28 sq ft). Stations sit on a 30 in deep counter in front of the rail. Raw lives at the far left, clean lives at the far right, and food only ever moves left to right.

```
 x (in)   0        12       36       48       60   66       84
          |  COLD  |  GRILL |  SIDES | PLATE  |WIN|  WASH   |
          | drawer | 24in IR| mash + |turntbl |dow| scrape  |
          | + bath | 4 lanes| butter | + fork |   | dishwshr|
          | (SV)   | 2 bskt | dispnsr| tool   |   | dip tank|
          |        |        |        | shelf  |   |         |
          +--------+--------+--------+--------+---+---------+
  rail    [==================================================]
  Arm C   |<------------ zone 0 to 60 ------------>|
  Arm D                                 |<--- zone 48 to 84 --->|
  shared                                |48 60|  (plating only)
  above wash: drying rack = clean plate stack, feeds plating
```

Cold (0 to 12 in): a refrigerated drawer holding bagged sous-vide steaks and per-portion asparagus baskets, with the circulator bath right beside it under the counter. Grill (12 to 36): a 24 in all-electric infrared charbroiler with four steak lanes and two basket slots, the dirty-tool holsters and the bag-slit fixture on its left edge. Sides (36 to 48): a heated mashed potato dispenser and a chilled garlic butter puck dropper, both aimed down at the plating turntable. Plating (48 to 60): a three-position turntable so the plate rotates under the mash nozzle, under the butter dropper and to the landing spot for the steak and the asparagus tip; a small shelf for dirty tongs and baskets. Window (60 to 66): the pass-through where a finished plate goes out and a dirty plate comes back in on a return chute that drops straight into the wash. Wash (66 to 84): scrape brush over a waste chute, a dip tank for tongs and baskets, an undercounter high-temp dishwasher, and the drying rack above it, which is also the clean plate stack.

Why this order. Arm C (cook) does one monotonic sweep per plate, cold to grill to sides to plating, about 4 ft of travel, and never goes right of 60. Arm D (dish) owns everything from 48 to 84, carries dirty things rightward at counter height and clean plates leftward at shelf height, over the window, never over the grill. The only place both arms work is the plating turntable, and only one arm is ever there. Raw meat is handled at the left end by one arm with one pair of tongs; clean plates are handled at the right end by the other arm, which touches rims and plate bottoms and nothing raw. The two meet only across a finished, cooked plate.

A 6 ft version exists for a tight window: put the dishwasher under the plating counter and the drying rack above it. Same stations, same order, 21 sq ft.

## 2. Process per item

Steak: sous-vide then sear. The circulator sets doneness; the robot only has to flip and keep time. Morning prep (a human, ten minutes) seasons and vacuum bags the steaks; they go into the 130 to 131°F bath under a standard sous-vide HACCP plan and hold for up to four hours. Per order, Arm C lifts a bag, drags it across a fixed razor slitter at the grill's edge (the slit fixture is a blade in a slot, the bag opens like a chip bag) and tips the steak onto a lane of the 980°F broiler. Sixty to ninety seconds a side, one flip. Doneness sensing is bath temperature plus a sear table by thickness class; a camera above the grill confirms crust color before the steak comes off and catches a missed flip. No probe, nothing to insert. What it trades: the theater of a raw steak hitting the grate, the thicker bark of a full grill cook, a little drip loss, bag waste, and one mechanism (the slitter) that has to work every time. In return doneness is fixed by physics and the cycle time is fixed, which is what makes a schedule possible.

Mashed potatoes: made in the morning, held hot, dispensed. A heated hopper with a piston portioner (commercial sauce dispensers do exactly this) drops 150 g onto the plate when the turntable indexes under it. Four-hour hold, then it dumps. Trade: not made in front of the customer, and a texture that is a hot-held mash, not a just-whipped one. Garlic herb butter: chilled pucks from a small dropper, placed on the rested steak so people watch it melt.

Asparagus: trimmed, oiled and salted in the morning into a per-portion clamshell wire basket. The basket handle is the gripper interface, no tool change. Arm C lays it on a cooler lane of the broiler, flips it once by rotating the wrist 180° (nothing falls out of a closed basket), and tips it onto the plate. Trade: every basket is a dish, and the basket shadows the char marks a little.

## 3. Two arms, one rail

Arm C is the cook: tongs and baskets, cold to plating. Arm D is the dish arm: plates, wash, drying rack, the window. C always stays to the left of D on the rail. That non-passing rule is the whole collision model and it scales to any number of arms: arm i is always left of arm i+1, each arm has a home station, and neighbours share exactly one handoff station.

The rail is cut into 12 in segments. A carriage must hold a lease on every segment it is about to enter plus one buffer segment, and the scheduler grants leases in rail order, so two carriages can never hold adjacent leases moving toward each other. Stations have leases too: a station lease means "my arm is reaching into this volume." In the shared plating band (48 to 60) only one station lease can exist at a time and the other arm must be in its tucked pose (folded above the rail) before it can hold a rail lease inside the band. Deadlock is impossible because every job on C is a left-to-right sweep that ends by releasing plating, and every job on D begins by waiting for it. Mechanical end-stops at each arm's zone limit back up the software, and the cell door interlocks to the arms.

One plate, steak already in the bath:

| t (s) | Arm C (cook) | Arm D (dish) |
|---|---|---|
| 0 | basket from cold drawer to grill lane 5 | clean plate from rack to turntable |
| 15 | bag from bath, slit, steak to lane 1 | turntable indexes, mash dispensed |
| 35 | side 1 searing (75 s), C fetches the next order's basket | loads dirty plates from the chute into the dishwasher rack |
| 110 | flip steak, flip basket | dip-rinses the previous order's tongs and basket |
| 185 | steak to plate with cooked tongs, butter puck drops | |
| 200 | basket tipped onto plate, basket and tongs to the dirty shelf | |
| 215 | releases plating | plate to the window; dirty tools from the shelf to the dip tank |

About 3.6 minutes from start to window, 150 s of which is the grill. The arm time per plate is about 90 s on C and about 70 s on D, so the arms can overlap four orders. The grill is the limit: four steak lanes at 2.5 to 3 min each is 80 steaks an hour on paper; with lane changeover and the arms' own time it is 30 to 40 plates an hour steady, and that is the honest number for one grill module. A booth demo should be paced at 12 to 15 an hour so people can follow a whole plate. The full pod's 90 an hour comes from three grill modules and one more cooking arm on a longer rail, not from a faster arm.

## 4. Dish strategy

One plate, one basket, two tongs, one gripper. The plate is a 10 in 430 stainless steak plate with a 10 mm rim (430 so a magnet can also hold it; the rim is for a fork gripper). D's gripper is a fixed two-prong fork that slides under the rim; it never changes tools. C's gripper has a kinematic magnetic coupling (a three-ball kinematic mount with a pull magnet, around $60 to make) and two tools in holsters by the grill: red tongs for raw and bag handling, blue tongs for cooked. The basket handle fits the blue tongs' jaw, so no third tool. Tongs and baskets get a 20 s spray and sanitizer dip in a small tank by the window between orders, which is the per-order sanitize from the pod's spec with the ultrasonics left off until a test says they are needed.

Plates go through an NSF-listed undercounter high-temp dishwasher that D loads and unloads. D scrapes the plate on a spinning brush over the waste chute, drops it in a rack slot, and closes the door; the machine does 2 to 3 minutes with a 180°F final rinse; D pulls the rack to the drying shelf, where the plates flash dry in a minute and become the clean stack for plating. This beats a custom spray, dip and rinse line for plates because it is cheaper to build, already listed, and every health inspector knows what it is. The custom three-stage wash in the pod docs stays for woks and tools in the big cell; plates everywhere use the dishwasher. The CIP spray balls from the pod spec come back in phase 3 for the end-of-day wash of the cell itself.

## 5. Scaling path

Demo cell: 7 ft rail, two arms, one grill module, one sides module, one wash module. Two-station module: a 12 to 14 ft rail, a third arm, and an oven or wok module between the grill and sides; the new arm takes a new home station and a new shared handoff table. Full pod: the 120 sq ft box with a 20 ft rail (or a U rail), four to five arms, three grill lanes modules, two woks, an oven, packing and lockers at the clean end.

What is identical at every size. The rail: the same profile, a bolt-together rack and pinion in 1 m sections, each carriage self-propelled with its own motor and drive, on one bus, so adding an arm is adding a carriage and adding stations is adding rail. The carriage and tool changer: one coupling spec, one holster spec. The station interface: every station is a 12 in slot on a fixed mounting plane with a quick-connect for 24 V, Ethernet, water and drain, and a descriptor file that says what it is, what it accepts and what poses it offers. The plate, the basket and the tongs. The recipe format: a recipe is a list of steps addressed to station types, not positions ("grill.place(steak, lane)", "dispense(mash, 150 g)", "plate.rotate(2)"), and the scheduler maps types to the slots that exist in that cell. The safety model: non-passing arms, segment and station leases, tucked pose, interlocked door. A recipe written on the demo runs unchanged on the pod.

Software: scripted, taught poses, not learned policies. The cell is fully structured, every object has a known place, so the planner is a scheduler plus a pose library, with vision for verification (plate present, steak on lane, crust color, rack slot empty). Learned manipulation (LeRobot style) comes later for the soft problems, the bag above all, and the demo gives it a clean dataset.

## 6. Five hardest problems and the cheapest experiment for each

1. The bag. Getting a wet sous-vide steak out of its bag and onto a lane without it sticking, sliding off or tearing wrong. Experiment: a $40 razor slitter fixture on plywood, a person holding tongs and using only arm-like motions, 50 bags, count the failures and film them. If it is worse than 1 in 50, switch to a bagless 135°F hot-hold rack and accept medium instead of medium-rare at the four-hour mark.
2. Two carriages, one rail, no touching, including arm posture in the shared band. Experiment: the lease scheduler in sim first (free), then a $300 2 m OpenBuilds rail with two stepper carriages carrying plywood arm silhouettes, 1,000 cycles overnight with a near-miss log.
3. Heat and grease at the arm over a 980°F broiler. Experiment: $20 of thermocouples on a plywood arm silhouette parked over a real charbroiler for an hour at every pose C uses, which gives the thermal envelope and decides between a shield, a standoff, or shorter dwell.
4. Plate handling: a wet, hot plate from the rack into a dishwasher slot and out again, every time. Experiment: a $150 printed fork gripper on any arm, 200 picks from a wet stack and 200 rack inserts, counting misses; redesign the rim, not the gripper, if it fails.
5. Doneness without a probe across thickness classes. Experiment: $60 of steak, an instant-read thermometer, 12 steaks in three thickness classes, build the sear table and see if the spread is under 5°F.

## 7. Phased build plan

Phase 0, digital twin, 2 to 3 weeks, $0 to $200. A MuJoCo or Isaac scene with the eight stations as boxes, two generic 6-axis arms on a rail, the lease scheduler, and the recipe format. Output: the timed cycle verified, plates per hour measured, a clean video for the pitch, and the layout frozen.

Phase 1, cold mock cell, 6 to 8 weeks, $3,000 to $6,000. An 8 ft 4040 aluminum frame, the 2 m rack-and-pinion rail with two self-propelled carriages (a Teensy per carriage on CAN is plenty; the Cemani parts bins and the Pololu order likely already cover a driver or two, if not it is $150 a carriage), two low-cost arms (SO-101 class if a kit is on hand, otherwise about $300 each; AR4-class at $2,500 each if the plate gripper needs the payload), foam steaks, real stainless plates, the printed fork gripper, the magnetic tool changer, the turntable, the slitter fixture. No heat. Output: the recipe pipeline running end to end on real hardware, problems 2 and 4 retired, problem 1 tested on real bags with the fixture.

Phase 2, hot cell, 3 to 4 months, $25,000 to $40,000. Two real cobots with 3 to 5 kg payload and about 900 mm reach (Fairino FR5 class at $9,000 to $12,000 each, or used UR5e at about $15,000), the 24 in electric IR charbroiler ($2,500 to $4,000), circulator bath ($400), heated piston mash dispenser ($800 to $1,500), undercounter high-temp dishwasher ($4,000 to $7,000), stainless counter and chutes ($3,000), cameras and the dip tank. For a booth, pair a smaller electric broiler with a ventless hood package listed for it; in a shop with a Type I hood, run the full 980°F unit. Output: real plates, 100 in a row without a hand touching the cell, problems 1, 3 and 5 retired.

Phase 3, display and continuous service, 2 months, $8,000 to $15,000. Glass enclosure and lighting, order screen, the window, CIP spray balls for the end-of-day wash, 8-hour unattended runs, a 500-plate reliability count. Output: a cell that can stand in a window.

Phase 4, the two-station module, 3 to 4 months, $30,000 to $50,000. Extend the rail by 1 m sections, add a third carriage and arm, add an oven or wok slot, run two recipes at once. Output: proof that the slice becomes the pod by addition only.

Through phase 3 that is roughly 8 to 10 months and $40,000 to $65,000 with one builder, and the first two phases ($3,000 to $6,000, about 10 weeks) retire four of the five hard problems before a single expensive arm is bought.
