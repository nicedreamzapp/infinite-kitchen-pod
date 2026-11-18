# Mini Cell: the recipe format and the three recipes

A recipe is a list of steps addressed to station types, not positions. "Put the steak on a grill lane" is a step; "move to x = 24 in" is not. The scheduler maps the types in a recipe to the slots that exist in whatever cell is running it, so a recipe written on the Mini Cell runs unchanged on the two-station module and on the full pod. The format is the same at every scale, and so is the parser.

This file has the schema, the vocabulary of actions and checks, a station descriptor example, and the three recipes: steak, asparagus and mashed potatoes, plus the meal file that combines them and the wash cycle that follows.

Temperatures are in °F because the equipment and the health code use them; the files carry both where it matters.

---

## The schema

Recipes are YAML (JSON is accepted too; the structure is identical). Every file has these top-level keys.

```yaml
recipe: steak_ribeye            # id, lowercase, stable forever
version: 1                      # bump on any change to steps, holds or params
title: Ribeye, sous vide then infrared sear
yield: 1 portion
requires:                       # station TYPES this recipe needs; the cell must have at least one slot of each
  - cold
  - bath
  - slitter
  - grill
  - plating
tools:                          # tools the arm must be able to couple to
  - tongs_red
  - tongs_blue
params:                         # per-order inputs with allowed values
  thickness_class: [A, B, C]    # A = 3/4 in, B = 1 in, C = 1 1/4 in
prep:                           # human steps, morning, listed so the day sheet prints them
  - ...
holds:                          # every time and temperature limit the cell enforces and logs
  - name: bath_hold
    ...
steps:                          # the robot's steps, in order; parallel waits release the arm
  - id: s01
    ...
food_safety:                    # plain-English notes the inspector and the operator read
  - ...
scale_notes:                    # anything that differs by cell size, which should be nothing
  - ...
```

### A step

```yaml
- id: s03                       # unique in the recipe
  arm: cook                     # cook | dish | any
  station: grill                # a station TYPE from `requires`
  action: place                 # a verb from the vocabulary below
  item: steak                   # what is being handled; items are tracked by the scheduler
  slot: lane                    # a slot kind the station offers (lane, basket_slot, position, rack_slot...)
  tool: tongs_red               # the coupled tool required, if any
  params:                       # action-specific values; may reference `params` and `holds`
    ...
  duration_s: 8                 # expected arm time, for the schedule; measured values overwrite it in logs
  timeout_s: 20                 # fault if it takes longer
  verify: [item_on_slot]        # checks that must pass before the next step; from the check vocabulary
  on_fail: retry_once_then_hold # retry_once_then_hold | hold | discard_item | abort_order
```

A `wait` step with `parallel: true` releases the arm to do other orders' steps; the scheduler brings it back when the timer ends. A wait with `parallel: false` keeps the arm hovering at the station.

### Action vocabulary

The whole cell, at every scale, is these verbs. A new verb needs a version bump of the format itself, which is deliberate.

| Action | Meaning | Who |
|---|---|---|
| `pick` | take an item from a station slot with the coupled tool or gripper | either arm |
| `place` | put the held item on a station slot | either arm |
| `flip` | turn the item on its slot over (tongs for a steak, a 180° wrist turn for a basket) | cook |
| `remove` | take an item off a slot and carry it | either arm |
| `tip` | pour the held container's contents onto a target slot (basket onto plate, bag onto lane) | cook |
| `slit` | drag the held bag across the slitter | cook |
| `drain` | hold over the drip tray | cook |
| `dispense` | trigger a dispenser station to deliver a measured shot onto the slot beneath it | none (station) |
| `rotate` | index a turntable to a named position | none (station) |
| `tool_swap` | drop the coupled tool in its holster and couple to another | cook |
| `tool_drop` | leave the coupled tool on the dirty shelf | cook |
| `pass_out` | move a finished plate through the window | dish |
| `take_return` | take a dirty plate from the return chute | dish |
| `scrape` | hold the plate against the scrape brush over the waste chute | dish |
| `rack` | insert the held item into a rack slot | dish |
| `unrack` | take an item out of a rack slot | dish |
| `run` | start a station's own cycle (dishwasher, spray, dip) | none (station) |
| `dip` | hold the item in the dip tank for the spray and sanitize time | dish |
| `wait` | a timed hold; `parallel: true` releases the arm | either |
| `release` | release the station lease (always the last step in the shared plating band) | either |

### Check vocabulary

Every `verify` entry is a camera or sensor check the cell can run, returning pass or fail. The checks are the vision system's whole job list.

`bag_in_tongs`, `slit_full_width`, `item_on_slot`, `slot_empty`, `crust_ok` (color model against the Experiment 5 reference photos), `flipped` (the top face changed), `plate_present`, `plate_empty`, `portion_on_plate` (mass by load cell under the turntable, or area by camera), `puck_on_steak`, `basket_closed`, `rack_slot_empty`, `rack_slot_full`, `door_closed`, `temp_in_range` (named hold), `tool_coupled`, `tool_in_holster`, `window_clear`.

### Holds

A hold is a named time and temperature rule. The cell logs every hold continuously; those logs are the HACCP record.

```yaml
- name: bath_hold
  temp_f: [130, 131]
  temp_c: [54.4, 55.0]
  max_minutes: 240              # TARGET; needs health-code confirmation, see food_safety
  on_expire: discard_batch
  log_every_s: 60
```

### A station descriptor

Every station is a 12 in slot on the mounting plane with a quick-connect for 24 V, Ethernet, water and drain, and a descriptor file that says what it is, what it accepts, and what poses it offers. The scheduler reads the descriptors of whatever cell it is in and maps recipe types to them. This is why recipes never mention positions.

```yaml
station: grill_ir_24in
type: grill
slot_index: 1                   # which 12 in slot(s) on the rail; this one spans 1 and 2
spans: 2
accepts:
  lane: {count: 4, items: [steak], max_temp_f: 980}
  basket_slot: {count: 2, items: [basket], max_temp_f: 650}
offers:
  poses: [approach, place_lane, flip_lane, remove_lane, place_basket, flip_basket, hover]
attached:
  - slitter                     # a sub-station on the grill's left edge
  - holster_red
  - holster_blue
sensors: [camera_overhead, lane_thermocouples]
quick_connect: [24v, ethernet, none, none]   # power, data, water, drain
safety: [hot_surface, radiant]
```

---

## Recipe 1: steak (ribeye, sous vide then infrared sear)

```yaml
recipe: steak_ribeye
version: 1
title: Ribeye, sous vide then infrared sear, garlic herb butter
yield: 1 portion
requires: [cold, bath, slitter, grill, plating, butter_dropper]
tools: [tongs_red, tongs_blue]

params:
  thickness_class: [A, B, C]          # A = 3/4 in, B = 1 in, C = 1 1/4 in; measured and written on the bag at prep
  sear_s_per_side: {A: 60, B: 75, C: 90}   # the sear table; Experiment 5 overwrites these numbers
  target_core_f: [131, 137]           # medium-rare on the plate after the sear carry-over

prep:
  - Pat each ribeye dry, season (salt, pepper), bag one per bag with 2 in of flap above the meat, seal on moist.
  - Measure thickness, write the class letter on the flap.
  - Load bags into the bath rack. Start the bath_hold clock when the bath reads 130°F with the bags in it.
  - Bags that will not be used within the bath_hold limit stay in the cold drawer at 38°F or below.

holds:
  - name: bath_hold
    temp_f: [130, 131]
    temp_c: [54.4, 55.0]
    min_minutes: 90             # a 1 in steak reaches core temperature in about 90 min; thicker takes longer
    max_minutes: 240            # TARGET, NOT CONFIRMED: see food_safety
    on_expire: discard_batch
    log_every_s: 60
  - name: cold_drawer
    temp_f: [34, 38]
    max_minutes: 1440
    on_expire: discard_batch
    log_every_s: 300
  - name: grill_lane
    temp_f: [900, 1000]
    log_every_s: 10
  - name: rest
    max_seconds: 120            # the plating time doubles as the rest; a plate held past this goes out anyway and is logged

steps:
  - {id: s01, arm: cook, station: holster, action: tool_swap, tool: tongs_red, duration_s: 4, verify: [tool_coupled]}
  - {id: s02, arm: cook, station: bath, action: pick, item: steak_bag, tool: tongs_red, duration_s: 6, verify: [bag_in_tongs]}
  - {id: s03, arm: cook, station: slitter, action: slit, item: steak_bag, tool: tongs_red, duration_s: 4, verify: [slit_full_width], on_fail: retry_once_then_hold}
  - {id: s04, arm: cook, station: slitter, action: drain, duration_s: 2}
  - {id: s05, arm: cook, station: grill, action: tip, item: steak, slot: lane, tool: tongs_red, duration_s: 5, verify: [item_on_slot]}
  - {id: s06, arm: cook, station: holster, action: tool_swap, tool: tongs_blue, duration_s: 4, verify: [tool_coupled]}   # red tongs never touch the steak again
  - {id: s07, arm: cook, station: grill, action: wait, params: {seconds: "sear_s_per_side[thickness_class]"}, parallel: true}
  - {id: s08, arm: cook, station: grill, action: flip, item: steak, slot: lane, tool: tongs_blue, duration_s: 6, verify: [flipped]}
  - {id: s09, arm: cook, station: grill, action: wait, params: {seconds: "sear_s_per_side[thickness_class]"}, parallel: true}
  - {id: s10, arm: cook, station: grill, action: remove, item: steak, slot: lane, tool: tongs_blue, duration_s: 5, verify: [crust_ok], on_fail: hold}   # hold = 15 s more on the lane, once
  - {id: s11, arm: cook, station: plating, action: place, item: steak, slot: position, params: {position: land}, tool: tongs_blue, duration_s: 8, verify: [item_on_slot]}
  - {id: s12, arm: none, station: butter_dropper, action: dispense, item: butter_puck, params: {grams: 15, onto: steak}, duration_s: 2, verify: [puck_on_steak]}
  - {id: s13, arm: cook, station: plating, action: tool_drop, tool: tongs_blue, slot: dirty_shelf, duration_s: 3}
  - {id: s14, arm: cook, station: plating, action: release}

food_safety:
  - "SOUS VIDE HOLD TIME NEEDS HEALTH-CODE CONFIRMATION. The design holds bagged steaks at 130 to 131°F for up to 4 hours. The FDA Food Code limit quoted in our sources is no more than 4 hours between 41°F and 130°F; 131°F sits just above that line, and some health departments treat a long sous-vide hold as hot holding and want 135°F. One cited pasteurization table gives about 3.25 hours at 131°F for medium-rare. Commercial sous vide is reduced-oxygen packaging under the Food Code and normally needs a written HACCP plan and often a variance. Until the local department confirms the number in writing, demo batches run 1 to 2 hours and leftovers are discarded, and nothing is served to the public."
  - Raw bags are handled only by the cook arm with the red tongs; the red tongs go to the holster after the tip and are not used again until dipped. The blue tongs touch only cooked meat.
  - The bath temperature, the cold drawer temperature, each bag's time in and time out, and each steak's sear seconds are logged automatically; that log is the time and temperature record.
  - Garlic herb butter contains dairy. The order screen states it. A no-butter order skips s12.
  - Any steak whose crust check fails twice, or that is dropped, is discarded, never re-plated.

scale_notes:
  - None. On the pod the scheduler maps `grill` to whichever of the three grill modules has a free lane.
```

---

## Recipe 2: grilled asparagus (wire basket)

```yaml
recipe: asparagus_grilled
version: 1
title: Grilled asparagus in a per-portion wire basket
yield: 1 portion (about 6 spears, 90 g)
requires: [cold, grill, plating]
tools: [tongs_blue]

params:
  grill_total_s: 180            # 2 to 4 min on the cooler lanes; 180 s is the starting number, flip at half
  blanched: [true, false]       # morning blanch shortens and evens the grill time

prep:
  - Snap or trim 6 spears per portion to 7 in. Optional 60 s blanch and ice bath for thick spears.
  - Toss with oil and salt. Load one portion per clamshell basket, close and latch the basket.
  - Baskets go into the cold drawer, handle out, in the basket rack.

holds:
  - name: cold_drawer
    temp_f: [34, 38]
    max_minutes: 480            # oiled vegetables, same-day use
    on_expire: discard_batch
    log_every_s: 300
  - name: basket_lane
    temp_f: [550, 650]          # the broiler's two basket slots run cooler than the steak lanes
    log_every_s: 10

steps:
  - {id: a01, arm: cook, station: holster, action: tool_swap, tool: tongs_blue, duration_s: 4, verify: [tool_coupled]}
  - {id: a02, arm: cook, station: cold, action: pick, item: basket, tool: tongs_blue, duration_s: 6, verify: [basket_closed]}   # the basket handle is the gripper interface, no tool change
  - {id: a03, arm: cook, station: grill, action: place, item: basket, slot: basket_slot, tool: tongs_blue, duration_s: 5, verify: [item_on_slot]}
  - {id: a04, arm: cook, station: grill, action: wait, params: {seconds: "grill_total_s / 2"}, parallel: true}
  - {id: a05, arm: cook, station: grill, action: flip, item: basket, slot: basket_slot, tool: tongs_blue, params: {method: wrist_180}, duration_s: 5, verify: [flipped]}
  - {id: a06, arm: cook, station: grill, action: wait, params: {seconds: "grill_total_s / 2"}, parallel: true}
  - {id: a07, arm: cook, station: grill, action: remove, item: basket, slot: basket_slot, tool: tongs_blue, duration_s: 5}
  - {id: a08, arm: cook, station: plating, action: tip, item: asparagus, slot: position, params: {position: land, from: basket}, tool: tongs_blue, duration_s: 6, verify: [item_on_slot]}
  - {id: a09, arm: cook, station: plating, action: place, item: basket, slot: dirty_shelf, tool: tongs_blue, duration_s: 3}
  - {id: a10, arm: cook, station: plating, action: release}

food_safety:
  - Oiled raw vegetables are not a hot-hold or a cook-temperature item; the controls are same-day use, cold storage, and a clean basket per portion.
  - Every basket is a dish. It goes through the dip tank between uses and through the dishwasher at the end of the shift.
  - Baskets never go near raw meat; the red tongs never touch a basket.

scale_notes:
  - None. A pod grill module offers the same two basket slots.
```

---

## Recipe 3: mashed potatoes (hot-held, dispensed)

```yaml
recipe: mash_dispensed
version: 1
title: Mashed potatoes, made in the morning, held hot, dispensed by piston
yield: 1 portion (150 g)
requires: [mash_dispenser, plating]
tools: []

params:
  portion_g: 150
  tolerance_g: 10

prep:
  - Make the mash in the morning (foodservice flakes for a demo, real potatoes for service; either way finished at or above 165°F).
  - Load the hopper, confirm the hopper reads 150°F or higher, start the hopper_hold clock.
  - Make a fresh batch every 60 minutes during service. The hopper dumps itself at the hard limit.

holds:
  - name: hopper_hold
    temp_f: [135, 165]          # 135°F is the hot-hold minimum; 150°F is the target so the shot lands hot
    temp_c: [57.2, 73.9]
    max_minutes: 120            # hard limit; 60 min batches in practice
    on_expire: dump_hopper
    log_every_s: 60
  - name: portion_mass
    grams: [140, 160]
    verify_each: true

steps:
  - {id: m01, arm: none, station: plating, action: rotate, params: {position: mash}, duration_s: 2, verify: [plate_present]}
  - {id: m02, arm: none, station: mash_dispenser, action: dispense, item: mash, params: {grams: 150}, duration_s: 3, verify: [portion_on_plate], on_fail: retry_once_then_hold}
  - {id: m03, arm: none, station: plating, action: rotate, params: {position: butter}, duration_s: 2}

food_safety:
  - Hot hold at 135°F minimum. The research's sources say fresh mashed potatoes lose quality after about 60 minutes on a steam table and give 2 hours as a hot-holding maximum, so the batch clock is 60 minutes and the hard dump is 120.
  - The hopper temperature is logged every minute; a reading under 135°F for more than 5 minutes dumps the hopper and raises a fault.
  - The nozzle is the only food-contact surface touched by every portion; it gets a hot-water purge every 30 minutes and goes through the dishwasher at the end of the shift.

scale_notes:
  - None. The pod's sides module is the same hopper, two of them.
```

---

## The meal: the steak plate

A meal file names the recipes on one plate and the order they land, and it owns the plate itself. The dish cycle after the window is part of the meal, because the plate is not done until it is clean again.

```yaml
meal: steak_plate
version: 1
title: Ribeye, garlic herb butter, mashed potatoes, grilled asparagus
requires: [plating, window, wash, rack]
components:
  - {recipe: mash_dispensed, lands: first}
  - {recipe: asparagus_grilled, lands: second}
  - {recipe: steak_ribeye, lands: last}         # the steak lands last so the butter puck is the final thing people see
plate: plate_430_10in

steps_before:                                     # dish arm, before any component lands
  - {id: p01, arm: dish, station: rack, action: unrack, item: plate, slot: clean_stack, duration_s: 6, verify: [plate_present]}
  - {id: p02, arm: dish, station: plating, action: place, item: plate, slot: position, params: {position: mash}, duration_s: 6, verify: [plate_present, plate_empty]}
  - {id: p03, arm: dish, station: plating, action: release}

steps_after:                                      # dish arm, after the cook arm releases plating
  - {id: p04, arm: dish, station: plating, action: pick, item: plate, duration_s: 6, verify: [plate_present]}
  - {id: p05, arm: dish, station: window, action: pass_out, item: plate, duration_s: 8, verify: [window_clear]}
  - {id: p06, arm: dish, station: plating, action: pick, item: tongs_blue, slot: dirty_shelf, duration_s: 4}
  - {id: p07, arm: dish, station: wash, action: dip, item: tongs_blue, params: {spray_s: 20, sanitize_ppm: 200}, duration_s: 24}
  - {id: p08, arm: dish, station: holster, action: place, item: tongs_blue, duration_s: 4, verify: [tool_in_holster]}
  - {id: p09, arm: dish, station: plating, action: pick, item: basket, slot: dirty_shelf, duration_s: 4}
  - {id: p10, arm: dish, station: wash, action: dip, item: basket, params: {spray_s: 20, sanitize_ppm: 200}, duration_s: 24}
  - {id: p11, arm: dish, station: cold, action: place, item: basket, slot: basket_rack, params: {state: empty}, duration_s: 5}   # prep refills it

wash_cycle:                                       # runs whenever the return chute has a plate and the dish arm is free
  - {id: w01, arm: dish, station: window, action: take_return, item: plate_dirty, duration_s: 5, verify: [plate_present]}
  - {id: w02, arm: dish, station: wash, action: scrape, item: plate_dirty, params: {seconds: 4}, duration_s: 6}
  - {id: w03, arm: dish, station: wash, action: rack, item: plate_dirty, slot: rack_slot, duration_s: 6, verify: [rack_slot_full]}
  - {id: w04, arm: none, station: wash, action: run, params: {cycle: high_temp, final_rinse_f: 180}, duration_s: 120, parallel: true}   # when the rack is full or 4 min have passed
  - {id: w05, arm: dish, station: wash, action: unrack, item: plate, slot: rack_slot, duration_s: 6, verify: [temp_in_range]}   # thermal camera: plate above 160°F
  - {id: w06, arm: dish, station: rack, action: place, item: plate, slot: clean_stack, duration_s: 6}   # flash dries in a minute, becomes the next clean plate

holds:
  - name: rest_on_plate
    max_seconds: 120
  - name: dishwasher_final_rinse
    temp_f: [180, 195]
    log_every_s: 5
  - name: dip_tank
    sanitize_ppm: [150, 250]    # quat or peracetic acid per the pod's CIP spec
    log_every_s: 300

food_safety:
  - The dish arm touches plate rims and bottoms, dirty tools and the window. It never touches raw food. The cook arm never touches a clean plate. The two meet only across a finished, cooked plate on the turntable, one arm at a time.
  - A plate that fell, or a plate whose rinse temperature was not confirmed, is set aside in the reject slot and does not re-enter the clean stack.
  - The wash cycle's rinse temperature log and the dip tank's sanitizer concentration log are the sanitation record.
```

---

## Timing, as the scheduler sees it

From the meal file the scheduler builds this plan for one plate, with the steak already in the bath. Arm times are the `duration_s` sums; grill waits are parallel.

| t (s) | Cook arm | Dish arm | Station |
|---|---|---|---|
| 0 | a02 basket from cold | p01 plate from clean stack | |
| 10 | a03 basket to basket slot | p02 plate to turntable | |
| 15 | s02 bag from bath, s03 slit, s04 drain | | m01, m02 mash dispensed, m03 rotate |
| 30 | s05 steak to lane, s06 swap to blue | (free: w01 to w03 on a returned plate) | |
| 35 to 105 | (free: next order's a02, a03) | (free: w04 dishwasher runs) | lane searing |
| 105 | a05 flip basket, s08 flip steak | (free: p06 to p08 dip the previous tongs) | |
| 110 to 185 | (free) | (free: w05, w06 unrack to clean stack) | lane searing |
| 185 | s10 remove, s11 land steak, s12 puck | | |
| 200 | a07, a08 asparagus tipped, a09, s13 tools to shelf | | |
| 215 | s14 release | p04 pick plate, p05 to window | |

About 90 s of cook-arm time and 70 s of dish-arm time per plate, 3.6 minutes from start to window, and the grill as the limit: 30 to 40 plates an hour on four lanes by design, about 30 (29 to 32) as measured in the Phase 0 sim.

---

## Versioning rules

- A recipe's `version` goes up on any change to `steps`, `holds` or `params`. The cell logs the version with every plate.
- The format itself has a version in the parser. Adding a verb or a check bumps it, and every cell in the fleet updates its parser before it accepts a recipe that uses the new verb.
- A recipe that `requires` a station type a cell does not have is refused at load time, with a message that names the missing type. That is the only way a recipe fails to run on a bigger cell: never silently.
