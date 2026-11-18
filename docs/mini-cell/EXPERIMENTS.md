# Mini Cell: the five hardest problems and the cheap experiment for each

Every one of these could sink the design, and every one can be tested for less than the price of a single cobot gripper. Run them in this order; the first one can be done this weekend with a trip to the hardware store and the grocery store.

Each experiment is written as a protocol: materials with prices, build steps, the trial procedure, how many trials, what counts as a pass, and what to do if it fails. Log every trial in a spreadsheet with the fields listed, and film everything. The film is the dataset for the learned-policy work later, and it is also the evidence for the pitch.

| # | Problem | Experiment | Cost | Trials | Pass |
|---|---|---|---|---|---|
| 1 | The bag: a wet sous-vide steak out of its bag and onto a lane | Razor slitter fixture on plywood, tongs, arm-like motions only | $40 fixture, plus groceries | 50 | 49 of 50 clean exits |
| 2 | Two carriages on one rail, no touching, including arm posture | Lease scheduler in sim, then a 2 m rail with two stepper carriages and plywood arm silhouettes, overnight | $350 to $600 | 1,000 cycles | 0 contacts, 0 gaps under 2 in, 0 lease violations |
| 3 | Heat and grease at the arm over a 980°F broiler | Thermocouples on a plywood arm silhouette parked over a real charbroiler at every cook pose | $50 | 5 poses plus a 1 hour park | wrist under rated ambient with 10°C margin |
| 4 | Plate handling: wet, hot plate from rack to dishwasher slot and back | Printed fork gripper, 200 picks from a wet stack, 200 rack inserts | $150 | 400 | 198 of 200 each, zero drops |
| 5 | Doneness without a probe across thickness classes | 12 steaks in three thickness classes, instant-read thermometer, build the sear table | $60 to $120 of steak | 12 | within-class spread under 5°F |

---

## Experiment 1: the bag slitter test

**The problem.** The steak is cooked sous vide, so it arrives at the grill sealed in a wet vacuum bag. The robot has to get it out and onto a lane with no hands, every time, without the meat sticking in the bag, sliding off the tongs, tearing the bag the wrong way, or leaving a strip of plastic on the steak. The design uses a fixed razor slitter at the grill's left edge: the arm holds the bag by its empty top flap, drags the bag across the blade so the bag opens like a chip bag, then tips the steak out onto the lane. One mechanism, no tool change, nothing to insert.

**The question.** With a fixed blade and only the motions a 6-axis arm can make, does the steak come out cleanly 49 times out of 50?

**Why a person does it first.** A person holding tongs, elbow and wrist locked, moving only from the shoulder in straight lines at a counted speed, is a good enough stand-in for an arm to find the fixture geometry and the failure modes. It costs nothing, and by the end of the weekend the fixture is right or it is known to be wrong. The same protocol is rerun on the Phase 1 arm with the same log fields.

### Materials

| Item | Where | Price |
|---|---|---|
| 3/4 in plywood, 12 x 18 in (a scrap or a project panel) | hardware store | $8 |
| Single-edge razor blades, pack of 10 (0.009 in, the standard scraper blade) | hardware store | $4 |
| 1/2 x 1/2 in aluminum angle, 12 in (the guide fence) | hardware store | $5 |
| Wood screws, #8 x 3/4 in, and 2 small machine screws with nuts for the blade clamp | hardware store | $4 |
| 2 bar clamps or 4 wood screws to fix the fixture to the counter edge | hardware store | $12 (or on hand) |
| Half sheet pan (the "grill lane") | kitchen store | $8 |
| Masking tape, a marker | on hand | $0 |
| 12 in stainless tongs with flat jaws | kitchen store | $8 |
| **Fixture subtotal** | | **about $40, less if clamps and tape are on hand** |
| 25 sirloin or chuck steaks, about 8 oz, 3/4 to 1 1/4 in thick (groceries; they get eaten) | grocery | about $250 |
| 50 quart-size vacuum bags | grocery | $15 |
| Vacuum sealer with a "moist" setting | on hand, or $60 | $0 to $60 |
| Immersion circulator, any home unit, and a pot | on hand, or $80 | $0 to $80 |
| Instant-read thermometer (also used for Experiment 5) | on hand, or $20 | $0 to $20 |
| Nitrile gloves, paper towels, a sanitizer spray | on hand | $0 |
| A phone on a tripod, framed on the fixture and the lane | on hand | $0 |
| A second person to call the steps (optional but better) | | |

### Build the fixture (30 minutes)

The fixture is a vertical plywood face with a short horizontal ledge, clamped to the edge of the counter, with a razor blade standing up through the ledge. The bag's front face slides along the plywood face; the blade pokes through that face only, 10 mm above the bag's bottom fold, and cuts a slit across the full width of the bag. The steak behind the ply is scored by at most 3 mm at its bottom edge, which disappears under the sear. Then the bag is tilted forward over the lane and the steak slides out through the open bottom.

1. Cut the plywood into a 12 x 12 in face plate and a 12 x 6 in ledge. Screw the ledge to the bottom of the face plate at a right angle so the face is vertical and the ledge sticks out toward the operator (an L, with the face as the tall leg).
2. Cut a kerf 1 in long across the ledge, 1 in out from the face, centered. Mount one razor blade in the kerf standing vertical, edge toward the direction the bag will travel, and clamp it with the two machine screws through a small plywood strap. The blade must stand exactly 4 mm above the ledge. Measure it with calipers or a stack of four pennies plus a sheet of paper. Note the number; the protocol varies it.
3. Screw the aluminum angle to the face plate as a fence, parallel to the ledge, 10 mm above the blade's top edge. The bag's bottom fold rides against the underside of this fence so the slit always lands 10 mm above the fold.
4. Mark the drag start and end on the ledge with tape, 10 in apart, with the blade in the middle.
5. Clamp the fixture to the counter edge at about elbow height with the face vertical, and put a drip tray (a second sheet pan) directly under the blade.
6. Place the half sheet pan 12 in to the right of the fixture as the lane. Tape a 6 x 9 in rectangle on it as the target. Mark its center.
7. Set the phone so the frame holds the blade, the drip tray and the whole lane.

### Prepare the steaks (the night before or the morning of)

1. Pat 25 steaks dry, salt, and bag one per quart bag. Leave at least 2 in of empty bag above the meat so the top flap is long enough to grip. Add 1 tablespoon of water to each bag to stand in for the juices a four-hour hold produces. Seal on the moist setting.
2. Measure and write each steak's thickness on its bag (this feeds Experiment 5).
3. Bath at 131°F for 90 minutes. Keep them in the bath during the trials; a bag comes out, gets tested, and the steak goes back in a fresh bag for its second trial.

### The robot rules for the person holding the tongs

These are the point of the test. A person who adapts on the fly is not testing the fixture.

- Hold the tongs so the jaws are closed on the flap at its center, 1/2 in below the top edge of the bag, with the bag hanging straight down.
- Lock the elbow and the wrist. Every move comes from the shoulder, in a straight line, at the counted speed: "one-one-thousand" over every 4 in of travel (about 100 mm/s, which is a slow cobot speed).
- Do not look at the bag during the slit. Look at the tape marks. A second person calls each step aloud; if alone, say them aloud yourself.
- One attempt per trial. If the slit fails, log it and do not fix it by hand. A second drag is a logged failure with the reason "needed second pass".
- Never let the free hand touch the bag, the blade or the steak during a trial.

### The trial, step by step

1. Call "pick". Lift a bag from the bath by the flap with the tongs, let it drain over the pot for a 2 count, and move to the fixture's start mark.
2. Call "press". Lay the bag's front face flat against the plywood face with the bottom fold under the fence, leaning the tongs about 10° toward the plywood so the bag stays pressed.
3. Call "drag". Move the bag along the ledge from the start mark to the end mark at the counted speed. The blade should pass through the front ply across the bag's full width.
4. Call "drain". Hold the bag over the drip tray for a 2 count.
5. Call "move". Carry the bag to the lane center, holding it 3 in above the pan.
6. Call "tip". Rotate the tongs forward 60° over a 1 count so the slit faces down over the target, and hold for a 3 count.
7. Call "clear". Move the bag away to the discard bin and open the tongs.
8. Log the trial.

### What to log, every trial

| Field | How to record |
|---|---|
| Trial number, steak id, thickness | from the bag |
| Blade height | mm, as set for this trial |
| Slit length | measure the slit on the discarded bag, mm; the target is full width |
| Clean exit | yes or no: the steak left the bag during the tip hold without any extra motion |
| Landed in target | yes or no, and the distance from the target center in inches |
| Bag fragment on the steak | yes or no |
| Steak scored | depth in mm, measured once per ten trials |
| Juice outside the drip tray | yes or no |
| Time from pick to clear | seconds, from the film |
| Failure type | one of: no slit, partial slit, stuck in bag, slid off tongs, tore wrong, fragment, missed target, needed second pass |

### Trial plan: 50 trials

- Trials 1 to 10: blade at 4 mm. If 9 or 10 are clean, keep 4 mm for the rest. If not, go to 5 mm for trials 11 to 20 and compare.
- Trials 11 to 50: at the chosen blade height, alternating thickness classes so each class sees at least 12 trials.
- Change the blade for a fresh one at trial 26, and note whether the first 25 drifted (a dulling blade shows up as partial slits).
- Every steak is used twice. Rebag with a fresh bag and a tablespoon of water between its two trials; it goes back in the bath for at least 10 minutes before its second trial so the bag is wet and warm again.

### Pass, marginal, fail

- **Pass:** 49 or 50 clean exits of 50, and zero bag fragments on the steak, and every landing within 2 in of target center. The fixture goes into Phase 1 as drawn, remade in stainless for Phase 2.
- **Marginal:** 47 or 48 clean exits, or any fragment. Change one thing (blade height, fence height, lean angle, drag speed), rerun 50. Two marginal rounds in a row count as a fail.
- **Fail:** 46 or fewer. The bag approach is dropped for the fallback below.

Write the result in this file under a "Result" heading with the date, the blade height that worked, the failure tally and a link to the films.

### Fallback if it fails

The bagless hot-hold rack. Steaks are cooked sous vide in the morning, taken out of their bags by the person doing prep, and held bare on a covered rack at 135°F in a humidity-controlled holding cabinet. The arm picks a bare steak with the red tongs and goes straight to the grill. What is lost: at the four-hour mark the steaks are medium rather than medium-rare, and the hold is shorter (two hours is the honest limit before the surface dries). What is gained: no slitter, no bag, one fewer mechanism, and a hold the health department already has a name for. A second fallback is a cut-and-dump plate: the bag lies flat on a small tilting tray, a blade on a slide makes an L cut across one face, and the tray tilts the steak out. More parts, but it keeps the sous-vide hold.

---

## Experiment 2: two carriages, one rail, no touching

**The problem.** Two self-propelled carriages share one rail. Arm C must never pass Arm D, they must never touch, and in the shared plating band one arm must be tucked above the rail before the other can hold a lease there. The scheduler enforces that with 12 in segment leases and station leases; the question is whether the rule set is complete and whether the real carriages obey it at speed.

**Part A: the scheduler in simulation.** Free. Covered by Phase 0 in [sim/](../../sim/README.md): 1,000 plates, zero collisions, zero lease violations, zero deadlocks with randomized order arrivals, and a near-miss log. Do not build Part B until Part A passes, because Part B tests the hardware, not the rules.

**Part B: the overnight rail.**

Materials:

| Item | Price |
|---|---|
| 2 m of 20 x 80 V-slot extrusion (or two 1 m lengths joined with a plate, to test the bolt-together joint) | $60 |
| 2 V-slot gantry plates with wheels | $100 |
| GT3 belt, 6 m, and idlers (one belt per carriage, each driven by its own motor on the carriage) | $40 |
| 2 NEMA 17 steppers and 2 drivers (check the parts bins first) | $60 |
| 2 Teensy 4.x boards and 2 CAN transceivers | $70 |
| 4 limit switches, 4 "whisker" microswitches with 2 in standoff feelers on each silhouette | $20 |
| 1/4 in plywood for two arm silhouettes, one each in the reached pose and the tucked pose (hinged so the carriage can swap pose with a servo) | $15 |
| 2 micro servos for the pose hinge | $10 |
| **Total** | **about $375** (or about $610 with two OpenBuilds 1000 mm belt bundles instead of the loose parts) |

Build: mount the rail on a 2x4 base, one carriage per arm, each carriage carries its own motor, driver, Teensy and a silhouette of the arm cut to the true reach from the Phase 0 layout, with a servo that flips it between reached and tucked. Both Teensys talk to the scheduler on the CAN bus using the exact lease protocol from Phase 0; the scheduler is the same code. Each silhouette carries a whisker switch on the side facing the other arm, set so it trips at a 2 in gap.

Procedure: run the Phase 0 recipe's rail choreography (not the full recipe, just the carriage moves and pose changes) in a loop, 1,000 cycles, overnight, at the sim's speeds. Log every lease request and grant, every whisker trip, every limit switch, and every stall. Film at 1 frame per second.

Pass: 1,000 cycles with zero contact, zero whisker trips, zero lease violations in the log (a carriage entering a segment it did not hold), zero stalls, and the cycle time within 10% of the sim's.

If it fails: a whisker trip with no lease violation means the buffer segment is too small for the arm's real swept volume at speed; add a second buffer segment and rerun. A lease violation means the carriage firmware outran the grant; add a hard rule that the carriage decelerates to a stop at the end of its last held segment, not at the end of its target. A stall means the belt or joint is wrong; it is a hardware fix and does not change the rules.

---

## Experiment 3: heat and grease at the arm

**The problem.** Arm C works over a 980°F infrared broiler, and none of the cheap arms publish an IP rating or a hot-side thermal spec. Before an arm is bought, measure the heat an arm actually sees at every pose it uses, and decide whether the answer is a shield, a standoff, longer tongs, shorter dwell, or nothing.

Materials:

| Item | Price |
|---|---|
| 4 K-type thermocouples with bead tips | $12 |
| A 4-channel USB thermocouple logger, or two MAX6675 breakouts on an Arduino | $35 |
| 1/4 in plywood arm silhouette at the PiPER's dimensions, with the wrist, the forearm, the elbow and the tong tip marked | $10 |
| Aluminum foil and high-temp tape to wrap the silhouette so it does not char | $5 |
| An infrared surface thermometer | on hand, or $20 |
| Access to a charbroiler at operating temperature for 90 minutes: a restaurant friend's unit, a rented unit, or the Phase 2 broiler | $0 to $100 |
| **Total** | **about $50 to $150** |

Build: tape a thermocouple at the tong tip, the wrist (where the arm's first motor would sit), the forearm midpoint and the elbow. Mount the silhouette on a stand that can hold it at each of the recipe's grill poses: place on lane 1, flip on lane 4, remove from lane 1, place a basket on lane 5, and the hover pose the arm uses while waiting for a flip.

Procedure: broiler at full heat for 20 minutes first. Hold each pose for 10 minutes, logging every second. Then park the silhouette for 60 minutes in whichever pose read hottest at the wrist. Then repeat the hottest pose with a 150 x 200 mm stainless sheet as a shield between the broiler edge and the wrist, and again with the tongs lengthened from 250 to 300 mm.

Pass: at every pose, the wrist's projected steady-state temperature (fit the curve from the 60 minute park) is at least 10°C below the arm's rated ambient. The FANUC CRX is rated to 45°C; the PiPER's rating must be confirmed with AgileX before the test, and if it cannot be, 45°C is the assumption. So the target is a wrist under 35°C steady.

Decision table from the result: under 35°C with no mitigation, build with none. 35 to 45°C, the shield goes in. Over 45°C with the shield, the standoff (the arm holds the tongs 300 mm long and the rail sits 2 in further back) and a 40 s maximum dwell over the grill go in, and the recipe's grill waits become hover-away waits. Over 55°C with everything, the cook arm moves to the mid tier (IP67, higher thermal rating) and the plan says so.

Grease: at the end of the 90 minutes wipe the silhouette with a white paper towel at each thermocouple and photograph the towel. Grease past the wrist line means a sleeve on the arm from day one.

---

## Experiment 4: plate handling

**The problem.** Arm D picks a wet, hot plate from a stack and from a dishwasher rack, and inserts a dirty one into a rack slot, hundreds of times a shift. The design is a fixed two-prong fork that slides under a 10 mm plate rim, no tool change, no suction, no fingers. Every miss is a plate on the floor in front of the public.

Materials:

| Item | Price |
|---|---|
| Printed fork gripper, PETG, two copies at two prong spacings | $5 of filament |
| Any arm with 1 kg payload (the Phase 1 PiPER, or an AR4), or a 3-axis manual jig made from drawer slides if there is no arm yet; the jig tests the geometry, the arm tests the whole motion | $0 to $40 |
| 12 ten-inch 430 stainless steak plates with a 10 mm rim | $120 |
| A standard 20 x 20 in dish rack with plate slots | $25 |
| A dish tub of warm water to wet the plates between picks | $0 |
| **Total** | **about $150** |

Procedure: stack 12 plates, wet, in the drying rack position. From a fixed approach pose, pick the top plate by sliding the fork under the rim, lift, carry 24 in, set on the turntable, release. Repeat 200 times, re-wetting the stack every 12. Then 200 rack inserts: pick a plate from the turntable, carry to the rack, insert into a slot, release, and 200 rack removals the other way. Vary the stack height so the pick pose covers 1 to 12 plates. Every 50 picks, substitute a plate straight out of a 180°F rinse to check that a hot wet rim behaves the same.

Log: pick success, insert success, drop, double-pick (two plates lifted), plate rotated more than 10° during carry, time per cycle.

Pass: 198 of 200 picks and 198 of 200 inserts, zero drops of any kind. A drop is an automatic fail of the round regardless of the count.

If it fails: change the plate, not the gripper. Options in order: a 12 mm rim, a chamfer on the rim's underside so the fork self-centers, a shallow ring on the plate bottom the fork can also key into, and last, a magnet in the fork (430 stainless is magnetic, which is why it was chosen) to hold the plate in the carry. The fork stays a fixed two-prong fork; a gripper that has to change tools for plates breaks the dish arm's whole design.

---

## Experiment 5: doneness without a probe

**The problem.** The design has no probe. Doneness comes from the bath temperature plus a sear table by thickness class, and a camera confirms the crust. For that to work, steaks within a thickness class have to come off the sear within a tight core-temperature spread, and the spread across classes has to be handled by the table.

Materials:

| Item | Price |
|---|---|
| 12 steaks, 4 each at 3/4 in, 1 in and 1 1/4 in (use 12 of the 25 from Experiment 1) | $60 to $120 |
| Instant-read thermometer with a thin probe | on hand, or $20 |
| Calipers or a ruler for thickness | on hand |
| The circulator and sealer from Experiment 1 | on hand |
| A sear surface: the Phase 2 broiler if it exists, otherwise a cast-iron plate at its hottest on the biggest burner. The table is per heat source; the cast-iron table is a stand-in, and the broiler table replaces it in Phase 2. | on hand |
| **Total** | **the steak** |

Procedure: measure and label each steak. Bath all 12 at 131°F for 90 minutes. Sear each one with the planned times: 60 s a side for the 3/4 in class, 75 s for 1 in, 90 s for 1 1/4 in, one flip, no pressing. Probe the core in three places immediately off the sear, then again after a 90 s rest (the rest is the plating time in the recipe). Photograph the crust from directly above under the same light every time; these photos become the camera's reference set.

Log: thickness, bath temperature at pull, seconds per side, core immediately off, core after rest, crust photo id, any flare or stick.

Pass: within each thickness class, the after-rest core spread is under 5°F, and the class average lands between 131 and 137°F (medium-rare on the plate after the sear carry-over). Then the sear table is the three times above, adjusted by the result.

If it fails: if the within-class spread is over 5°F, the class is too wide; split into four classes at 1/4 in steps and rerun. If the spread is tight but the average is off, change the seconds, not the bath. If nothing tightens it, the fallback is a thermal camera over the plate reading surface temperature as a proxy at the end of the rest, with a reject-and-resear rule, before any probe is considered.

---

## Keeping score

Each experiment gets a "Result" section added to this file when it is run: date, who ran it, the numbers, pass or fail, what changed, and links to the film and the log. An experiment with no result section has not been run. The plan's phase exit criteria point at these results.
