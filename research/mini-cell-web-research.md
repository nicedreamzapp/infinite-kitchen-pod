# Mini Cell Web Research: tabletop steak, asparagus, mashed potatoes, self-washing demo cell

Date: 2026-11-18. Method: web searches only, no builds or tests. Every price is a listing seen in search results on this date and swings by seller, tariffs and config, so treat them as budget numbers and get a live quote before ordering. Where I could not verify something I say so. Items marked (est) are my own estimates, not from a source.

I did not read the repo files (README, technical-audit) in full. I only skimmed the README and the start of the audit to confirm the full pod uses a FANUC CRX-10iA/L on a linear track with induction, a 980F infrared charbroiler and a 3-stage wash.

---

## 0. Bottom line

Build the demo around three decisions:

1. Cook the steak sous vide off-cell (or in a bath on the cell edge), then let the robot only sear, plate and probe. This moves doneness control out of the robot's hands. It is the single biggest simplifier.
2. Do not wash in a slow countertop dishwasher. Use a 90 to 120 second high-temp undercounter (or underbar) glasswasher/dishwasher, with a fixed spray-rinse step before it. The arm only needs to rinse, rack and unrack.
3. Pick arms by payload first. A 500 g SO-101 cannot lift a plate. A 600 g Lite 6 is marginal. The AgileX PiPER (1.5 kg, 626 mm reach, about $2,000 to $3,500) is the cheapest arm in this research that can plausibly carry a stainless plate or a steak on tongs. Keep arms out of the splash and radiant heat zones because none of the cheap ones show an IP rating.

---

## 1. Prior art: what worked, what failed, what it cost

| Who | What | Result and cost | Source |
|---|---|---|---|
| Moley Robotics | Two-arm home/commercial robot kitchen | Entry price reported about 80,000 GBP (about $105k), other coverage $330k to $340k. Engadget says it was an off-the-shelf Universal Robots arm. Described as largely vanished after years of delays. | [Engadget](https://www.engadget.com/home/kitchen-tech/a-105000-robot-arm-nobody-needs-cooked-me-a-delicious-lunch-140050065.html?src=rss), [WebProNews](https://www.webpronews.com/the-kitchens-most-stubborn-problem-why-ai-cooking-robots-keep-failing-and-why-one-startup-thinks-it-finally-has-the-answer/) |
| Samsung Bot Chef | CES 2020 salad/stir demo arm | Never shipped, no price ever given. A demo that stayed a demo. | [TechRadar](https://www.techradar.com/news/samsungs-bot-chef-made-me-a-salad-at-ces-2020-and-i-ate-it), [WebProNews](https://www.webpronews.com/the-kitchens-most-stubborn-problem-why-ai-cooking-robots-keep-failing-and-why-one-startup-thinks-it-finally-has-the-answer/) |
| Miso Robotics Flippy | Arm on a cart, fry and grill stations | Sources conflict: about $5,000 install fee and $3,000/month (HR Dive), about $5,000/month (Fortune 2026), RaaS with no upfront cost (Miso 2025). Only about 13 to 14 units installed by end of 2025. Slow real-world rollout. | [HR Dive](https://www.hrdive.com/news/miso-robotics-flippy-2-holds-the-line-for-white-castle/625701/), [Fortune](https://fortune.com/2026/02/26/robot-disruption-fast-food-short-order-cook-flippy-labor-shortage/), [Restaurant Dive](https://www.restaurantdive.com/news/miso-robotics-develops-smaller-faster-flippy-white-castle-jack-in-the-box/738567/) |
| Spyce / Sweetgreen Infinite Kitchen | Automated salad/bowl line | Worked well enough that Sweetgreen sold Spyce to Wonder for $186.4M ($100M cash plus $86.4M stock), closed Dec 2025, Sweetgreen keeps a supply license. Proof that a fixed-menu machine can scale. | [Restaurant Dive](https://www.restaurantdive.com/news/sweetgreen-sells-spyce-to-wonder-186m/804959), [Business Wire](https://www.businesswire.com/news/home/20251226845595/en/Sweetgreen-Completes-Sale-of-Spyce-to-Wonder) |
| Creator (burgers) | Giant custom burger machine, SF | Famous at launch, then closed (Hackaday 2018 "before the restaurant went out of business"), later a Daly City reopening reported. Current status not confirmed. Lesson: a bespoke machine is a heavy, one-off product. | [Hackaday](https://hackaday.com/2018/10/11/i-ate-a-robot-hamburger-before-the-restaurant-went-out-of-business), [SF Chronicle](https://preview-prod.w.sfchronicle.com/food/article/s-f-s-wildly-popular-robot-burgers-are-back-16396589.php) |
| Picnic (pizza) | Robot pizza assembly | Shut down and sold assets (GeekWire, 2026). | [GeekWire](https://www.geekwire.com/2026/robot-pizza-startup-runs-out-of-dough-picnic-shuts-down-sells-assets-to-mystery-buyer/) |
| Chef Robotics | Arm-based portioning/assembly for food factories | $43.1M Series A (March 2025), over 44M servings produced. Works because the task is narrow: portioning, not cooking. | [Robotics 24/7](https://www.robotics247.com/article/chef-robotics-raises-43m-series-a-to-scale-ai-enabled-robots), [Robot Report](https://www.therobotreport.com/chef-robotics-brings-in-43m-to-deploy-more-food-assembly-robots/) |
| Dexai Alfred | Food-serving arm | Pilot of 10 units at military dining (Travis AFB first unit end of 2021). No failure reported, no price found. | [Plant Automation](https://www.plantautomation-technology.com/pressreleases/commercial-kitchen-automation-innovator-dexai-robotics-contracted) |
| Aniai Alpha Grill | Automated two-platen clamshell grill, not an arm | Claims burgers, chicken, steak, pork, salmon in under 2 minutes, 50+ installs, 3M+ items, $19M raised. One reseller lists the 2-platen at $55,200. Company claims, not independent tests. | [DEQ listing](https://deqonline.com/products/aniai-alpha-grill-2-platen-double-sided-autonomous-electric-grill), [Robotics Tomorrow](https://www.roboticstomorrow.com/news/2026/01/20/aniai-expands-automated-grilling-robots-across-us-restaurants-and-enterprise-partnerships-as-total-funding-reaches-19-million/26030/) |
| SeerGrills Perfecta | Home AI grill, measures steak thickness, moves burners | Reviewer called it the best steak he had had. About $5,999. Shows the heat source can move instead of the meat. | [TechRadar](https://www.techradar.com/home/smart-home/the-best-steak-ive-ever-had-was-made-by-an-ai-robot-grill-too-bad-its-so-expensive) |
| Dishcraft Robotics | Robotic dish scrubbing, dish-as-a-service | Raised over $48M (one directory says far less), now listed as no longer operating. Its arm picked dishes with steel in the base, then racked them into a standard sanitizer. Analysts flagged the specialized dishware as an adoption barrier. Price never public. | [Unreasonable Group](https://unreasonablegroup.com/ventures/dishcraft-robotics), [IEEE Spectrum](https://spectrum.ieee.org/dishcraft-robotics-takes-over-dishwashing-from-humans), [Axios](https://www.axios.com/dishcraft-robotics-dish-scrubber-587c65df-c6c7-48ba-a4c7-a6bf58b9e9d8.html) |
| Armstrong Robotics | Arm that feeds existing commercial dish machines, subscription | $12M raised Oct 2025, ramping deployments. Closest live competitor to our wash arm, and it validates "arm plus existing dish machine". | [Robot Report](https://www.therobotreport.com/armstrong-robotics-creating-general-purpose-kitchen-robots-starting-dishwashing/), [Newswire](https://www.newswire.com/news/armstrong-raises-12m-to-bring-general-purpose-robots-to-kitchens-22659296) |
| Stanford Mobile ALOHA | Learned (imitation) mobile bimanual arms | About $32,000. Rinsing a pan and wiping were fine, but shrimp cooking was only 40% success with 20 demos (80%+ claimed with 50 demos on some tasks). Learned cooking is not demo-reliable yet. | [SCMP](https://www.scmp.com/tech/tech-trends/article/3248330/stanford-students-win-hearts-china-us32000-household-robot-can-cook-shrimp-and-wash-pans), [arXiv](https://arxiv.org/abs/2401.02117) |
| BeefBot (Cornell students) | Skewer-and-lower steak grill robot, internal temp monitored, flips once | Hackaday Dec 2017. No cost or failures reported. A tiny steak-specific precedent. | [Hackaday](https://hackaday.com/tag/chef/) |
| YORI | Research dual-arm cooking system, steak-frites demo | Academic paper, not open hardware as far as I could tell. | [arXiv](https://arxiv.org/pdf/2405.11094) |
| LeRobot / SO-101 community | Imitation learning on cheap arms | Examples are toast, wiping plates, ball in cup. I found no public steak policy. | [Hackaday](https://hackaday.com/2025/08/23/lerobot-brings-autonomy-to-hobby-robots), [SO101 plate-wiping hackathon](https://darthgera123.github.io/blogs/hackathon/robot) |

Not found in my searches: usable facts on Hyphen, Nala Robotics, CloudChef or Mujin (those searches returned nothing relevant). Dishcraft's exact shutdown date was not confirmed.

What the pattern says:
- Fixed menu plus narrow task scales (Spyce, Chef Robotics, Aniai). Open-ended learned cooking does not yet (ALOHA, Moley).
- Washing is a real business gap, and the survivor design reuses an existing dish machine (Armstrong), while the one that needed custom dishware (Dishcraft) did not last.
- No robot-run steakhouse exists in anything I found. That is open ground, and also a warning.

---

## 2. Arms for a small, hot, wet demo

| Arm | Payload | Reach | Price seen | IP | Software | Notes |
|---|---|---|---|---|---|---|
| SO-101 (LeRobot) | about 0.5 kg | about 500 mm | $100 to $122 DIY, $230 to $343 sets, retailers up to about $500 | none | LeRobot native | Hobby servos (Feetech STS3215) cut torque at 70 C and one forum user reports gears stripping on stalls. Good as a training/teleop leader and as a prop. Not for plates, grill or water. [RoboticsCenter](https://roboticscenter.ai/hardware/so-101), [Feetech datasheet](https://core-electronics.com.au/attachments/uploads/sts3215-smart-servo-datasheet-translated.pdf) |
| myCobot 280 / 320 (Elephant) | 0.25 kg / 1 kg | 280 / about 320 to 350 mm | $599 to $649 / $2,379 to $2,972 | 320 listed IP42 (one seller only) | Python, ROS | Small reach, light. [OzRobotics](https://ozrobotics.com/shop/cobot-arm-with-1kg-payload-and-all-accessories-mycobot-320-m5/), [Grabarobot guide](https://grabarobot.com/blog/elephant-robotics-price-guide-2026/) |
| UFactory Lite 6 | 0.6 kg | 440 mm | $2,999 official, $3,719 to $4,409 retail | not found | xArm SDK, ROS | Payload is the problem for a steak on tongs. [UFactory](https://www.ufactory.cc/lite-6-collaborative-robot), [RobotShop](https://www.robotshop.com/products/ufactory-6-axis-robot-arm-lite-6-kit) |
| AgileX PiPER | 1.5 kg | 626 mm (L version 750) | about $2,000 to $3,500 arm only, with gripper $4,300+ (EUR) | not found | ROS/ROS 2, AI-focused | Best cheap payload and reach in this list. Variants: PiPER-H 2 kg, PiPER-L 750 mm reach. [AgileX](https://global.agilex.ai/products/piper), [OpenELAB](https://openelab.io/products/agilex-piper-ros-ai-arm), [Generation Robots](https://www.generationrobots.com/en/404258-6-axis-robotic-arm-piper.html) |
| UFactory xArm 6 | 5 kg | 700 mm | about $8,000 to $10,200 (official table says $8,399) | not found | xArm SDK, ROS, linear motor option | Only cheap arm with a matching sold-together rail. [RobotShop](https://www.robotshop.com/products/ufactory-xarm-6-6-dof-robotic-arm-700mm-w-ac-control-box-15m-cables), [Robotics Center](https://www.roboticscenter.ai/learn/robot-arm-pricing-2026) |
| Fairino FR3 | 3 kg | not confirmed | $6,099 | not found | own SDK, ROS | One retailer listing only. [Top3DShop](https://top3dshop.com/robots/collaborative-robots/) |
| Dobot CR3 | 3 kg | 620 mm | $17,000 (UFactory comparison) | not found | Dobot SDK, ROS | [UFactory](https://www.ufactory.cc/?p=4308) |
| Unitree Z1 | Air 2 kg, Pro 3 to 5 kg (retailer) | about 740 mm | $8,990 (Air), $10,599 (Pro), $15,000 (one guide) | not found | Unitree SDK, ROS | [Top3DShop Z1 Pro](https://top3dshop.com/product/unitree-robotics-z1-pro) |
| Annin AR4, Koch, UFactory 850 | not verified | not verified | not verified | not verified | | My searches returned no usable data. Look these up directly before ruling them in or out. |
| FANUC CRX-5iA / 10iA / 10iA/L | 5 / 10 / 10 kg | 994 / 1249 / 1418 mm (my recollection, verify) | CRX-5iA $28k to $43k, CRX-10iA $40k to $52k, CRX-10iA/L $37k to about $38.5k EUR | IP67 on the CRX food-grade models, NSF H1 grease | FANUC | This is the full pod arm. [Vention](https://vention.io/blogs/industrial-automation-design/fanuc-robot-costs-guide-1004), [Grabarobot](https://www.grabarobot.com/blog/fanuc-crx-10ial-price-guide-2026/), [FANUC CRX food-grade](https://crx.fanucamerica.com/?p=8433) |
| UR5e | 5 kg | 850 mm | $29.5k to $36.5k | UR10e with third-party covers IP67 (weak source) | UR | [Robotomated](https://robotomated.com/compare/fanuc-crx-10-vs-ur5e) |
| Yaskawa HC20XP / HS | 20 kg | | not found | IP67 | | [Yaskawa](https://www.yaskawa.eu.com/robotics/robots/sensitive/hs) |

Heat and water rules that follow from this:
- None of the cheap arms show an IP rating. Treat them as dry equipment. Wash them with a splash shield and a fitted arm sleeve, never a hose. Industrial washdown starts at IP67 (the FANUC CRX food-grade and Yaskawa HC20XP lines); IP69K is the high-pressure hot-wash class. Paint can flake under harsh washdown, so coating matters as much as the IP number. [Wired Workers](https://www.wiredworkers.io/blog/food-grade-cobots-options-and-standards/page/7)
- Radiant heat falls off fast with distance. Use long tongs or a long spatula (about 250 to 300 mm) and a stainless heat shield on the arm side of the grill so the wrist never sees the broiler directly. (my engineering judgment, not from a source)
- Servos with a 70 C cutoff (SO-101) should live nowhere near the grill.

---

## 3. Rails (shared linear axis)

| Option | What | Price seen | Washdown | Notes |
|---|---|---|---|---|
| UFactory direct-drive linear motor | 700 mm travel, 1 m/s, needs their AC control box | $3,000 to $5,000 on UFactory pages, $4,560 RobotShop US, $5,714 CAD | Not stated | Works only with xArm. Short. One carriage per rail. [UFactory](https://ufactory.cc/?p=911), [RobotShop](https://jp.robotshop.com/en/products/ufactory-direct-drive-linear-motor-700mm) |
| igus 7th axis for ReBeL / general | Belt-driven drylin ZLW axis, up to 3,000 mm stroke | from about $3,646 (ReBeL package, Spanish page), generic from about 2,248 EUR | Stainless ZLW-1050-ES-FDA exists, designed to avoid dirt traps, price by quote | Best washdown rail found. [igus ReBeL 7th axis](https://www.igus.com/product/22528), [igus ZLW stainless FDA](https://igus.com/product/22616), [igus 7th axis](https://www.igus.eu/info/7th-axis) |
| OpenBuilds V-Slot / C-Beam | Belt or lead screw on aluminum extrusion | 1000 mm NEMA17 belt bundle about $304 (no motor/belt), NEMA23 belt actuator $103 (short) | No (aluminum, open channels) | Cheapest. Fine for a dry demo with an overhead or back-wall mount. [OpenBuilds](https://us.openbuilds.com/linear-actuators), [Abra](https://abra-electronics.com/3d-printers-en/linear-movement/linear-actuators/ob-1070-bundle-1000-nema-17-linear-actuator-bundle-belt-driven-1000mm.html) |
| Misumi stainless linear guides | Stainless rails and blocks | no prices in results | Yes (stainless) | Build your own with a belt or rack drive. |

Shared-rail design notes:
- Two arms on one rail means two carriages, each with its own drive. Budget twice the drive hardware. Keep them in separate zones (cook end, wash end) with a software exclusion zone in the middle for handoffs.
- For 3 to 4 arms, add a second rail tier rather than more carriages on one rail. A two-arm demo is the right first build.
- The full pod's FANUC CRX arm on a track keeps the same logic. Keep rail pitch, carriage interface and station layout identical so the demo scales up.

---

## 4. Cooking the three items at small scale

### Steak
- Recommended: sous vide to a fixed core temperature, then a 60 to 90 second sear. Doneness is guaranteed by the bath, so the robot's job is just "put it on hot metal, turn it once, take it off". Breville HydroPro (NSF) is $599.95 to $699.95. [Breville](https://www.breville.com/us/en/products/sous-vide/csv700.html), [Wasserstrom](https://www.wasserstrom.com/restaurant-supplies-equipment/hydropro-immmersion-circulator-120v-6097567)
- Food safety limits: the Food Code figure quoted in my sources is no more than 4 hours between 41 F and 130 F. Pasteurization needs documented time and temperature (one cited table: about 3.25 hours at 131 F for medium-rare), health departments may treat a long sous vide hold as hot holding at 155 F, and steaks held beyond about 4 hours turn mushy. Commercial use needs a HACCP plan. For a demo, run batches of 1 to 2 hours and discard leftovers. These sources are forums and a vendor page, so confirm against the FDA Food Code. [Breville commercial guidance](https://www.breville.com/us/en/blog/commercial/food-safety-with-sous-vide-cooking.html), [eGullet](https://forums.egullet.org/topic/147739-health-department-and-cooking-technique-safety)
- Sear options:
  - Induction plancha or one-burner induction plus a heavy steel plate. Cleanest, instant on and off, no flame, very robot-friendly. CookTek 36 inch units cost $15k to $20k (too big and costly), an Equipex one-burner countertop induction cooktop is $1,574. [Equipex via KaTom](https://www.katom.com/569-GL3000C.html), [CookTek](https://restaurantsupply.com/cooktek-680401-pl362csg-200-induction-plancha-countertop-36-w-overall)
  - Electric clamshell contact grill. Entry commercial $1,200 to $1,500, heavy duty $2,400 to $3,000. Two-sided contact sears fast but needs a way to open and load the clamshell. [Cadco via Webstaurant](https://www.webstaurantstore.com/cadco-cpg-15f-jumbo-glass-ceramic-clamshell-grill-with-smooth-black-plates-15/79CCPG15F.html), [Proluxe](https://www.webstaurantstore.com/proluxe-csd1515e-vantage-cs-heavy-duty-clamshell-sandwich-grill-with-smooth-plates-15-x-15-cooking-surface-208v-2200w/636CSD1515B.html)
  - Electric infrared salamander/broiler. Admiral Craft 4 kW $800, Equipex SEF-80Q 5 kW $2,572, Hatco SAL-1 $4,667, AMPTO Hereford-E (rated 1562 F) $8,090. None found at a true 1600 F except the AMPTO class. This is the pod's 980 F charbroiler look. Better for the scale-up story, harder for a small arm (open front, radiant heat). [GoFoodservice](https://www.gofoodservice.com/p/equipex-sef-80q), [WebstaurantStore Hatco](https://www.webstaurantstore.com/hatco-sal-1-countertop-electric-salamander-240v-4500w/413SAL1D.html), [RestaurantSupply AMPTO](https://www.restaurantsupply.com/products/ampto-hereford-e-41-inch-infrared-overfire-broiler-single-deck-electric)
- Recommendation: demo uses the induction plate (no flame, small footprint). The scale-up swaps in the infrared broiler without changing the arm program, because both are just "place item here, wait N seconds".
- Handling tip: grip a steak in a small stainless tray or on a fork-style tool, not with parallel jaws. (my judgment)

### Asparagus
- Grill is possible but spears roll and drop through grates. Use a perforated stainless grill basket or a flat plancha plate, 2 to 4 minutes, then tilt onto the plate. Pre-blanching 60 seconds off-cell makes the on-cell time short and consistent. Steam is the other robot-friendly route (a timed steamer with a lifting basket). (my judgment, no source)

### Mashed potatoes
- Do not cook potatoes on the cell. Use a hot-held, pre-made product with a portion dispenser the robot triggers.
- Hold-time data: Idaho Potato Commission says fresh mashed should not be held over 60 minutes on a steam table, dehydrated flakes up to about 75 minutes, granules 30 minutes. Texas A&M's hot holding sheet gives a 2 hour maximum. [Idaho Potato Commission](https://idahopotato.com/dr-potato/print/qa-tips-on-holding-mashed-potatoes), [Texas A&M](https://talcottlab.tamu.edu/wp-content/uploads/sites/108/2019/01/Hot-and-Cold-Holding.pdf)
- Plan: a small bain-marie or heated hopper at 135 F or above (the 135 F hot-hold number is from my background knowledge, verify), a spring or pump portion dispenser, a plate placed under the spout by the arm, and a fresh batch every hour. Idahoan foodservice flakes are the demo-grade ingredient. [Idahoan](https://www.webstaurantstore.com/idahoan-real-3-24-lb-mashed-potatoes-case/104IDA0405.html) I found no price for commercial hot water dispensers or portion dispensers, so those are estimates in the BOM.

### Certifications
- Ventless operation: UL 710B covers appliances with an integral recirculating hood. UL 197 covers commercial electric cooking appliances. NSF 2 and NSF 4 are the sanitation marks (NSF 4 only counts if installed per instructions). Ventless hoods remove smoke and grease but not all aroma or heat. [Alameda County guidance](https://deh.acgov.org/operations-assets/docs/plancheck/Ventilation_Exemption_Guidelines.pdf), [UL recirculating hood doc](https://code-authorities.ul.com/wp-content/uploads/2014/04/ul_RecirculatingHoodSystems.pdf)
- For a demo: I found nothing authoritative on demo exemptions. In practice (my understanding, verify with the venue and local health department) a show cell that serves no food to the public needs far less than a licensed kitchen. Serving samples to the public brings the health department, a permit and a fire-marshal check. Buy equipment that already carries UL/NSF marks so the scale-up is not a redo.

---

## 5. Small-scale dishwashing for a robot

Requirements: one plate, one set of tongs, one asparagus basket, one spatula, one steak tray. A single repeated tool set is the trick, not a general dish pit.

| Machine | Cycle | Price seen | Fit |
|---|---|---|---|
| Bob countertop (Daan Tech) | 20 min express, 90 min eco, plate up to 11.4 inch | $390 to $450 (2020) | Too slow for a live loop. Fine only as a visual prop. [Daan Tech](https://daan.tech/en/discover-bob-mini-dishwasher/specifications/?dt_cn=en), [TechRadar](https://www.techradar.com/reviews/bob-mini-dishwasher-review) |
| Noble underbar high-temp | about 1 to 2 min | $2,199 | Cheapest commercial option. [Webstaurant](https://webstaurant.com/noble-warewashing-htgw-high-temperature-underbar-glass-washer-208v-240v-1-phase/495HTGW22.html) |
| 5O7O / MoTak high-temp undercounter | 90/120/180 s, up to 30 racks/hr | $2,696 to $3,856 listed, MoTak list $6,383 | Good demo size. [KaTom 5O7O](https://www.katom.com/997-MDGWHTB22P.html), [KaTom MoTak](https://www.katom.com/027-DSP3.html) |
| Moyer Diebel 601 series | about 25 racks/hr | $6,030 to $7,749 | Brand-name option for the mid tier. [GoFoodservice](https://gofoodservice.com/p/moyer-diebel-601hrg) |
| Hatco / Heatwave | | no prices found | |

Wash sequence for the dish arm (my design, matches the pod's 3-stage idea):
1. Fixed rinse: arm holds item in front of a bank of hot-water nozzles in a sink (a spray cabinet is easier than a hose). Remove greasy food before the machine.
2. Rack it in the high-temp machine for the 90 to 120 second cycle (the machine does the sanitize).
3. Optional ultrasonic dip for tools (the full pod already does this).
4. Unrack dried items and return them to the cook arm's staging tray.

Making dishes robot-easy:
- Dishcraft's method: steel in the base so the arm can pick by a magnet or a fixed lip. Combined with Armstrong's "use the customer's existing machine" lesson, use standard stainless plates with a single fixed pick lip and one rack with fixed slots. Avoid one-off custom dishware, because that cost Dishcraft adoption. [IEEE Spectrum](https://spectrum.ieee.org/dishcraft-robotics-takes-over-dishwashing-from-humans)
- One shape per tool. Tongs with a large flat grip tab. Magnetic or notched handles help the gripper.
- Stainless over ceramic and glass for a public demo: nothing shatters.

---

## 6. Perception and safety

Doneness and temperature:
- If steak is sous vide, core temperature is set by the bath. The robot only needs surface checks: a thermal camera over the plate to verify plate/grill temperature and sear time, plus an RGB camera for color. Thermal modules: FLIR Lepton 3.5 160x120 about $164 (some stock sold out), Seeed Grove MLX90640 breakout about $84. [FLIR distributor](https://oem.flir.com/lepton), [GroupGets](https://groupgets.com/collections/thermal-imaging?page=1)
- Core temperature check by robot: insert a thermocouple probe by a fixed arm motion into a steak held in a tray. I found no off-the-shelf robot probe for this; treat as custom (small servo plus K-type thermocouple). I did not find a verified Meater price. BeefBot (2017) did something similar with a skewer thermometer. [Hackaday](https://hackaday.com/tag/chef/)
- Learned (imitation) policies are not reliable enough to run the cooking steps on a public stage. ALOHA's shrimp task was 40%. Use scripted waypoints plus camera checks, and use learning only for fine details like regrasp. [arXiv](https://arxiv.org/abs/2401.02117)

Safety near the public:
- ISO 10218-1 and -2 were revised in 2025 and absorb ISO/TS 15066 (collaborative operation), per one summary source. A full risk assessment of the whole cell (arm plus end effector plus grill plus water) is required even with a "collaborative" arm. [Standard Bots](https://standardbots.com/guides/collaborative-robot-safety-standards), [DigiKey](https://www.digikey.at/en/articles/what-are-important-considerations-assessing-cobot-safety)
- Force and speed limiting cannot protect against hot surfaces or hot tools (one source: such risks must be mitigated separately). So: a clear guard (tempered glass or polycarbonate away from heat) between the public and the grill and arm, an e-stop within reach, a laser area scanner or light curtain at the front, and hot-surface covers. [ProcessOnline](https://www.processonline.com.au/content/factory-automation/article/safe-robotics-safety-in-collaborative-robot-systems-1248201885)
- Show floor: confirm trade show or venue rules for robots, fire suppression and water. I found nothing authoritative, so ask the venue early.

---

## 7. Rough BOM

Prices are the seen listings. (est) is my guess. No tariffs, shipping or labor.

### A. Minimal demo cell (two cheap arms), about $20k, about $23k with 15% contingency

| Item | Choice | Cost |
|---|---|---|
| 2 arms | AgileX PiPER (arm only, mid of $2,000 to $3,500, grippers separate) | $5,500 |
| Shared rail | Belt-driven rail, about 1.5 m, 2 carriages, 2 motors/drivers (OpenBuilds-type, not washdown) (est) | $2,000 |
| Tools and grippers | Stainless tongs, tray, basket, 2 gripper sets (est) | $500 |
| Sear station | Equipex one-burner induction $1,574 plus steel plate (est) | $1,700 |
| Smoke control | Portable fume extractor, demo only (est) | $500 |
| Sous vide | Breville HydroPro $600, container and sealer (est) | $900 |
| Mashed potato station | Bain-marie and portion dispenser (est) | $800 |
| Asparagus | Perforated basket, blanching pot (est) | $50 |
| Dishwasher | Noble underbar $2,199 to 5O7O $2,700 | $2,700 |
| Rinse sink and nozzles | Stainless sink, pump, spray bank (est) | $500 |
| Sensors | Thermal camera $164, RGB cameras, probe (est) | $700 |
| Compute | Mini PC or Jetson-class (est) | $1,000 |
| Frame, shields, table | Stainless table, glass guard (est) | $1,500 |
| Safety | E-stop, area scanner (est) | $1,500 |
| **Subtotal** | | **about $19,850** |
| With 15% contingency | | **about $22,800** |

Risks specific to this tier: no IP-rated arms (keep the dish arm behind a splash shield), 1.5 kg payload margin on a loaded plate, and thin software ecosystem compared with the xArm or FANUC lines.

### B. Mid tier (two industrial cobots), about $155k, about $179k with 15% contingency

| Item | Choice | Cost |
|---|---|---|
| 2 arms | FANUC CRX-10iA, about $40k each, food-grade IP67 versions may cost more (verify) | $80,000 |
| Rail | Stainless belt or rack axis, two carriages, igus ZLW-type by quote (est) | $10,000 |
| Tools | Quick-change tool plates, grippers, tongs (est) | $3,000 |
| Sear | AMPTO Hereford-E infrared broiler $8,090 (or induction plancha) | $8,090 |
| Ventless hood | UL 710B recirculating hood (est) | $9,000 |
| Sous vide | HydroPro and bath | $900 |
| Mashed potatoes | Hot hopper and dispenser (est) | $2,000 |
| Dishwasher | Moyer Diebel 601 about $6,400 to $7,700 | $7,000 |
| Rinse station | Stainless sink and spray (est) | $1,500 |
| Sensors | Thermal and RGB cameras (est) | $3,000 |
| Compute | (est) | $3,000 |
| Frame, guarding | Stainless frame, glass (est) | $8,000 |
| Safety | Scanners, fencing (est) | $5,000 |
| Integration and commissioning | (est) | $15,000 |
| **Subtotal** | | **about $155,500** |
| With 15% contingency | | **about $179,000** |

Cheaper in-between: two xArm 6 at about $9,000 plus UFactory linear motors at about $4,500 each is about $27,000 for arms and rails, but each arm gets its own 700 mm track instead of one shared rail.

---

## 8. Scaling to the full pod

- Keep the station layout and tool interface identical: grill station, potato dispenser, wash station, handoff tray, along one rail.
- Write cell logic against an arm-agnostic motion layer (ROS 2 with a thin driver per arm) so PiPER becomes FANUC CRX by swapping the driver and rebuilding waypoints.
- Add three upgrade steps from demo to pod: IP67 arms, a stainless washdown rail, and UL/NSF listed cooking and ventless hood. Each is a swap, not a redesign.

## 9. Open items and gaps

- Verify IP ratings, true reach and gripper options for PiPER and Lite 6 directly with the vendors.
- Get live quotes for igus ZLW stainless axis, FANUC CRX food-grade, and the UL 710B hood.
- No verified prices for: hot water dispensers, mashed potato dispensers, Meater probes, Annin AR4, Koch, UFactory 850.
- Confirm the sous vide hold rules against the current FDA Food Code and the local health department before serving anyone.
- Check venue rules for robots, heat, and water before booking a show.
