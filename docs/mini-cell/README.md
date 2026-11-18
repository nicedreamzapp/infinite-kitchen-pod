# The Mini Cell: start small, keep the whole pod

**Status:** concept, Phase 0 (digital twin) underway: the [sim](../../sim/README.md) runs and the first numbers are in. Nothing built yet. First written 2026-11-18.

The Mini Cell is the smallest slice of the [Infinite Kitchen Pod](../../README.md) that is worth standing in front of. One glass box, 8 ft long and 3.5 ft deep, with two robot arms on one shared rail. It cooks exactly one plate, the steakhouse plate every entree in the pod's menu is built around: a steak (sous vide, then seared on a 980°F infrared charbroiler, finished with a garlic herb butter puck), grilled asparagus, and mashed potatoes. It plates the meal with no hands involved, passes it out a window, takes the dirty plate back, and washes its own plates and tools. Then it does it again, about 30 times an hour.

It is not a toy version of the pod. It is the pod with everything but one grill module, one sides module and one wash module removed. The rail, the carriages, the tool changer, the station interface, the plate, the basket, the tongs, the recipe files and the safety model are the ones the full pod uses. Growing it into the 120 sq ft pod is done by adding rail, carriages and stations, not by redesigning anything. The full pod plan stays exactly as it is in the main README; this is the first piece of it we build.

## Why it exists

The full pod is 120 square feet, four or five arms, a 20 ft rail and a $185,000 target price. Nobody builds that in a garage, and nobody can tell from a render whether the hard parts work. The Mini Cell answers that.

- **It is buildable now.** Phases 0 and 1 cost $3,000 to $6,000 and about ten weeks, and they retire four of the five hardest problems before a single expensive arm is bought.
- **It cooks the plate the pod sells most.** Every entree in the brochure comes with garlic herb butter, mashed potatoes and asparagus. The Mini Cell makes that plate with a ribeye on it. Learn the plate once, and every pod entree is a swap of the protein.
- **It is a display.** A glass cell with two arms cooking, plating and washing is something people stop to watch. That is the pitch, the trade-show booth, and the first video, all in one object.
- **It washes.** Every kitchen robot on the market automates cooking and leaves the sink to a person. Washing its own plate is the part of this design that nobody else shows, and the Mini Cell shows it in a window.
- **It is a real slice.** A recipe written on the Mini Cell runs unchanged on the pod. The scheduler, the leases, the pose library and the station descriptors are the same code.

## The cell at a glance

| | |
|---|---|
| Footprint | 8 ft long x 3.5 ft deep x 7 ft tall glass cell, 28 sq ft (a 6 ft, 21 sq ft version exists for a tight window) |
| Rail | One straight rail along the back wall, 7 ft of travel, cut into 12 in lease segments |
| Arms | Two. Arm C (cook) and Arm D (dish). C never passes D. |
| Stations | Cold, Grill, Sides, Plating, Window, Wash. Six stations, left to right, food only moves rightward. |
| Menu | One plate: steak, garlic herb butter, mashed potatoes, grilled asparagus |
| Cook method | Sous vide to doneness, 60 to 90 s per side sear on a 980°F electric infrared charbroiler, one flip |
| Cycle | About 3.6 minutes from start to window, 150 s of which is on the grill |
| Throughput | Design target 30 to 40 plates an hour steady on one grill module. The Phase 0 sim measured 29 an hour at a 30 an hour order rate with a flat queue, and 32 an hour at the ceiling. Demo pacing 12 to 15 an hour so people can follow one plate. |
| Dishes | One plate, one basket, two tongs, one gripper per arm. Plates go through an NSF-listed undercounter high-temp dishwasher. |
| Power | All electric, single service. No gas line. Ventless hood package for a booth; a Type I hood in a shop. |
| Staff | One person, ten minutes in the morning: bag the steaks, fill the baskets, load the mash hopper. |

## Station layout

Six stations on a 30 in deep counter in front of the rail. Raw lives at the far left, clean lives at the far right. Inches are measured along the rail from the left wall.

```
 x (in)   0        12       36       48       60   66       84
          |  COLD  |  GRILL |  SIDES | PLATE  |WIN|  WASH   |
          | drawer | 24in IR| mash + |turntbl |dow| scrape  |
          | + bath | 4 lanes| butter | + fork |   | dishwshr|
          | (SV)   | 2 bskt | dispnsr| tool   |   | dip tank|
          |        | slitter|        | shelf  |   | dry rack|
          +--------+--------+--------+--------+---+---------+
  rail    [==================================================]
  Arm C   |<------------ zone 0 to 60 ------------>|
  Arm D                                 |<--- zone 48 to 84 --->|
  shared                                |48 60|  plating only, one arm at a time
  above the wash: drying rack = the clean plate stack that feeds plating
```

Seen from the front, the public side:

```
          glass front, full height, laminated, no door on this side
   +-----------------------------------------------------------------+
   |  lights                                                 screen  |
   |                                                                 |
   |   [Arm C]                              [Arm D]                  |
   |     |                                     |                     |
   |  ===rail======================================================  |  <- back wall
   |  COLD   GRILL      SIDES   PLATE    WIN   WASH                  |
   | [drwr] [IR broil] [hopper] [turn]  [pass] [dishwasher]          |  <- 30 in counter
   | [bath] [holsters] [butter] [shelf] [chute][dip tank]            |
   +-----------------------------------------------------------------+
     service door and e-stops on the back and ends, never on the public side
```

What each station does:

- **Cold (0 to 12 in).** A refrigerated drawer with bagged sous-vide steaks and per-portion asparagus baskets. The circulator bath sits beside it under the counter, holding the bagged steaks at 130 to 131°F.
- **Grill (12 to 36 in).** A 24 in all-electric infrared charbroiler with four steak lanes and two basket slots. On its left edge: the two tool holsters (red tongs for raw, blue tongs for cooked) and the bag slitter, a fixed razor in a slot.
- **Sides (36 to 48 in).** A heated mashed potato hopper with a piston portioner and a chilled garlic butter puck dropper, both aimed down at the plating turntable.
- **Plating (48 to 60 in).** A three-position turntable. The plate rotates under the mash nozzle, under the butter dropper and to the landing spot where the steak and the asparagus arrive. A small shelf collects dirty tongs and baskets. This is the only station both arms touch, and only one at a time.
- **Window (60 to 66 in).** The pass-through. A finished plate goes out; a dirty plate comes back in on a return chute that drops straight into the wash. The sim found that a 10 in plate does not fit a 6 in slot and the arm cannot reach the sill 38 in from the rail, so the counter slot stays 6 in but the glass opening is 18 in wide (54 to 72 in) and the plate leaves on a tray that slides out through it.
- **Wash (66 to 84 in).** A scrape brush over a waste chute, a sanitizer dip tank for tongs and baskets, an undercounter high-temp dishwasher, and the drying rack above it, which doubles as the clean plate stack. The sim found that these do not fit side by side in 18 in, so they sit in two rows on the 30 in counter: scrape brush and dishwasher rack at the back, return chute landing and dip tank at the front, all inside the arm's reach.

## The three recipes

The full versions, in the robot's own recipe format with every temperature, time and hold, are in [RECIPES.md](RECIPES.md).

**Steak.** A person seasons and vacuum-bags the steaks in the morning. They go into the 130 to 131°F bath and hold there (up to four hours is the target, and that number needs health-code confirmation; see the food safety notes). Per order, Arm C lifts a bag, drags it across the slitter, and tips the steak onto a 980°F lane. Sixty to ninety seconds a side, one flip. A camera above the grill confirms the crust before the steak comes off. The bath sets doneness; the robot only sears and keeps time. On the plate, a chilled garlic herb butter puck lands on the rested steak so people watch it melt.

**Asparagus.** Trimmed, oiled and salted in the morning into a per-portion clamshell wire basket. The basket handle is the gripper interface, so there is no tool change. Arm C lays the basket on a cooler lane, flips it once by rotating the wrist 180° (nothing falls out of a closed basket), and tips it onto the plate.

**Mashed potatoes.** Made in the morning, held hot in the hopper, dispensed by a piston portioner: 150 g onto the plate when the turntable indexes under the nozzle. A fresh batch every hour, and the hopper dumps at its hold limit.

## Two arms, one rail

Arm C is the cook. It owns tongs and baskets and works from Cold to Plating, about 4 ft of travel, in one left-to-right sweep per plate. It never goes right of 60 in. Arm D is the dish arm. It owns plates, the wash, the drying rack and the window, from 48 to 84 in. It carries dirty things rightward at counter height and clean plates leftward at shelf height, over the window, never over the grill.

C is always left of D on the rail. That one non-passing rule is the whole collision model, and it scales: arm i is always left of arm i+1, every arm has a home station, and neighbours share exactly one handoff station. The rail is cut into 12 in segments; a carriage must hold a lease on every segment it is about to enter plus one buffer, and leases are granted in rail order, so two carriages can never hold adjacent leases moving toward each other. In the shared plating band, only one station lease exists at a time and the other arm must be in its tucked pose first. Every job on C ends by releasing plating, and every job on D begins by waiting for it, so deadlock cannot happen. Mechanical end-stops back up the software, and the cell door interlocks to both arms.

Raw meat is only ever handled at the left end, by one arm, with the red tongs. Clean plates are only ever handled at the right end, by the other arm, which touches rims and plate bottoms and nothing raw. The two arms meet only across a finished, cooked plate.

One plate, with the steak already in the bath:

| t (s) | Arm C (cook) | Arm D (dish) |
|---|---|---|
| 0 | basket from cold drawer to grill lane 5 | clean plate from rack to turntable |
| 15 | bag from bath, slit, steak to lane 1 | turntable indexes, mash dispensed |
| 35 | side 1 searing (75 s); C fetches the next order's basket | loads dirty plates from the chute into the dishwasher rack |
| 110 | flip steak, flip basket | dip-rinses the previous order's tongs and basket |
| 185 | steak to plate with the blue tongs, butter puck drops | |
| 200 | basket tipped onto plate; basket and tongs to the dirty shelf | |
| 215 | releases plating | plate to the window; dirty tools from the shelf to the dip tank |

About 90 s of arm time on C and 70 s on D per plate, so the arms overlap four orders. The grill is the limit. The design estimate is 30 to 40 plates an hour for one grill module; the Phase 0 sim measured 29 an hour at a 30 an hour order rate with a flat queue and 32 an hour at the ceiling, so about 30 is the honest number today. The pod's 90 an hour comes from three grill modules and one more cooking arm on a longer rail, not from a faster arm.

## How it scales to the pod

| | Mini Cell | Two-station module | Full pod |
|---|---|---|---|
| Rail | 7 ft | 12 to 14 ft | 20 ft, or a U |
| Arms | 2 | 3 | 4 to 5 |
| Cooking stations | 1 grill | grill + oven or wok | 3 grill modules, 2 woks, 1 oven |
| Footprint | 28 sq ft | about 50 sq ft | 120 sq ft |
| Plates an hour | about 30 measured (30 to 40 target) | 50 to 60 | 90 |

What is identical at every size: the rail profile and 1 m bolt-together sections, the self-propelled carriage and its bus, the tool coupling and holster spec, the 12 in station slot with its quick-connect for 24 V, Ethernet, water and drain, the station descriptor file, the plate, the basket, the tongs, the recipe format, the scheduler and the safety model. The details are in [SCALING.md](SCALING.md).

## Roadmap

| Phase | What | Time | Cost | Exit |
|---|---|---|---|---|
| 0 | Digital twin: the cell in simulation, two arms, the lease scheduler, the recipe format ([sim/](../../sim/README.md)). Underway: first run gives 219 s to the window, 29 to 32 plates an hour, zero collisions, two layout corrections | 2 to 3 weeks | $0 to $200 | 1,000 simulated plates, zero collisions, layout frozen, a clean video |
| 1 | Cold mock cell: real rail, two cheap arms, foam steaks, real plates, no heat | 6 to 8 weeks | $3,000 to $6,000 | 500 cold plates end to end, 1,000 overnight rail cycles with no contact, slitter test passed on real bags |
| 2 | Hot single station: one real arm, the real grill, real steaks, the bath and the slitter | 2 to 3 months | $12,000 to $20,000 | 100 steaks in a row seared to spec, thermal envelope measured, sear table built |
| 3 | Full hot cell and display finish: both real arms, all six stations, glass, lights, window, the dishwasher loop | 3 to 4 months | $25,000 to $35,000 | 500 plates with no hand in the cell, an 8 hour unattended run, washes its own dishes the whole shift |
| 4 | Two-station module: extend the rail, add a third arm and an oven or wok slot, two recipes at once | 3 to 4 months | $30,000 to $50,000 | Second recipe runs with no change to the first; the third arm is added by addition only |
| 5 | Into the full pod: the 120 sq ft box, the pod's own BOM, lockers and packing at the clean end | 6 to 9 months | the pod BOM, $72,000 to $87,000 hardware | 90 an hour peak; the Mini Cell recipes run unchanged |

Through Phase 3 that is roughly 7 to 10 months and $40,000 to $60,000 with one builder; Phases 2 and 3 together are the hot demo tier in the BOM, $38,000 to $47,000 ($44,000 to $54,000 with a 15% contingency). The detailed version, with deliverables, exit numbers, parts, what each phase de-risks and a list of what to do this weekend, is in [PLAN.md](PLAN.md).

## Files

| File | What it is |
|---|---|
| [PLAN.md](PLAN.md) | The master phased plan: Phase 0 through 5 with goals, deliverables, exit criteria, parts, honest cost, honest time, and the first steps for this weekend |
| [EXPERIMENTS.md](EXPERIMENTS.md) | The five hardest problems, each with a cheap, runnable experiment. Experiment 1 is the $40 sous-vide bag slitter test, written step by step |
| [BOM.md](BOM.md) | Three bills of materials: the cold mock, the hot demo on two AgileX PiPER arms, and the mid tier on two FANUC CRX arms matching the pod |
| [RECIPES.md](RECIPES.md) | The robot recipe format, identical at every scale, and the three recipes written in it with temperatures, times, holds and food safety notes |
| [CELL-SAFETY.md](CELL-SAFETY.md) | Safety for a cell the public stands next to: guarding, e-stops, the ISO 10218:2025 note, heat, splash, and food safety for a demo versus serving |
| [SCALING.md](SCALING.md) | What stays identical from Mini Cell to module to pod to fleet, and the few things that change once |
| [../../sim/README.md](../../sim/README.md) | The Phase 0 digital twin (built separately in `sim/`) |

## Where this came from

- [The first-principles design note](../../research/mini-cell-design-fable.md): where the layout, the two-arm split, the dish strategy and the phase plan come from.
- [The web research](../../research/mini-cell-web-research.md): prior art (who tried robot kitchens, what it cost, what failed), arm and rail options with prices, dishwasher options, food safety limits, and the sourced numbers in the BOM.
- [docs/technical-audit.md](../technical-audit.md) and [docs/cip-spec.md](../cip-spec.md): the full pod's arm, rail, wash and sanitation specs the Mini Cell has to stay compatible with.

Every price in these files is a listing seen on 2026-11-18 or an estimate marked "(est)". Get a live quote before ordering anything over a few hundred dollars.
