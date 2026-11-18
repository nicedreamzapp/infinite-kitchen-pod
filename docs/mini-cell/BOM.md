# Mini Cell: bill of materials, three tiers

Three builds of the same cell. The cold mock is Phase 1. The hot demo is Phases 2 and 3 on two AgileX PiPER arms. The mid tier is the same cell on two FANUC CRX arms, the arm the full pod uses, for a cell that serves the public all day and goes straight into Phase 4.

Every price is a listing seen in search results on 2026-11-18 or earlier, swings by seller and config, and is a budget number, not a quote. Items marked **(est)** are estimates with no listing behind them. Links go to the listing the price came from; sources are in [research/mini-cell-web-research.md](../../research/mini-cell-web-research.md). No tariffs, shipping, tax or labor are included unless a line says so.

Things that are the same at every tier and are listed once, under "common parts", at the end.

---

## Tier 1: cold mock cell

Phase 1. No heat, no water, foam steaks, real plates. Proves the rail, the leases, the tool changer, the fork gripper, the slitter and the choreography on real hardware.

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Frame | 8 ft x 30 in x 36 in counter frame, 4040 aluminum extrusion, casters, 3/4 in plywood top | 80/20, Misumi or TNUTZ | $600 (est) | Station mounting plane with the 12 in slot pitch and the 4-bolt pattern drilled now |
| Rail | 2 x 1000 mm OpenBuilds belt-driven linear actuator bundles, joined | [OpenBuilds](https://us.openbuilds.com/linear-actuators), [Abra](https://abra-electronics.com/3d-printers-en/linear-movement/linear-actuators/ob-1070-bundle-1000-nema-17-linear-actuator-bundle-belt-driven-1000mm.html) | $608 | $304 each, no motor or belt in the bundle. The loose-parts version in Experiment 2 is about $375. |
| Carriage drives | 2 x NEMA 23 stepper, driver, Teensy 4.x, CAN transceiver, limit switches | Pololu, PJRC, parts bins | $300 (est) | About $150 a carriage; the Cemani bins and the Pololu order may already cover drivers |
| Arm, cook (C) | SO-101 class arm kit | [RoboticsCenter](https://roboticscenter.ai/hardware/so-101) | $300 | $100 to $500 depending on kit; 0.5 kg payload is enough for foam and tongs |
| Arm, dish (D) | AgileX PiPER, 1.5 kg payload, 626 mm reach, arm only | [AgileX](https://global.agilex.ai/products/piper), [OpenELAB](https://openelab.io/products/agilex-piper-ros-ai-arm) | $3,000 | $2,000 to $3,500 seen. Bought now because an SO-101 cannot lift a plate; carried into Tier 2 as Arm D. Skip it and use a second SO-101 ($300) if the plate test waits for Phase 2. |
| Tool changer | 3-ball kinematic mount, pull magnet, printed holster x2 | McMaster, printed | $60 | Our design, the pod's coupling spec |
| Tongs | 12 in stainless, flat jaws, one red-handled pair and one blue-handled pair, with a printed magnetic coupling plate each | kitchen supply | $40 | |
| Fork gripper | Two-prong fork for a 10 mm rim, printed in PETG | printed | $5 | Remade in stainless in Tier 2 |
| Plates | 12 x 10 in 430 stainless plates with a 10 mm rim | restaurant supply | $120 (est) | 430 so a magnet works; verify rim height on the listing |
| Baskets | 6 x clamshell wire grill baskets, per-portion size, with a flat handle | kitchen supply | $60 | |
| Turntable | 12 in lazy-susan bearing, NEMA 17, 3-position indexer, printed plate cradle | parts bins | $120 (est) | |
| Slitter fixture | Plywood face and ledge, razor blade, aluminum fence | hardware store | $40 | The Experiment 1 fixture, as tested |
| Station mockups | Plywood boxes at the frozen Phase 0 dimensions for cold, grill, sides, window and wash | hardware store | $150 (est) | |
| Dish rack, drying rack | Standard 20 x 20 in plate rack and a wall rack | restaurant supply | $60 | |
| Foam steaks and bags | 10 foam steaks, 50 quart vacuum bags | craft store, grocery | $40 | |
| Cameras | 2 x USB cameras (over grill, over plating) | Amazon | $100 | |
| Compute | Mini PC or a spare laptop | on hand or Amazon | $0 to $400 (est) | Runs the scheduler, the pose library and the cameras |
| Safety | E-stop ring (2 buttons), 24 V PSU, contactor, wiring | AutomationDirect | $200 (est) | Same e-stop circuit as later tiers, on a small scale |
| **Subtotal without the PiPER** | | | **about $3,200** | |
| **Subtotal with the PiPER** | | | **about $6,200** | |

---

## Tier 2: hot demo cell (two AgileX PiPER arms)

Phases 2 and 3. Real food, real heat, real dishwasher, glass, a window. The arms are the cheapest in the research that can plausibly carry a stainless plate or a steak on tongs. They have no published IP rating, so they live behind a splash shield, in a sleeve, with a stainless heat shield on the grill side, and are wiped down, never hosed. PiPER-L (750 mm reach) is the choice if the Phase 0 reach check says the 626 mm arm is tight on a 30 in counter.

### Arms, rail and tooling

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Arms | 2 x AgileX PiPER (or PiPER-L), arm only | [AgileX](https://global.agilex.ai/products/piper), [Generation Robots](https://www.generationrobots.com/en/404258-6-axis-robotic-arm-piper.html) | $5,500 | $2,000 to $3,500 each seen; with a vendor gripper $4,300 and up, which we do not need (one from Tier 1 carries over) |
| Arm sleeves and shields | Fitted silicone sleeves x2, stainless heat shield 150 x 200 mm at the grill edge, splash shield at the wash | custom | $400 (est) | |
| Rail | 2 m belt or rack-and-pinion axis in 1 m sections, two self-propelled carriages | custom on Misumi or OpenBuilds parts | $2,000 (est) | The profile and joint that carry to the pod; aluminum here, stainless in Tier 3 |
| Carriage drives | 2 x stepper or servo, driver, Teensy, CAN, limit switches | Pololu, PJRC | $300 (est) | Same boards as Tier 1 |
| Tool changer and holsters | Stainless 3-ball kinematic coupling, pull magnet, 2 stainless holsters | machined | $200 (est) | |
| Tongs | Red and blue pairs, 250 to 300 mm, with stainless coupling plates | kitchen supply, machined | $120 (est) | |
| Fork gripper | Stainless two-prong fork, machined from the printed Tier 1 design | machined | $300 (est) | |

### Cold and cook

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Cold drawer | Undercounter refrigerated drawer, single, NSF | restaurant supply | $1,500 (est) | The pod's Williams WBCF30 dual-zone is $4,650 in the audit; one drawer is enough here |
| Circulator | Breville HydroPro, NSF | [Breville](https://www.breville.com/us/en/products/sous-vide/csv700.html), [Wasserstrom](https://www.wasserstrom.com/restaurant-supplies-equipment/hydropro-immmersion-circulator-120v-6097567) | $650 | $599.95 to $699.95 |
| Bath tank, lid, rack | Cambro 12 qt tank, lid, bag rack | restaurant supply | $100 | |
| Vacuum sealer | Chamber sealer, small | restaurant supply | $600 (est) | A home sealer works for a demo; a chamber sealer for serving |
| Grill | 24 in all-electric infrared charbroiler, 4 lanes plus 2 basket slots, 208 or 240 V | restaurant supply | $3,500 (est) | $2,500 to $4,000. Verified-price fallback: Equipex SEF-80Q 5 kW infrared unit, [$2,572](https://www.gofoodservice.com/p/equipex-sef-80q). Booth alternative with the same recipe step: Equipex one-burner induction plus a steel plate, [$1,574](https://www.katom.com/569-GL3000C.html) plus $130. |
| Hood, shop | Type I hood already in the building | | $0 | |
| Hood, booth | UL 710B ventless recirculating hood package listed for the broiler | HoodMart or equal | $9,000 (est) | Only for a venue without a hood; the pod's hood plus Ansul line is $8,400 in the audit |
| Fume extractor | Portable, for garage test runs that serve nobody | Amazon | $500 (est) | |
| Slitter | Stainless face, ledge and fence, replaceable blade cartridge | machined | $150 (est) | |
| Over-grill camera | RGB camera in a heat-shielded housing | Amazon | $150 | |

### Sides and plating

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Mash dispenser | Heated hopper with a piston portioner, 150 g shot, NSF | restaurant supply | $1,200 (est) | $800 to $1,500; commercial sauce dispensers do this |
| Butter puck dropper | Chilled magazine, 15 g pucks, solenoid release | custom | $300 (est) | |
| Turntable | Stainless 3-position turntable, stepper indexed | custom | $400 (est) | |
| Dirty-tool shelf | Stainless shelf with tong and basket cradles | custom | $100 (est) | |
| Plating camera | RGB camera over the turntable | Amazon | $100 | |

### Window and wash

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Window | Pass-through with a sliding sash and a return chute to the wash | custom | $600 (est) | |
| Scrape station | Spinning brush over a waste chute with a bin | custom | $400 (est) | |
| Dip tank | Stainless tank with a 20 s spray ring and a sanitizer dose pump | custom | $500 (est) | The pod's per-order sanitize with ultrasonics left off until a test says they are needed |
| Dishwasher | Noble HTGW high-temp underbar, 1 to 2 min cycle, 180°F rinse | [WebstaurantStore](https://webstaurant.com/noble-warewashing-htgw-high-temperature-underbar-glass-washer-208v-240v-1-phase/495HTGW22.html) | $2,199 | Or a 5O7O high-temp undercounter, [$2,696 to $3,856](https://www.katom.com/997-MDGWHTB22P.html), for a 90 to 180 s cycle and 30 racks an hour |
| Racks | 2 x 20 x 20 in plate racks, 1 flatware basket for tongs | restaurant supply | $80 | |
| Drying rack | Wall rack above the dishwasher, the clean plate stack | custom | $200 (est) | |
| Thermal camera | FLIR Lepton 3.5 module, [$164](https://oem.flir.com/lepton), or a Seeed MLX90640 breakout, $84 | FLIR, Seeed | $164 | Plate and rinse temperature verification |

### Cell, display and safety

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Counter and chutes | 8 ft stainless counter with the station mounting plane, waste and return chutes | fabricator | $3,000 (est) | |
| Enclosure | Laminated glass front and ends, stainless frame, interlocked rear service door | glazier, fabricator | $5,000 (est) | Tempered or laminated glass, polycarbonate only away from heat |
| Lighting | LED bars, warm over the grill, neutral elsewhere | Amazon | $300 | |
| Order screen | 15 in touch display on the front glass | Amazon | $500 (est) | |
| CIP | 2 rotating spray balls over the counter, pump, 180°F line | Spraying Systems, Grainger | $800 (est) | End-of-day wash of the counter |
| Compute | Mini PC for the scheduler plus a Jetson-class box for vision | Amazon, NVIDIA | $1,000 (est) | |
| Safety | E-stop ring (4 buttons), door interlock switches, light curtain or area scanner at the service side, contactor, safety relay, hot-surface guards | AutomationDirect, Keyence, SICK | $2,500 (est) | See [CELL-SAFETY.md](CELL-SAFETY.md) |
| Fire | Wet-chemical suppression over the broiler, UL 300 class, or the one built into the booth hood package | Ansul or equal | $2,500 (est) | $0 if the hood package includes it |
| Plates, tools | 24 plates, 12 baskets, 4 pairs of tongs | restaurant supply | $400 (est) | |

### Tier 2 totals

| | |
|---|---|
| Subtotal, shop with a Type I hood | about $38,000 |
| Subtotal, booth with a ventless hood package | about $47,000 |
| With 15% contingency | about $44,000 to $54,000 |
| Of which Phase 2 (cook side only, one arm) | about $12,000 to $20,000 |
| Of which Phase 3 (everything else) | about $25,000 to $35,000 |

Tier-specific risks: no IP-rated arms (sleeves, shields, wipe-down only), 1.5 kg payload margin on a loaded plate or a 14 oz ribeye on 300 mm tongs, a thinner software ecosystem than xArm or FANUC. The cheaper in-between from the research, two UFactory xArm 6 at about $9,000 plus two UFactory 700 mm linear motors at about $4,500 each, gives 5 kg payload for about $27,000 in arms and rails, but each arm gets its own 700 mm track instead of one shared rail, which breaks the design, so it is not a tier here.

---

## Tier 3: mid tier (two FANUC CRX arms, matching the pod)

The same cell with the pod's arm, a stainless washdown rail and listed everything. For a cell that serves the public all day, goes to Phase 4 as is, and whose parts move into the pod.

| Item | Choice | Vendor | Price | Notes |
|---|---|---|---|---|
| Arms | 2 x FANUC CRX-10iA/L, 10 kg, 1,418 mm reach, food-grade IP67, NSF H1 grease | [FANUC CRX food-grade](https://crx.fanucamerica.com/?p=8433), [Vention cost guide](https://vention.io/blogs/industrial-automation-design/fanuc-robot-costs-guide-1004), [Grabarobot](https://www.grabarobot.com/blog/fanuc-crx-10ial-price-guide-2026/) | $80,000 | $37,000 to $52,000 each seen; the pod audit carries $34,500 each. Food-grade versions may cost more; get a quote. CRX-5iA ($28,000 to $43,000) is enough reach for the Mini Cell but not for the pod. |
| Arm jackets | Roboworld silicone and PTFE washdown jacket with air purge, x2 | Roboworld | $6,000 (est) | The pod's spec; needed only if the cell is hosed, not for wipe-down |
| Rail | igus drylin ZLW stainless FDA belt axis, 2 m, two carriages, or an equivalent stainless rack and pinion | [igus ZLW stainless FDA](https://igus.com/product/22616), [igus 7th axis](https://www.igus.eu/info/7th-axis) | $10,000 (est) | By quote; the generic ReBeL 7th-axis package starts about $3,646 and is not stainless |
| Carriage drives | 2 x servo drives on the cell's bus, same lease protocol | | $1,500 (est) | |
| Tool changers | Stainless kinematic couplings, 2 holsters, quick-change plates | machined | $3,000 (est) | |
| Grill | AMPTO Hereford-E infrared overfire broiler, rated 1,562°F | [RestaurantSupply](https://www.restaurantsupply.com/products/ampto-hereford-e-41-inch-infrared-overfire-broiler-single-deck-electric) | $8,090 | Or the 24 in electric IR charbroiler from Tier 2 |
| Hood and fire | HoodMart NAKS VH-36-OVI UL 710B ventless hood with Ansul R-102 UL 300 | pod audit | $8,400 | The pod's line item |
| Cold drawer | Williams WBCF30 dual-zone undercounter drawers | pod audit | $4,650 | |
| Circulator, tank, sealer | HydroPro, tank, chamber sealer | as Tier 2 | $1,350 | |
| Mash and butter | Heated hopper with portioner, chilled puck dropper | | $2,000 (est) | |
| Dishwasher | Moyer Diebel 601 series high-temp undercounter, about 25 racks an hour | [GoFoodservice](https://gofoodservice.com/p/moyer-diebel-601hrg) | $7,000 | $6,030 to $7,749 |
| Rinse and dip station | Stainless sink, spray bank, sanitizer dose | fabricator | $1,500 (est) | |
| Sensors | Thermal and RGB cameras in washdown housings | | $3,000 (est) | |
| Compute and controls | Industrial PC, safety PLC, thermal cameras | Siemens or equal | $3,000 (est) | The pod audit's sensors and controls line is $3,800 |
| Counter, frame, glass | 316L stainless counter and frame, laminated glass, interlocked door | fabricator | $8,000 (est) | |
| Safety | Area scanners, light curtain, e-stop ring, safety relays, guards | SICK, Keyence | $5,000 (est) | |
| Integration and commissioning | Wiring, panel build, risk assessment, arm commissioning | | $15,000 (est) | |
| Plates, tools, racks, lighting, screen, CIP | as Tier 2 | | $2,200 | |
| **Subtotal** | | | **about $170,000** | |
| **With 15% contingency** | | | **about $195,000** | |

That is about four times the hot demo, and almost all of it is the arms, the rail and integration. The honest reason to pay it: IP67 arms can be washed, the rail can be hosed, every appliance is listed, and both arms, the rail and the stations are pod parts that move into the pod in Phase 5 instead of being replaced.

---

## Common parts (same at every tier)

| Item | Price |
|---|---|
| The station descriptor files, the scheduler, the pose library, the recipe files | $0, ours |
| The morning prep kit: cutting board, knife, scale, bag rack, a hand sink at the prep bench (the health code wants one for the person, not the robot) | $300 (est) |
| Consumables per demo day: 40 steaks, 40 bags, 2 bunches of asparagus per 10 plates, 3 kg of mash, 1 lb of garlic herb butter, dishwasher chemical, sanitizer | $450 (est) |

## Lead times to watch

- FANUC CRX: 8 to 16 weeks and a distributor relationship.
- igus stainless axis: by quote, typically 4 to 8 weeks.
- Charbroiler, dishwasher, cold drawer: 1 to 4 weeks from a restaurant supply house.
- PiPER: 2 to 6 weeks from an importer; confirm reach and the ambient rating in writing before paying.
- Glass: 2 to 3 weeks from a glazier once the frame is measured, which means the frame is built first.

## Open quotes

Nothing in the mid tier should be ordered before a live quote on: the FANUC CRX food-grade arms, the igus stainless axis, the UL 710B hood package, and a mash portioner that is actually NSF listed. The research found no verified price for heated hoppers, portion dispensers, or robot-grade probes, so those lines are estimates until a vendor says otherwise.
