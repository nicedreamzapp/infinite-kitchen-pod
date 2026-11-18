# Mini Cell: safety for a cell the public stands next to

The Mini Cell is built to be watched from a foot away by people who did not sign anything. Two robot arms, a 980°F broiler, hot plates, a 180°F dishwasher rinse, sanitizer, grease and water, all behind glass, and a window where a hot plate comes out. This file says how the cell protects three groups: the public in front of it, the person who does morning prep and end-of-day service, and the builder who commissions and repairs it. It also says what changes between a demo that serves nobody and a cell that serves food.

The short version: to the public, the Mini Cell is not a collaborative robot. It is a guarded cell. The "collaborative" in a cobot's name means it can be made safe to work beside a trained person after a risk assessment; it does not mean a 980°F tong tip is safe next to a child. The glass, the interlocks and the e-stops do the protecting. The arms' built-in force limiting is the last layer, not the first.

---

## The standards the cell is built against

| Standard | What it covers here | Note |
|---|---|---|
| ISO 10218-1 and -2 (2025 editions) | Robot and robot-cell safety. The 2025 revisions absorbed ISO/TS 15066, the collaborative-operation spec, so there is now one standard for the whole cell. | A full risk assessment of the whole cell (arms, end effectors, grill, dishwasher, water, chemicals) is required even with collaborative arms. Force and speed limiting cannot mitigate hot surfaces or hot tools; those get their own controls. ANSI/RIA R15.06 is the US adoption. |
| ISO 13849-1 | Safety-related control: the e-stop and interlock circuits | Target PL d, category 3, for the e-stop, the door interlocks and the area scanner stop |
| ISO 13850 | Emergency stop function | Red mushroom on yellow, latching, manual reset, at every service point |
| IEC 60204-1 / NFPA 79 | Electrical safety of machinery | Panel build, contactors, grounding, lockout |
| ISO 13857 | Safety distances for reaching over, under and through guards | Sets the window opening size and the glass height |
| UL 710B | Ventless recirculating hood | Required at any venue without a Type I hood |
| UL 300 / NFPA 96 | Wet-chemical fire suppression over cooking equipment | Over the broiler, with automatic power cutoff |
| UL 197 | Commercial electric cooking appliances | Buy listed; never modify a listed appliance's heating circuit |
| NSF/ANSI 2, 4, 169 | Food equipment sanitation; 169 for special-purpose equipment like the cell itself | The dishwasher, drawer, circulator and hopper carry their own listings; the counter, chutes and turntable are built to 169's surface and drainage rules |
| FDA Food Code (2022), Chapter 3 and 4 | Time and temperature, reduced-oxygen packaging (sous vide), warewashing | See the food safety section below |

The research summary behind these is in [research/mini-cell-web-research.md, section 6](../../research/mini-cell-web-research.md). Nothing here is a legal opinion. Before any public showing, a safety engineer reviews the risk assessment and the local fire marshal and health department see the cell.

---

## The layers, outside in

### 1. Guarding: the glass

- Full-height laminated glass on the public front and both ends, in a stainless frame, floor to 7 ft. Laminated, not just tempered, so a breakage holds together; polycarbonate only on panels more than 24 in from any heat source, because it clouds and softens near a broiler.
- No door, no hinge, no removable panel on the public side. Service access is a single interlocked door on the back wall.
- The glass is set back so that no one standing at the glass can reach the window opening and the plating turntable at the same time (ISO 13857 reach-over distances set the exact numbers once the window height is fixed).
- A 4 in stainless kick plate and a 12 in standoff rail at the base keep strollers and shoes off the glass and mark the line the public does not cross.

### 2. The window

The only opening to the public, and the one place a hot plate meets a hand.

- The pass-through is a sliding sash the dish arm opens from inside, 12 in wide by 5 in tall: a plate fits, a forearm does not reach the turntable (ISO 13857 through-opening table).
- A light curtain across the window opening on the inside. If anything breaks the curtain while the sash is open and the dish arm is not at its window pose, both arms go to a monitored stop.
- The plate lands on an insulated shelf outside the glass; the arm releases, withdraws, and the sash closes before the arm moves again. The plate is 430 stainless, it leaves the dishwasher at 160°F and reaches the window with a hot steak on it; the shelf is marked "hot plate" in two languages and lit.
- The return chute is a one-way flap below the shelf. A plate goes in and drops to the wash; a hand cannot follow it (the chute turns 90° and is 4 in tall).

### 3. Interlocks

- The rear service door has a dual-channel safety interlock with guard locking. Opening it with the cell running is impossible; requesting it brings both arms to a safe stop at their home poses, cuts the broiler elements and the dishwasher, and then unlocks. Closing it does not restart anything; a deliberate reset at the panel does.
- The broiler cannot energize unless the door is closed and locked, the hood (if any) is running, the fire suppression is armed, and the over-grill camera is live.
- The dishwasher door is a station the dish arm opens; its own switch stops the machine when open, and the arm's rack and unrack poses are only reachable with that switch reading "open".

### 4. Emergency stops

- Four latching e-stops: one at the service door, one at each end of the cell on the outside of the end glass, and one at the prep bench. A fifth on a 15 ft pendant for commissioning.
- An e-stop cuts arm power through the safety relay (category 0 stop for the arms, category 1 for the carriages so they brake rather than coast), cuts the broiler elements, the turntable, the dispenser pistons and the dishwasher, and leaves the lights, the cameras, the logging and the bath circulator running (a bath that goes cold is a food safety event, not a safety event).
- Reset is manual, at the panel, after the fault is cleared and the cell has been inspected through the glass.

### 5. Speed and separation inside the cell

- The arms run at a monitored speed limit when any interlock is in a transition state and at full speed only when the cell is sealed.
- An area scanner on the service side (the back and ends, where a person can approach the door) slows the arms as someone comes within 1 m of the door and stops them at 0.5 m, so a tech reaching for the door never meets an arm at speed.
- The carriages have mechanical end-stops at each arm's zone limit, independent of the lease software, so even a software fault cannot drive C into D.

### 6. Heat

- The broiler's front and sides carry a stainless radiant shield to the counter; the only open face is the top, which the arm uses.
- A hot-surface thermocouple on the counter at the plating turntable and one at the window shelf; the cell logs them and marks the shelf red on the screen when it is over 140°F.
- The cook arm's tongs are 250 to 300 mm so the arm's wrist never passes over the broiler surface, and the arm wears a stainless shield on the grill side; the thermal envelope comes from [Experiment 3](EXPERIMENTS.md#experiment-3-heat-and-grease-at-the-arm).
- Fire: UL 300 wet-chemical nozzles over the broiler with a fusible link and automatic power cutoff, exactly as the pod's audit specifies, plus a portable K-class extinguisher at the prep bench. Grease: the broiler's drip tray is emptied by the prep person daily and the hood filters on the hood vendor's schedule.

### 7. Water, chemicals and electricity

- The dishwasher, the dip tank and the CIP spray balls are the only water inside the cell. Every electrical device in the wash zone is IP65 or in an IP65 enclosure; the arms on the PiPER tier are not, so the dish arm gets a sleeve, the wash zone gets a splash shield, and the cell is wiped, never hosed, at that tier. The mid tier's IP67 arms and stainless rail lift that restriction.
- Sanitizer (quat or peracetic acid, 150 to 250 ppm in the dip tank) is dosed by a pump from a sealed jug under the counter; nobody mixes anything by hand. Concentration is logged.
- The CIP spray balls run only when the cell is locked and the arms are parked.
- Single electrical service with a lockable disconnect on the back wall, GFCI protection on every circuit in the wash zone, and a 2 in air gap on the drain per the pod's CIP spec.

### 8. The arms themselves

- Each arm's controller is set to its collaborative mode with the lowest force and speed limits that still make the cycle time, as a last layer for the person servicing the cell. To the public this layer never matters, because the public never shares space with the arms.
- The tool changer's pull magnet is sized so a tool cannot release under its own load plus 3 g of acceleration, and the holsters have a detent, so a tong cannot be thrown.
- Nothing the arms carry is sharp. The only blade in the cell is the slitter's, fixed in its cartridge, edge away from the public, behind the broiler's shield.

---

## Risk assessment: the starting table

The full assessment is a working document that lives with the cell; this is its seed. Severity and likelihood are rated before controls, then the residual is rated with them.

| Hazard | Where | Who | Before | Controls | After |
|---|---|---|---|---|---|
| Arm strikes a person | service door, during repair | tech | serious / possible | interlock with guard locking, area scanner, speed limit, e-stops, cobot force limit | minor / unlikely |
| Arm strikes a person | window | public | serious / unlikely | window size per ISO 13857, light curtain, sash sequence, arm withdraws before sash closes | negligible / rare |
| Hot plate burn | window shelf | public | moderate / likely | insulated shelf, marking, shelf temperature on screen, plate rests before pass-out | minor / possible |
| Hot tong or steak contact | inside cell | tech | serious / possible | door interlock, arms home and broiler off before unlock | minor / rare |
| Fire at the broiler | grill | all | severe / possible | UL 300 suppression, power cutoff, drip tray schedule, camera flare detection stops the recipe | moderate / rare |
| Glass breakage | public front | public | serious / rare | laminated glass, standoff rail, kick plate | minor / rare |
| Arm C and D collide, part thrown | rail | public | moderate / possible | leases, non-passing rule, mechanical end-stops, tucked pose, 1,000-cycle test | negligible / rare |
| Scald from the 180°F rinse | dishwasher | tech | moderate / possible | machine's own door switch, cooldown before unlock, gloves at the bench | minor / unlikely |
| Chemical exposure | dip tank, CIP | tech | moderate / possible | sealed jugs, pump dosing, logged ppm, eyewash at the bench | minor / unlikely |
| Electric shock | wash zone | tech | severe / unlikely | IP65, GFCI, lockable disconnect, lockout procedure | negligible / rare |
| Foodborne illness | any served plate | public | serious / possible | see food safety below; nothing served until the permit and HACCP plan are in hand | minor / unlikely |
| Allergen | garlic herb butter | public | serious / possible | dairy stated on the order screen, no-butter option, butter never touches the mash nozzle | minor / unlikely |

---

## Food safety: a demo versus serving

Two very different cells, legally, and the plan keeps them separate on purpose.

### A demo that serves nobody

The cell cooks, plates and washes, and every plate goes in the bin (or to the crew, out of public view). The research found nothing authoritative on demo exemptions, and in practice (confirm with the venue and the local health department, every time) a show cell that serves no food to the public needs far less than a licensed kitchen: the fire marshal's sign-off on the broiler, the hood and the suppression; the venue's rules on robots, heat and water; and the safety controls above. Still do all of the time and temperature logging, because the logs are the proof the serving version will need, and because a demo that handles raw meat sloppily is a bad demo.

### A cell that serves food

Everything above, plus:

- A food facility permit from the local health department for the cell as a kitchen, with a plan check. The cell's drawings, the equipment list with its NSF and UL listings, and the wash process go in the plan.
- A written HACCP plan for sous vide, because bagged cooking is reduced-oxygen packaging under the Food Code and most departments require a plan and a variance for it. The plan states the bath temperature, the minimum and maximum hold, the cold storage before and after, the cook-chill rules if steaks are cooked ahead, and the discard rules. **The 4 hour hold at 130 to 131°F is the design target and has not been confirmed; some departments will want 135°F or a shorter hold. The cell runs whatever number the department signs.**
- Hot holding for the mash at 135°F or above, logged, 2 hour hard limit, 60 minute batches.
- Cold holding at 41°F or below for bags and baskets, logged.
- Warewashing by an NSF-listed high-temperature machine with a 180°F final rinse, the rinse temperature logged per cycle, plus the dip tank's sanitizer concentration logged. That is the three-compartment-sink equivalent the inspector will ask about.
- A hand sink at the prep bench with soap and towels. The robot does not need it; the person doing prep does, and the code requires it within reach of the prep area.
- Allergen statement on the order screen and on the window.
- Raw and cooked separation: the red and blue tong rule, the cook arm never touching a clean plate, the dish arm never touching raw food, all written into the plan with the cell's logs as evidence.
- An ATP swab routine on plates, tongs, the turntable and the mash nozzle at open and close, with results logged, so the sanitation claim is measured, not asserted.

The cell's automatic logs (every hold, every rinse, every sanitizer reading, every plate's timings) are the HACCP record. That is one of the strongest arguments for the design: the paperwork a kitchen fakes at the end of a shift, the cell writes in real time.

---

## Show-day checklist

Before the glass is unlocked for the public, every line checked and initialed:

1. All four e-stops tested (press, confirm stop, reset).
2. Service door interlock tested: open request stops arms and cuts the broiler; door will not open until they are stopped.
3. Window light curtain tested with a hand while the sash is open and the arm is away: both arms stop.
4. Area scanner tested at 1 m and 0.5 m from the service door.
5. Mechanical end-stops present on both carriages.
6. Fire suppression armed, inspection tag current, power cutoff linked.
7. Hood running (booth) or Type I hood confirmed (shop), filters clean.
8. Broiler drip tray empty, shield in place, slitter cartridge seated.
9. Bath at 130 to 131°F, log running, bag count and hold clock noted.
10. Hopper at 150°F, log running, batch clock started.
11. Cold drawer at 38°F or below, log running.
12. Dishwasher final rinse at 180°F on a test cycle, log running.
13. Dip tank sanitizer at 150 to 250 ppm by test strip, matching the log.
14. Glass clean, standoff rail in place, hot-plate shelf marking visible and lit.
15. Order screen shows the allergen line.
16. Permit status for the day known: demo only, or serving, and the crew told which.

A cell that fails any line does not open. It cooks for the crew behind closed glass until the line passes.
