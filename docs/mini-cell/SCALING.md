# Mini Cell: what stays identical from mini cell to module to pod to fleet

The Mini Cell is worth building only if growing it is addition, not redesign. This file is the contract that makes that true: the list of things that are the same at every size, the short list of things that change exactly once, and the things that scale by count. If a change to the Mini Cell touches anything in the first list, it is a change to the pod and the fleet too, and it gets a version bump everywhere.

The four sizes:

| | Mini Cell | Two-station module | Full pod | Fleet |
|---|---|---|---|---|
| Rail | 7 ft straight | 12 to 14 ft straight | 20 ft straight or a U | per pod |
| Arms | 2 | 3 | 4 to 5 | per pod |
| Cooking stations | 1 grill module | grill + oven or wok | 3 grill modules, 2 woks, 1 oven | per pod |
| Other stations | cold, sides, plating, window, wash | + handoff table 2 | + dosing zone, packing, lockers | per pod |
| Footprint | 28 sq ft | about 50 sq ft | 120 sq ft | 5 pods per fleet tech |
| Plates an hour | about 30 measured in the sim (30 to 40 target) | 50 to 60 | 90 | 450 per tech |
| Recipes in flight | 1 | 2 | 6 (the whole steakhouse menu) | the same files everywhere |

---

## Identical at every size

### 1. The rail

One profile, in 1 m bolt-together sections with the same joint plate, the same rack (or belt) pitch and the same mounting pattern to the back wall. A longer cell is more sections. The U-rail in the pod is two straight runs and a curve section with the same profile. Nothing on a carriage knows how long the rail is; it knows its lease segments.

### 2. The carriage

Self-propelled: its own motor, drive, controller and limit switches, talking on one bus. The arm bolts to the carriage on one mounting pattern. Adding an arm is adding a carriage. The carriage controller runs the same firmware at every size and speaks the lease protocol; it never moves into a segment it does not hold.

### 3. The lease protocol and the scheduler

12 in segments, segment leases with one buffer, station leases, leases granted in rail order, the non-passing rule (arm i is always left of arm i+1), one home station per arm, one shared handoff station between neighbours, the tucked pose before entering a shared band. The scheduler that runs two arms runs five. Proving it on two arms in Phase 0 and Phase 1 is proving it for the pod; the three-arm module in Phase 4 is the check that nothing was special-cased.

### 4. The tool coupling and holsters

One kinematic coupling spec (three-ball mount, pull magnet, the same plate on every tool), one holster spec with a detent. A tool made for the Mini Cell couples to a pod arm. The pod's wok tools and oven peel use the same plate.

### 5. The station interface

Every station is a 12 in slot (or a multiple) on a fixed mounting plane, with the same 4-bolt pattern and a quick-connect for 24 V, Ethernet, water and drain. A station can be pulled out of the Mini Cell and bolted into the pod's slot 7 and the pod's scheduler will find it by its descriptor. The pod's hot water buffer and CIP manifold feed the same quick-connect the Mini Cell's small pump does.

### 6. The station descriptor

The YAML file that says what a station is, what it accepts, what poses it offers, what sensors it has and what it needs from the quick-connect ([example in RECIPES.md](RECIPES.md#a-station-descriptor)). The scheduler reads descriptors to learn the cell. A new station type is a new descriptor and a new pose library entry, never a scheduler change.

### 7. The plate, the basket and the tongs

The 10 in 430 stainless plate with a 10 mm rim, the clamshell wire basket with the flat handle, the red and blue tongs with the coupling plate. Every pod entree is served on the same plate, so the dish arm, the fork gripper, the rack and the clean stack are the same at every size. The lesson from Dishcraft (custom dishware killed adoption) is answered by making the plate a standard restaurant plate that happens to have a consistent rim, not a proprietary dish.

### 8. The recipe format

Steps addressed to station types, the action and check vocabularies, holds, the meal file ([RECIPES.md](RECIPES.md)). A recipe written on the Mini Cell runs unchanged on the pod. The only way a recipe fails to run on a bigger cell is a missing station type, and it fails loudly at load.

### 9. The pose library conventions

Every station's poses are named in its descriptor (approach, place_lane, flip_lane, hover...) and taught relative to the station's origin on its slot, not to the cell. Moving a station to another slot moves its poses with it. A new arm brand means re-teaching the poses once per station type, not per cell.

### 10. The vision checks

The check vocabulary (plate_present, crust_ok, slot_empty...) is the vision system's entire job list, and each check is implemented once per station type with the same camera placement in the descriptor. The crust reference photos from Experiment 5 are the pod's crust reference photos.

### 11. The safety model

Non-passing arms, segment and station leases, tucked pose, mechanical end-stops, interlocked service door, guarded cell with no shared space with the public, e-stop category and reset rules, the window sequence ([CELL-SAFETY.md](CELL-SAFETY.md)). The risk assessment for the pod starts from the Mini Cell's and adds rows for the new stations; it does not start over.

### 12. The logging schema

Every plate, lease, vision decision, hold reading and fault is logged in the same schema with the same field names. The HACCP record, the reliability counts and the fleet telemetry are the same log. The Mini Cell's 500-plate run and the pod's 1,200-plate day are the same table.

### 13. The morning prep

One person, one checklist: bag the steaks and write the class on the flap, fill the baskets, make the mash and load the hopper, start the hold clocks, run the show-day checklist. The pod adds the dosing cartridges to the list; nothing on the list changes.

### 14. The wash strategy

Plates go through an NSF-listed high-temp dishwasher the dish arm loads and unloads. Tools get a per-order spray and sanitizer dip. The cell itself gets a CIP spray-ball wash at the end of the day. The pod's three-stage ultrasonic wash stays for woks and tools in the big cell, as the CIP spec has it; plates everywhere use the dishwasher.

---

## Changes exactly once

Three things are different between the cheap demo and a cell that serves all day, and each is a swap, not a redesign. The research called these out and the plan schedules them.

| What | Demo | Serving | When it changes |
|---|---|---|---|
| Arm tier | AgileX PiPER, no IP rating, wiped not hosed, sleeves and shields | FANUC CRX food-grade, IP67, NSF H1 grease, washdown jacket | End of Phase 2 or at Phase 4, decided by reach, payload margin and the thermal log |
| Rail metal | Aluminum extrusion, open channels | Stainless washdown axis (igus ZLW FDA class or a stainless rack and pinion), same profile dimensions and joint | With the arm tier |
| Cooking and hood listings | Any electric broiler, portable extractor for a garage, ventless package for a booth | UL 197 listed broiler, UL 710B hood or Type I, UL 300 suppression | Before the first plate is served |

Because the arm is driven through an arm-agnostic motion layer (one thin driver per arm brand), the PiPER to CRX swap is a driver change and a re-teach of the pose library per station type. Because the rail's profile dimensions, segment length and joint stay the same, the carriages, the leases and the station slots do not know the metal changed.

---

## Scales by count

| Thing | Mini Cell | Module | Pod | Rule |
|---|---|---|---|---|
| Rail sections (1 m) | 2 | 4 | 6 to 7 | one per 12 in slot pair plus ends |
| Carriages and arms | 2 | 3 | 4 to 5 | one home station each, one shared handoff with each neighbour |
| Grill modules | 1 (4 lanes) | 1 | 3 | throughput is lanes x 60 / grill seconds, derated 50% for changeover and arm time |
| Sides hoppers | 1 | 1 | 2 | one per 45 plates an hour |
| Dishwashers | 1 underbar | 1 undercounter | 1 door-type or 2 undercounter | racks per hour must exceed plates per hour / plates per rack |
| Plates in circulation | 24 | 36 | 60 | plates per hour x (cycle minutes + rest + wash minutes) / 60, plus 20% |
| CIP spray balls | 2 | 4 | 12 | one per 8 sq ft of counter |
| Cameras | 2 plus 1 thermal | 3 plus 1 | 6 plus 2 | one per cooking station, one per plating, one per wash |
| E-stops | 4 | 5 | 6 plus pendant | one per service point plus one per 8 ft of outside wall |

Nothing in this table needs a new design. The pod's numbers are the Mini Cell's numbers multiplied.

---

## The fleet layer

The fleet is what the pod's business model assumes (one fleet tech covers five pods, $1,200 a month of telemetry and menu software) and it rests on the same invariants.

- **One recipe repository.** Every cell in the fleet runs the same recipe files at the same versions. A recipe is edited once, tested on a Mini Cell (every fleet depot keeps one as the test bench, which is a second reason the Mini Cell exists), and pushed. A cell that lacks a station type a recipe needs refuses it and says so.
- **One descriptor registry.** Every cell reports its descriptors; the fleet knows what every slot in every pod holds, which is how a menu is assigned to a pod and how a part is ordered for it.
- **One log schema.** Telemetry, HACCP records and reliability counts are one stream per cell. A fleet tech's morning view is the same table for every pod, sorted by faults.
- **One safety model.** A risk assessment written for the Mini Cell and extended for the pod is the template for every pod of that configuration; a new configuration (the solid secure pod, the compact kiosk) adds rows, not a new document.
- **One parts list.** Plates, baskets, tongs, coupling plates, holsters, carriage controllers, cameras and spray balls are the same part numbers in every cell, so the depot stocks one of everything.
- **The Mini Cell as the training cell.** New fleet techs learn on a Mini Cell. Every procedure (the show-day checklist, a tool swap, a dishwasher descale, a pose re-teach) is the same on the pod, only longer.

---

## The invariant checklist

Before any change to the Mini Cell is merged, answer these. A "yes" to any of them means the change is a format or interface change and gets a version bump, a note in this file, and a test on the sim's 3-arm 13 ft cell before it lands.

1. Does it change the rail profile, the section length, the joint plate or the segment length?
2. Does it change the carriage mounting pattern, the bus or the lease protocol?
3. Does it change the tool coupling plate, the magnet spec or the holster?
4. Does it change the station slot width, the mounting pattern or the quick-connect?
5. Does it add a field to, or change the meaning of, the station descriptor?
6. Does it change the plate, the basket or the tongs?
7. Does it add a verb or a check to the recipe format, or change what an existing one means?
8. Does it change a pose name or the convention that poses are relative to the station origin?
9. Does it change the safety model: the non-passing rule, the tucked pose, the interlock sequence, the window sequence?
10. Does it change the log schema?

If all ten are "no", the change is local to the Mini Cell and can land with its own tests.
