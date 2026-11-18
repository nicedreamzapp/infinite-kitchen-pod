# Mini Cell: the phased plan

**Status:** Phase 0 underway, 2026-11-18: the sim runs and the first numbers are in. This is the master plan for building the [Mini Cell](README.md) from a simulation to a glass cell that cooks, plates and washes, and then growing it into the full [Infinite Kitchen Pod](../../README.md) by addition only.

The rule behind every phase: spend the cheap money first on the problems most likely to kill the design, and never buy an expensive part until a cheap experiment has shown the part is the right one. Phases 0 and 1 together cost $3,000 to $6,000 and retire four of the five hardest problems. The first cobot is bought in Phase 2, after the rail, the leases, the plate gripper and the bag slitter have all been proven on real hardware.

## What we buy and what we build

The cell is built from open parts we control, and only buys a finished product where building one is not sensible.

| We buy | Why we do not build it | What it would take to replace it |
|---|---|---|
| The robot arms (PiPER, later FANUC CRX) | A reliable 6-axis cobot with a safety-rated controller is years of work and a certification we cannot self-issue | Nothing planned. The arm is a commodity we drive through our own motion layer, so swapping brands is a driver change. |
| The undercounter high-temp dishwasher | NSF-listed, every health inspector knows it, cheaper than a custom spray line | The pod's three-stage wash stays for woks and tools. Plates use a dishwasher at every scale. |
| The infrared charbroiler, the circulator, the refrigerated drawer | UL and NSF listed cooking equipment is the only way a cell that serves food passes inspection | None. These are appliances; the cell treats each as a station with a descriptor file. |
| The ventless hood package (booth only) | UL 710B listing is the fire marshal's requirement, not ours | In a shop with a Type I hood, we skip it. |

Everything else is ours: the rail and carriages, the carriage controllers, the tool changer and holsters, the fork gripper, the slitter, the turntable, the butter dropper, the dip tank, the chutes, the station interface, the scheduler, the recipe format, the pose library, the vision checks, the cell software, the enclosure.

## The five hard problems, and which phase retires each

| # | Problem | Retired in |
|---|---|---|
| 1 | The bag: a wet sous-vide steak out of its bag and onto a lane, every time | Tested cold in Phase 1 (fixture, real bags), retired hot in Phase 2 |
| 2 | Two carriages, one rail, no touching, including arm posture in the shared band | Phase 0 (sim), retired in Phase 1 (1,000 overnight cycles) |
| 3 | Heat and grease at the arm over a 980°F broiler | Phase 2 |
| 4 | Plate handling: a wet, hot plate from the rack into a dishwasher slot and out again | Phase 1 |
| 5 | Doneness without a probe across thickness classes | Phase 2 (sear table), confirmed in Phase 3 |

Each has a cheap experiment with a written protocol in [EXPERIMENTS.md](EXPERIMENTS.md).

---

## Phase 0: digital twin

**Goal.** Prove the layout, the two-arm choreography and the lease scheduler before touching metal, and freeze the station positions so Phase 1 builds to known numbers.

The simulation lives in [`sim/`](../../sim/README.md) and is built as its own sub-project. This plan only states what it has to deliver.

**Deliverables**

1. A MuJoCo (or Isaac) scene of the 8 ft cell: six stations as boxes at the exact inches in the layout, a rail with two carriages, two generic 6-axis arms with the right reach class (626 to 750 mm for the PiPER tier, 1,249 to 1,418 mm for the CRX tier, both selectable).
2. The lease scheduler: 12 in rail segments, segment leases with one buffer, station leases, the shared plating band rule and the tucked pose, implemented as the real module the cell will run, not a sim-only stub.
3. The recipe format from [RECIPES.md](RECIPES.md) parsed and executed end to end: the three recipes become timed station calls, the scheduler maps station types to slots, the arms move.
4. A timed cycle: one plate from order to window, and a steady-state run of 1,000 plates with order arrivals at 30, 40 and 60 an hour.
5. A near-miss log: minimum distance between the two arms every tick, flagged under 50 mm.
6. A clean 60 to 90 second video of the cell cooking, plating and washing, for the pitch and the site.
7. A frozen layout file: every station origin, every pose the arms use, every lease segment, exported as the descriptor files Phase 1 builds to.

**Exit criteria**

- 1,000 simulated plates with zero collisions and zero lease violations at 40 plates an hour.
- Measured steady throughput of at least 30 plates an hour with one grill module (four lanes, 150 s grill time).
- No deadlock across 1,000 plates with randomized order arrival times.
- The same recipe file runs on the 2-arm 7 ft cell and on a 3-arm 13 ft cell in the sim with no edits to the recipe.
- The 6 ft variant (dishwasher under plating) also runs and its throughput is recorded.

**First results (2026-11-18).** The MuJoCo twin in [`sim/`](../../sim/README.md) runs the one-plate cycle in 219 s to the window (the table above says 215) with zero collisions. In continuous service it serves 29 plates an hour at a 30 an hour order rate with a flat queue, and tops out at 32 an hour, which is the low end of the 30 to 40 target before any tuning. It also moved two things in the layout: a 10 in plate does not fit through a 6 in window slot, so the glass opening is 18 in (54 to 72 in) and the plate leaves on a sliding tray; and the 18 in wash zone holds its four stations in two rows, not side by side. Both are now in the layout table and the [README](README.md). Still open from the list above: the 1,000-plate run with randomized arrivals, the 3-arm 13 ft check and the 6 ft variant.

**Parts.** A computer. MuJoCo is free. Optional: a Gymnasium wrapper for later learned-policy work, also free.

**Cost.** $0 to $200 (the $200 is a used GPU or cloud hours if Isaac is chosen over MuJoCo).

**Time.** 2 to 3 weeks.

**What it de-risks.** Problem 2 in software. It also catches layout mistakes (a station the PiPER cannot reach, a plating band that is too narrow for the tucked pose) for free, before plywood is cut.

---

## Phase 1: cold mock cell

**Goal.** Run the full recipe pipeline on real hardware with no heat: a real rail, two cheap arms, foam steaks, real stainless plates, the real gripper designs, the slitter fixture, the turntable. Retire problems 2 and 4 and test problem 1 on real bags.

**Deliverables**

1. An 8 ft 4040 aluminum frame on casters, 30 in deep counter, stations mounted at the frozen Phase 0 positions on a 12 in slot pitch. Every station bolts to the same mounting plane with the same 4-bolt pattern the pod will use.
2. A 2 m rail (OpenBuilds class) with two self-propelled carriages. Each carriage has its own stepper, driver and a Teensy on a CAN bus, speaking the same lease protocol as the sim. The Cemani parts bins and the Pololu order likely cover a driver or two; if not it is about $150 a carriage.
3. Two arms. Baseline: two SO-101 class arms (about $300 each) for the choreography and the lease tests, carrying foam steaks and empty baskets. Recommended addition: one AgileX PiPER (about $3,000, 1.5 kg payload) on the dish carriage for the plate experiment, carried forward into Phase 2 as Arm D. An SO-101 cannot lift a stainless plate; buying the PiPER now instead of later costs nothing extra.
4. The magnetic kinematic tool changer (three-ball mount with a pull magnet, about $60) on Arm C, two tongs in holsters, red and blue.
5. The printed fork gripper on Arm D: a fixed two-prong fork that slides under a 10 mm plate rim.
6. The plating turntable (three positions, stepper indexed), the slitter fixture, the dirty-tool shelf, a dish rack and a drying rack in their real positions.
7. Twelve 10 in 430 stainless steak plates with a 10 mm rim, six clamshell wire baskets, foam steaks, vacuum bags.
8. Two USB cameras (over the grill position and over plating) running the vision checks: plate present, item on lane, rack slot empty.
9. The cell software from Phase 0 driving real carriages and arms, with the sim kept in step so a recipe can be run in both and the timings compared.

**Exit criteria**

- 500 cold plates end to end (foam steak, basket, plate) with no hand in the cell, the arms doing every move in the recipe.
- 1,000 overnight rail cycles of the two-carriage choreography with zero contact and a near-miss log showing no gap under 2 in (Experiment 2).
- Fork gripper: 200 picks from a wet plate stack and 200 rack inserts at 99% or better, zero drops (Experiment 4).
- Slitter: 50 real bags with the fixture at 49/50 or better, filmed (Experiment 1, done with a person first, then with the arm).
- Real cycle time within 15% of the sim's cycle time for the same recipe.
- Every station descriptor file from Phase 0 matches what was built, to the inch.

**Parts.** [BOM.md, cold mock tier](BOM.md#tier-1-cold-mock-cell).

**Cost.** $3,000 to $6,000 ($3,000 without the PiPER, about $6,000 with it).

**Time.** 6 to 8 weeks.

**What it de-risks.** Problems 2 and 4 completely. Problem 1 on real bags with a fixture, though not with hot wet steak. It also proves the carriage controller, the tool changer and the station mounting pattern, all of which carry unchanged to the pod.

---

## Phase 2: hot single station

**Goal.** One real arm, the real grill, real steaks. Cook 100 steaks in a row to spec with no hand in the cell. Measure the heat the arm actually sees. Build the sear table. Retire problems 1, 3 and 5 on the cook side.

The rest of the cell stays cold. Arm D is still the Phase 1 dish setup, plates still go to a rack, and nothing is served.

**Deliverables**

1. Arm C becomes a real cobot: an AgileX PiPER (or PiPER-L for the 750 mm reach if the Phase 0 reach check says the 626 mm arm is tight on a 30 in counter). With a 250 to 300 mm tong length and a stainless heat shield on the grill side.
2. The 24 in electric infrared charbroiler, on the real station plate with the real quick-connect, and whichever hood the venue needs: a Type I hood in a shop, or a UL 710B ventless package listed for the broiler at a booth. A portable fume extractor is enough for a garage test run that nobody is served from.
3. The circulator bath (Breville HydroPro, NSF) and a Cambro tank beside the cold drawer, the vacuum sealer, and a written sous-vide HACCP plan draft for the health department conversation.
4. The slitter in its final stainless form at the grill's left edge.
5. The over-grill camera doing crust-color confirmation and missed-flip detection.
6. Thermocouples on the arm at every pose C uses, logged for an hour (Experiment 3).
7. The sear table: thickness class to sear seconds per side, from 12 instrumented steaks (Experiment 5).

**Exit criteria**

- 100 steaks in a row from bath to a rested plate with no hand in the cell, every one slit, placed, flipped and removed by the arm.
- Core temperature after sear within 5°F of target across all three thickness classes, measured on at least 24 of the 100 with an instant-read probe.
- Crust accepted by the camera on 98 of 100, and every camera rejection confirmed right by a person.
- Arm wrist and joint surface temperatures at steady state under the arm's rated ambient with at least 10°C of margin, at every pose, with the shield and standoff that were chosen.
- Bag slit failures under 1 in 100 with hot, wet bags straight from the bath.
- Grease: after 100 steaks, a wipe test on the arm shows no grease past the shield line.

**Parts.** [BOM.md, hot demo tier](BOM.md#tier-2-hot-demo-cell-two-agilex-piper-arms), the cook-side lines.

**Cost.** $12,000 to $20,000 (one PiPER about $3,000; charbroiler $2,500 to $4,000; bath and sealer $900; cold drawer about $1,500; stainless counter, shield and slitter about $2,000; cameras $400; hood $0 at a shop with a Type I hood, up to $9,000 for a ventless package).

**Time.** 2 to 3 months.

**What it de-risks.** Problems 1, 3 and 5 for real. It also settles the arm choice for the display cell: if the PiPER's reach, payload margin on tongs plus a 14 oz ribeye, and thermal behaviour are fine, Phase 3 stays on the PiPER tier; if not, Phase 3 moves to the mid tier before glass is bought.

---

## Phase 3: full hot cell and display finish

**Goal.** Both arms real, all six stations hot and live, glass, lights, the window and the order screen. Washes its own plates and tools for a whole shift. A cell that can stand in a window and run unattended.

**Deliverables**

1. Arm D becomes a real cobot (second PiPER, or both arms move to the mid tier if Phase 2 said so). The fork gripper is remade in stainless.
2. The sides station: heated mash hopper with the piston portioner (150 g), the chilled garlic butter puck dropper, both on their station plates.
3. The wash station: scrape brush over the waste chute, the sanitizer dip tank with a 20 s spray, the undercounter high-temp dishwasher (Noble or 5O7O class), the drying rack as the clean stack. Arm D loads, runs, unloads.
4. The window: pass-through for the finished plate, return chute for the dirty plate straight into the wash.
5. The glass enclosure: laminated glass front and ends, full-height, with a service door on the back, interlocked. Lighting that makes the sear visible from across a room.
6. The order screen on the front glass; a plate is ordered by tapping it.
7. Two CIP spray balls over the counter for the end-of-day wash of the cell itself, on a pump and a 180°F line, so the cell cleans its own counter after the dishwasher has done the plates.
8. The safety package from [CELL-SAFETY.md](CELL-SAFETY.md): e-stops, interlocks, a light curtain or area scanner at the service side, hot-surface guards, fire suppression over the broiler, and a written risk assessment.
9. Reliability instrumentation: every plate logged with its timings, every lease, every vision decision, every fault.

**Exit criteria**

- 500 plates with no hand in the cell, counted across at least five separate runs.
- One 8 hour unattended run at demo pace (12 to 15 plates an hour) with one morning prep, no faults needing a person, and the dishwasher loop keeping up (the clean stack never runs out).
- One 1 hour run at 30 plates an hour or better.
- Every plate: steak core within 5°F of target, mash 150 g plus or minus 10 g, butter puck on the steak, asparagus on the plate, nothing on the floor.
- The cell washes every plate and every tool it used, and a swab of a washed plate passes an ATP test.
- The glass stays clean enough to see through at the end of the run (grease management works).
- The risk assessment is written and every item in it is closed.
- A video of a whole shift, time-lapsed, and a video of one plate in real time.

**Parts.** [BOM.md, hot demo tier](BOM.md#tier-2-hot-demo-cell-two-agilex-piper-arms), all lines. Or the [mid tier](BOM.md#tier-3-mid-tier-two-fanuc-crx-arms-matching-the-pod) if Phase 2 chose it.

**Cost.** $25,000 to $35,000 on the PiPER tier (the second arm, the dishwasher, sides, wash, window, glass, lighting, screen, safety, CIP). Phases 2 and 3 together are the hot demo tier in the BOM: $38,000 to $47,000, or $44,000 to $54,000 with a 15% contingency. About $120,000 more on the mid tier (two FANUC CRX arms, a stainless washdown rail, the bigger broiler and dishwasher, integration).

**Time.** 3 to 4 months.

**What it de-risks.** The display itself: can it run a shift, can people watch it, does the wash loop keep up with the cook loop, does the glass stay clear. And the demo-versus-serving question with the health department, with real equipment to show them.

**Decision at the end of Phase 3.** Show it. Take it to a venue. Let it feed people if the permit is in hand. Everything after this is growth, not proof.

---

## Phase 4: the two-station module

**Goal.** Prove that the slice becomes the pod by addition only. Extend the rail, add a third carriage and arm, add a second cooking station, run two recipes at once.

**Deliverables**

1. The rail extended by one or two 1 m sections to 12 to 14 ft, using the same profile and the same bolt-together joint.
2. A third carriage and arm, with its own home station and a new shared handoff table with its left neighbour.
3. A second cooking slot between the grill and sides: an oven (a ventless multi-cook oven of the pod's class) or an induction wok. This is where the pod's salmon, lobster tail or a wok dish enters.
4. A second recipe (salmon is the natural one: same plate, same sides) written in the recipe format and run alongside the steak with no edit to the steak recipe.
5. The scheduler running three arms with the same non-passing rule and leases, no new code paths.
6. If not already done in Phase 3: the move to the mid tier arms and the stainless washdown rail, because a three-arm cell that serves all day wants IP67 arms and a rail that can be hosed down.

**Exit criteria**

- The steak recipe file from Phase 3 runs with zero edits.
- Two recipes in flight at once, 500 plates mixed, no collisions, no deadlock.
- Throughput of 50 to 60 plates an hour with two cooking stations.
- Adding the third arm took no change to the carriage controller, the tool changer, the station interface or the recipe format. Anything that had to change gets written into [SCALING.md](SCALING.md) as a lesson.

**Parts.** Rail sections, a third arm and carriage, the oven or wok, a second handoff table, more plates and tools. [BOM.md](BOM.md) lists the increments.

**Cost.** $30,000 to $50,000 on top of Phase 3 (on the PiPER tier; add the mid tier delta if that move happens here).

**Time.** 3 to 4 months.

**What it de-risks.** The pod's whole scaling claim: that arms and stations are added, not redesigned. And the three-arm lease logic, which is the same logic the pod's four or five arms will use.

---

## Phase 5: into the full pod

**Goal.** The 120 sq ft pod from the main README, built from Mini Cell modules: three grill modules, two woks, one oven, packing and lockers at the clean end, on a 20 ft rail (or a U), with four to five arms.

**Deliverables**

1. The pod chassis, hood and fire suppression, hot water buffer tank, refrigerated dosing zone, lockers and packing, per the [technical audit](../technical-audit.md) and the [CIP spec](../cip-spec.md).
2. Every Mini Cell station dropped in on its 12 in slot and quick-connect, every Mini Cell recipe run unchanged.
3. The full menu: ribeye, filet, lobster tail, salmon, surf and turf, catch of the day, every one on the same plate with the same three sides.
4. The clean-in-place cycle from the CIP spec, with the spray balls scaled up from the two in the Mini Cell.

**Exit criteria**

- 90 plates an hour peak, 1,200 a day.
- The Mini Cell's steak recipe runs on the pod's grill module 1, 2 and 3 with no edit.
- Every open issue in the main README ([help wanted](../../README.md#status-early-concept-help-wanted)) has an answer from a built cell, not a spreadsheet.

**Cost.** The pod's own BOM: $72,450 to $87,450 in hardware depending on which document is reconciled ([issue #8](https://github.com/nicedreamzapp/infinite-kitchen-pod/issues/8)), plus integration.

**Time.** 6 to 9 months after Phase 4.

**What it de-risks.** Nothing new on the robot side; that is the point. The open pod problems that remain (hot water sizing, hood integration, certification) are pod-level and are tracked in the main README.

---

## Totals

| Through | Time | Cost (cumulative) | What exists |
|---|---|---|---|
| Phase 0 | 2 to 3 weeks | $0 to $200 | A simulated cell and a video |
| Phase 1 | about 10 weeks | $3,000 to $6,000 | A cold cell on real hardware, 4 of 5 problems retired or tested |
| Phase 2 | 4 to 6 months | $15,000 to $26,000 | One real arm cooking real steaks |
| Phase 3 | 7 to 10 months | $40,000 to $60,000 | A display cell that cooks, plates and washes a whole shift |
| Phase 4 | 10 to 14 months | $70,000 to $110,000 | A two-station, three-arm module |
| Phase 5 | 16 to 23 months | $140,000 to $200,000 plus integration | The pod |

One builder, working alongside a day job for the first two phases and more than that from Phase 2 on. Every number is a budget number, not a quote; see [BOM.md](BOM.md) for what is sourced and what is estimated.

---

## Start this weekend

None of this needs a purchase order. Saturday and Sunday, in order:

1. **Run the slitter test.** [Experiment 1](EXPERIMENTS.md#experiment-1-the-bag-slitter-test) is a $40 fixture from the hardware store, 25 steaks and a vacuum sealer. Film every trial. By Sunday night problem 1 has a number.
2. **Build the sear table at the same time.** The steaks from Experiment 1 are the steaks for [Experiment 5](EXPERIMENTS.md#experiment-5-doneness-without-a-probe). Measure thickness, bath them, sear them on whatever hot flat metal is at hand, probe the core. Twelve of the twenty-five give the first table.
3. **Order the long-lead cheap parts.** Twelve 430 stainless 10 in plates with a rim, six clamshell wire grill baskets, two pairs each of red and blue tongs, a 3-ball kinematic mount set and pull magnets, two OpenBuilds 1000 mm belt bundles, two NEMA 23 steppers if the parts bins come up short. About $900 total.
4. **Print the fork gripper.** The design is a two-prong fork sized to a 10 mm rim; print two, one for each rim width to be tested, so [Experiment 4](EXPERIMENTS.md#experiment-4-plate-handling) is ready the day the plates arrive.
5. **Open the sim.** Read [sim/README.md](../../sim/README.md), run the scene, and watch one plate go through. If the layout looks wrong at any station, now is the free time to move it.
6. **Write the health department email.** Not sent, just drafted: the sous-vide plan, the 130 to 131°F hold, the four-hour question, and whether a demo that serves nobody needs a permit. The answer decides how Phase 3 is shown.

By Monday: a slit failure rate, a first sear table, parts on the way, a gripper printing, a sim running, and a question drafted for the one outside party whose answer changes the plan.

## Decision points

- **End of Phase 0:** freeze the layout. The 6 ft variant or the 8 ft cell. Reach class confirmed for the PiPER.
- **End of Phase 1:** did the slitter pass at 49/50? If not, the bagless hot-hold fallback (135°F rack, medium instead of medium-rare at four hours) goes into Phase 2 and the bath becomes a hot-hold.
- **End of Phase 2:** PiPER or mid tier for the display cell. Decided by reach, payload margin and the thermal log, not by preference.
- **End of Phase 3:** show it, serve from it, or both. Decided by the health department's answer and the venue.
- **End of Phase 4:** build the pod, or sell the module. Both are valid; the module is a product on its own.
