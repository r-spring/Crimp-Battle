# Crimp Battle v18: ergonomics, hand safety and behaviour in use

Reviewer lens: where a real hand lands, what can pinch or crush it, what the skin presses on, and how the
device behaves on a table. Measured on the v18 exported meshes with the v04 hand proxy. v18 was not modified.

## Summary

1. 16 findings: 1 critical, 9 major, 4 minor, 2 questions. Nothing was printed and no real hand was used: positions come from a rigid hand proxy, forces from hand calculation.
2. **E-01 (critical, hand safety)**: the pocket between each crimp and its palm wall closes flat to 0 mm from 39.8 to 54.8 mm, 82.5 mm wide, with the winner's own pull behind it. Hooked fingers stay clear; anything else in the pocket does not.
3. **E-03 (major)**: the fastener-free grip lock lets go when the pull points more than about 15 to 30 degrees above level, and nothing then stops the grip. It needs a pull test before two people squeeze it.
4. **E-02 (major)**: the thumb rest face is 15 to 42 mm behind where the thumb pad lands and only 11 mm high. Reaching it takes 61 to 86 degrees of abduction, and its front face is a thumb catch.
5. Next in line: E-04 (at a reach 90 win only 0.21 mm of sled is left in the loser's half), E-07 (only the players' palms hold it down and stop it skating), E-05 and E-06 (palm block and reach depend on a posture nobody has tried yet).

Two postures are used throughout, because the proxy shows two ways to hold this device and v18 does not say which is meant:

- **Flat**: forearm and wrist on the table behind the frame, palm draped up to the block, fingers nearly flat (the posture v16's `HAND_CLEARANCE.md` solved). Palm pitch 17 to 26.5 degrees, wrist crease 33 to 73 mm behind the frame end.
- **Heel on the slope**: wrist crease on the table 15.4 mm behind the frame end, heel of the hand lying on the 45 degree slope, hand arched over the pocket. Knuckle skin 30 to 46 mm above the crimp top, MCP joints flexed 55 to 67 degrees.

Scripts and their output are in `v19/review/ergonomics/`: `measure_geometry.py` (mesh measurements, `geometry.json`), `hand_pose_v18.py` (hand proxy, `hand_pose_v18.json`, `hand_pose_v18.log`), `use_loads.py` (hand calculations, `use_loads.json`). The two measuring scripts were run once on their final versions. `use_loads.py` was run twice: its first lifting calculation was wrong (it counted the palm push without the finger pull that opposes it, and looked at one pivot only), so that part was corrected and rerun.

---

## E-01 The pocket between crimp and palm wall closes to zero on whatever is in it

**Severity**: critical. This is a hand-safety rating, not a print or assembly failure.

**Where**: both ends. Grip terminal face against the palm inner wall. `v18/cad/build.py` line 76 (`win_travel`), line 562 (`palm_clearance=0.0`), line 553 ("a 5 mm height difference is not a pinch guard"), line 591 ("Hand and skin clearance throughout asymmetric travel" is in the unverified list).

**Evidence** (`measure_geometry.py`, sections `closing_gap` and `side_slot`; `hand_pose_v18.py`, `riding`):

| Reach setting | 90 | 85 | 80 | 75 |
|---|---|---|---|---|
| Gap at the centred start, mm | 54.787 | 49.787 | 44.787 | 39.787 |
| Gap at the win stop, mm | 0.0002 | 0.0002 | 0.0002 | 0.0002 |
| Travel spent with the gap between 25 and 0 mm | 25.0 | 25.0 | 25.0 | 25.0 |
| Sled end to backup stop at the win, under the grip, mm | 0.5 | 5.5 | 10.5 | 15.5 |

- The pocket is 82.545 mm wide between the guide lips (92.738 below them), 23.8 mm deep from the crimp top (Z 28.8) to the channel floor (Z 5), and open at the top.
- The faces that meet are flat on flat: 879.52 mm2 (the bar's 78 x 7.8 mm strip at Z 19.0 to 26.8 plus 271.1 mm2 of grip base below it).
- The crimp top stops 3.0 mm below the top of the wall's flat and 5.0 mm below the palm crest. v18 itself says this is not a guard.
- Reference: ISO 13854 (EN 349) gives 25 mm as the smallest gap that does not crush a finger, and ISO 13857 treats an opening of 4 mm or less as too narrow for a fingertip. This gap passes through the whole band between them on every win.
- What it can hold: finger breadth at the last joint 16.5 / 18.4 / 20.4 mm, pad thickness 14 / 16 / 18, thumb joint breadth 22 / 24 / 26 (5th / 50th / 95th male, `v04/research/DESIGN_BRIEF.md` lines 71 to 82).
- Force behind it: the winner's own finger pull, 351 to 576 N per hand at the limit (brief line 55). Estimated energy at the stop 0.75 to 11 J for 50 to 200 N over 15 to 54.8 mm (`use_loads.py`, assumed forces).
- A hand that stays hooked is clear: 0.0 mm3 of proxy between the closing faces at gaps of 25, 10, 5 and 1 mm in all 48 solved postures, and the lowest skin over the gap is never less than 4.2 mm above the crimp top (4.2 to 16.4 mm across the postures). This confirms v16's result for the two new settings.
- What is not kept out: the bar is 78 mm wide and the proxy's four-finger span is 66.6 / 75.0 / 81.4 / 88.8 mm (5th female, 5th, 50th, 95th male), so a large hand has a finger with no place on the bar (E-08); the thumb has no usable rest (E-02); nothing but the player's own palm covers the pocket.

**Effect on a PETG prototype**: in normal play nothing is in the pocket. A tucked little finger, a thumb parked under the palm, or a second hand steadying the frame is pressed flat between two rigid faces by the full pull at the end of a win. Hooked fingers are not at risk.

**Fix**: the owner asked for the broad face stop (v12) and the terminal grip (v10), so this is his decision. Two routes:

1. *Stop nose on the grip (removes the crush above deck level)*. Extend the cartridge base 25 mm toward the palm at deck height: base from local Y -45 to +32 instead of -45 to +7 (`build.py` line 190, length 77, centre -6.5; `hold_terminal_face_local_y_mm` 7 to 32, line 21). The stop stays a broad face (the 80 x 7.6 mm end of the base, about 580 mm2 flat, on the lower band of the wall). Above the deck the bar never comes closer than 25 mm to the wall. Costs, all hand calculations from the measured positions:
   - Win travel drops 25 mm at every setting, to 29.8 / 24.8 / 19.8 / 14.8 mm.
   - `stop_inner_y_mm` (line 83) must then be defined from the sled length, not from `travel_each_mm`, or the channel becomes too short for the sled to park in one half.
   - A nose grip goes on and comes off only with the sled pushed 20.2 mm toward the other side (today's grip clears the wall by 4.8 mm with the sled centred). The other nose grip allows that only at its 90 or 85 setting, because its own travel is 19.8 and 14.8 mm at 80 and 75.
   - One grip has to come off before the sled can park in a half, so opening the frame gains a step. The build's path checks must be rerun.
   - About 19 g more PETG per grip (solid).

   Bonus: it leaves 25.2 to 40.2 mm of sled in the loser's half at a win, which fixes E-04. Residual: the nose still closes on the wall below deck level, reachable only by pushing a fingertip more than 10 mm down behind the bar. A 20 mm nose (travel 34.8 / 29.8 / 24.8 / 19.8; goes on with the sled pushed 15.2 mm, which every setting allows) clears a 95th percentile pad thickness (18 mm) by 2 mm but not the 25 mm of the standard.
2. *Keep the full travel and accept it*. Then say so on the part: a rule ("four fingers on the bar, thumb on its rest, nothing behind the bar") embossed on the palm wall, and fix E-02 and E-08 so the thumb and little finger have somewhere to be. This lowers the chance, not the consequence.

Grips are small separate parts, so the cheap answer for a prototype is to print both versions (about 19 g more PETG per nose grip) and choose after the first session.

---

## E-02 The thumb rest is behind the thumb, too low, and its front face is a catch

**Severity**: major.

**Where**: all four thumb rests. Wall, brace and root, `build.py` lines 124 to 133; parameters lines 29 to 37; checks lines 286 to 321.

**Evidence** (`hand_pose_v18.py`):

- As built: contact face plane Y = 133, X 58 to 115.5, flat from Z 1.5 to 12.5 (57.5 x 11.0 mm). Wall Y 123 to 133, top Z 14.0, edge radius 1.5. In front of it an open window of 755.9 mm2 (X 57 to 95.93, Y 86 to 123) with the table as its floor.
- Flat posture, the 22 solved postures whose palm touches the block (5th female at all four settings, 5th male at 90 / 85 / 80, 50th male at 90):

| Hand | Natural pad centre X | Natural pad centre Y | Pad skin in front of the face | Abduction to touch the face | Still short at 60 degrees |
|---|---|---|---|---|---|
| 5th female | 81.5 | 99.7 to 126.2 | 15.4 to 41.9 mm | 63.5 to 86 | 4.2 to 32.8 mm |
| 5th male | 88.7 | 103.5 to 126.2 | 16.4 to 39.1 mm | 63.5 to 81.5 | 4.1 to 29.5 mm |
| 50th male | 96.6 | 109.0 to 128.3 | 15.2 to 34.5 mm | 61, 68, not reachable | 1.5 to 23.4 mm |

  "Natural" is the proxy default, 48 degrees of abduction. The brief's band is 30 to 60 (line 122). The pad centre sits 4 to 16 mm above the wall top (Z 18.9 to 30.4 against 14.0).
- 95th male (palm 5.1 to 5.9 mm off the block at reach 90): 56 degrees at the flattest fold; at the other two folds the pad passes the outer end of the face (X 115.5) before it gets behind it.
- Heel on the slope posture: natural pad at Y 80.6 to 95.0, Z 41.4 to 53.4. That is 46.6 to 63.9 mm in front of the face and 27 to 39 mm above the wall. Touching it needs 92 to 119 degrees.
- If a thumb did get there: the flat is 11.0 mm high, so the patch is 2.42 / 2.64 / 2.86 cm2 (flat height times thumb joint breadth) against the brief's 5 cm2 minimum (line 126). 110 N on it is 455 / 417 / 385 kPa against 100 kPa discomfort and 505 kPa pain for the thenar (`v04/research/digest/anthropometrics.md` line 46). Top edge radius 1.5 against 8 to 10 (brief line 127). A thumb lying on the table has its centre at 8.6 to 11.5 mm and its top at 17 to 23 mm, so the top 5 to 10 mm of the pad is above the flat.
- The catch: the wall's front face (Y = 123, 14 mm high) looks away from the player. The natural thumb lies on top of the wall and brace: in 19 of the 22 touching postures the proxy thumb overlaps them (up to 1142 mm3; for the 50th at reach 90 the pad centre is 1.9 mm from the brace centreline). With the tip joint bent 10 to 60 degrees the thumb tip reaches the front face 3 to 4 mm below its top edge in 21 of the 22 touching postures (abduction 30 to 60, thumb MCP 0 to 50). The brief forbids "any face whose normal points away from the player (a catch the thumb can pull on)" (line 129, gate G6 at line 393).
- Cost of the feature: the wings make each half 234 mm wide, 11 mm from each bed edge on a 256 mm bed.

**Effect on a PETG prototype**: the thumb has nothing to push on. It will rest on top of the wall and brace or hook the front face, which turns the grip toward a pinch. With no home for the thumb, E-01 gets more likely.

**Fix**: do not treat the wings as a working thumb brace.

1. Before redesigning: on the first print or a 20 minute mock-up, mark where thumbs land in each posture (the brief's test M2, line 421). The two postures put the pad 20 to 45 mm apart in Y and 20 mm apart in height, so one wall cannot serve both.
2. If the flat posture is confirmed: move the wrist-facing face forward 28 mm to Y = 105 (the natural pad skin of the three hands that fit then lies from 14 mm in front of it to 13 mm behind it, and 10 degrees of abduction moves the pad 10 to 13 mm), raise it to 32 mm, give it a flat of at least 20 x 25 mm and a top radius of 8, and make its far side a 45 degree slope to the floor, which a thumb slides off and cannot hook. Cost: rewrite of lines 127 to 131 and the thumb checks; each rest grows to about 50 cm3 (63 g solid, roughly 15 to 20 g at 15 percent infill); print bounds unchanged.
3. If the heel posture is confirmed: a low end wall cannot serve. Either use the brief's fence parallel to the pull at 100 mm lateral (cover 88 to 125, lines 123 to 127), which here has to reach about Z 55 to meet a pad at Z 41 to 53 (21 mm taller than anything on the part now), or drop the wings. Dropping them takes each half from 234 to 140 mm wide and removes the catch.

---

## E-03 The grip lock has little margin against a pull that points upward

**Severity**: major. A calculation, so it needs a pull test. The force direction itself is a question: it was not measured.

**Where**: both grips. Tail hook and index teeth, `build.py` lines 41 to 51, 148 to 153, 189 to 201; release geometry lines 397 to 407; "Whether an unloaded grip can be knocked out of its notch" is the only related entry in the unverified list (line 588).

**Evidence** (`use_loads.py`, section `grip_release_under_upward_pull`; geometry from `v18/model.json` parameters):

- The grip pivots on its tail hook at local Y -40. The finger face is at local Y -7, so any upward part of the finger force has a 33.0 mm lever. What holds the front down is the pull couple (finger force at Z 22.9 to 28.8, tooth reaction at Z 14.17) plus tooth friction (16.67 mm lever).
- The front lifts when up / pull exceeds:

| Finger force acts at | No tooth friction | Tooth friction 0.25 |
|---|---|---|
| Middle of the flat face, Z 22.9 | 0.265 (14.8 degrees above level) | 0.391 (21.4) |
| Lowest solved pad centre, Z 24.8 | 0.322 (17.8) | 0.448 (24.1) |
| Top of the flat face, Z 26.8 | 0.383 (20.9) | 0.509 (27.0) |
| Crimp top, Z 28.8 | 0.443 (23.9) | 0.570 (29.7) |

- Clearing both teeth takes 6.711 degrees: 3.88 mm of lift at the bar, 5.53 mm at the front edge. The hook lips allow it (1.2 mm of lift available, 0.71 used, `v18/DESIGN_DECISIONS.md`).
- Once the teeth are out nothing stops the grip. With the sled centred it slides 54.8 / 49.8 / 44.8 / 39.8 mm to the palm wall, and the tail hook is completely off the rail ends after 50 / 45 / 40 / 35 mm, that is 4.8 mm before the wall.
- Directions a real pull may take (not measured): a hand squeezing with no help from the arm pulls along the line from pad to palm contact, 7.3 to 9.2 degrees above level at the start and 29.4 at the stop (flat posture). A hand arched above the bar with the wrist 30 to 60 mm above the crest, which is how commercial boards are held (`v04/research/digest/crimp-geometry.md` line 52), pulls 18.0 to 29.9 degrees above level.
- The far face is vertical with no undercut, so the upward part can only come from skin friction on that face and is capped at the friction coefficient there: 0.14 for a wet smooth surface and about 1.4 for a rough resilient one (brief line 330); skin on a layered PETG face is somewhere between (not measured). The thresholds, 0.27 to 0.57, lie in that range, so either the fingers slip off the bar first or the grip lifts first.
- `DESIGN_DECISIONS.md` reasons from a level pull ("the couple lifts the tail and presses the front down").

**Effect on a PETG prototype**: fine for a level pull. A pull angled up by roughly 15 to 30 degrees lifts the front of the grip out of its notches. The grip then shoots to the palm wall and comes off its rails, and the freed sled snaps to the other player's stop.

**Fix**:

1. Test first, alone: one grip on the sled, pull the bar with a luggage scale at 0, 15 and 30 degrees above level, up to 300 N.
2. If it lifts: rake the loaded faces of the teeth and notches 20 degrees so the pull drives the teeth down. Hand calculation: the threshold at the lowest pad height rises from 17.8 to 24.1 degrees to about 27 to 34. Widen the notches from 2.5 to 3.3 mm on the unloaded side so the grip can be backed off 0.7 mm to release. Cost: 0.8 mm of play when unloaded; the walls between notches thin from 2.5 to 1.7 mm (for the strength review); a 20 degree lean on each loaded notch wall and tooth face, which prints without support.
3. If that is still short: a positive index for the front of the grip (the drop-in pin of v17), at the cost of one small part per grip.
4. Either way, a rule: forearm on the table.

---

## E-04 At a reach 90 win only 0.21 mm of sled is left in the loser's half

**Severity**: major.

**Where**: seam lock. `build.py` lines 477 to 478 check the vertical lock with the sled centred only; line 83 sets the channel 0.5 mm longer than the longest win travel.

**Evidence** (`measure_geometry.py`, `seam_lock`; `use_loads.py`, `seam_when_the_sled_has_left` and `lifting_an_end`):

| Sled position | Sled left in the loser's half, mm | Blocking volume if that half is lifted 2 mm, mm3 | Free hinge angle with the sled's 0.9 mm play |
|---|---|---|---|
| Centred start | 55.0 | 8066.73 | 0.9 degrees |
| Win at reach 90 | 0.213 | 29.75 | 76.7 |
| Win at reach 85 | 5.213 | 758.98 | 9.8 |
| Win at reach 80 | 10.213 | 1492.88 | 5.0 |
| Win at reach 75 | 15.213 | 2226.79 | 3.4 |
| Backup stop (the designed open position) | 0.0 | 0.0 | free |

- The seam teeth have vertical walls 19 mm tall, so only the sled stops one half rising off the other. The reach 90 win position is 0.5 mm short of the position designed for opening the frame.
- What then holds the winner's half down is its own weight: 4.17 N solid with the sled and both grips in it, less once sliced with infill. With the palm off the block, an upward pull of 3.1 N on the hooked bar raises its wrist end and 4.2 N carries it off the table. With the palm still pressing 50 N down, 34 N raises its seam end (vertical forces only).

**Effect on a PETG prototype**: at the 90 setting the halves stop being held level with each other at the moment the sled hits the stop. A winner who lifts the hand with fingers still hooked takes half the frame, the sled and both grips with it; a step at the seam then blocks the sled's return until both halves are pressed flat. Reach 85 keeps 5.2 mm.

**Fix**: keep at least 10 mm of sled across the seam at the longest win. The 25 mm stop nose of E-01 does it for free (25.2 to 40.2 mm left). If the full travel stays, the sled and the channel under each palm block both have to grow, or the seam needs its own vertical catch; neither is worked out here and both belong to the mechanics review. As a minimum, extend the check at lines 477 to 478 to every win position so the number is visible.

---

## E-05 The palm either rides a 2 mm ridge or the wrist is bent back 45 degrees

**Severity**: major. Needs a test print or a mock-up; the slope, its length and the radii were approved by the owner (v12, v13).

**Where**: palm block. `build.py` lines 26 to 28 and 117 to 123.

**Evidence** (`measure_geometry.py`, `palm_section_x0`; `hand_pose_v18.py`; `use_loads.py`, `palm_brace` and `contact_pressure_estimates`):

- Profile at X = 0: inner wall Y 111.787 flat to Z 31.8; crest arc of radius 2.0 turning 135 degrees, top at Z 33.8; planar 45 degree slope 24.343 mm long down to (132.414, 16.001); wrist edge radius 2.0; rear face at Y 133. The crest is a 45 degree wedge with a 2 mm tip.
- Flat posture: in all 22 postures where the palm touches, it touches the crest arc only, 0 to 28 mm behind the knuckle line. The palm line clears the wrist edge by 7.8 to 11.6 mm, so the slope is never touched. Wrist crease 32.7 to 72.5 mm behind the frame end, 0.0 to 14.0 mm above the table.
- Bracing on that crest needs friction the palm does not have: coefficient 1.17 to 1.66 for a 400 N push with 100 N of down-force, 0.78 to 1.09 with 190 N (the brief's down-force range, line 116). For 400 N the palm must press down 426 / 301 / 185 N at friction 0.3 / 0.5 / 0.8.
- Pressure estimate on the crest, 50th percentile hand, contact band 4 to 8 mm wide: 284 to 568 kPa at 200 N, 568 to 1136 kPa at 400 N, against 200 kPa discomfort and 576 kPa pain for the palm (anthropometrics digest line 46). The band width is an assumption.
- Heel on the slope posture: reachable by all four hands at all four settings. Palm on the slope from 22.6 to 47.0 mm from the wrist crease; knuckle skin 29.8 / 34.1 / 39.8 / 45.8 mm above the crimp top, inside the brief's +25 to +41 band (line 96) except for the 95th; MCP flexed 54.5 to 66.5 degrees. The palm plane is at 45 degrees, so with the forearm on the table the wrist is extended 45 degrees (brief line 115: target 14 to 17, never sustained over 30). The 2.0 mm wrist edge sits under the heel 22.6 mm from the wrist crease (brief line 106: no ridge or hard edge under the wrist crease). Friction needed 0.60 (100 N down) or 0.36 (190 N down); pressure about 214 to 254 kPa at 400 N.

**Effect on a PETG prototype**: a flat hand carries the brace load on a narrow ridge and will slide over it unless pressed down hard, which turns the game toward an arm pull. An arched hand gets a real brace at the price of a cocked wrist and a 2 mm edge under the heel.

**Fix**: test before changing. Print two 60 mm wide coupons of the palm block (about 25 g each) and squeeze them against a crimp at the right distance.

- If the ridge hurts: crest radius 2 to 4 with the slope raised 2.83 mm so the top stays at Z 33.8 (the planar slope shortens from 24.3 to 19.5 mm, the rear face top rises from 14.6 to 17.4, and the flat of the inner wall ends at Z 29.8, not 31.8, still 3.0 mm above the stop contact).
- If the heel posture is the one people use: wrist edge radius 2 to 6, or a 3 mm soft pad over the lower 15 mm of the slope in a 1.5 mm recess.
- Layer steps on the slope are covered in E-09.

---

## E-06 In the flat posture reach 90 is the limit for an average hand and too short for a large one

**Severity**: major. Needs a hands-on test: the answer depends on which posture players use.

**Where**: reach settings. `build.py` lines 23 to 24 and 385 to 386; `requested_max_hand_reach_mm=90` at line 38.

**Evidence** (`hand_pose_v18.py`, `summary.palm` and `heel_on_slope`). Flat posture, gap between palm and block in mm at finger folds PIP 45 / 60 / 75, wrist as low as the table allows. Within 1 mm counts as touching (soft tissue is not modelled):

| Hand | Reach 90 | Reach 85 | Reach 80 | Reach 75 |
|---|---|---|---|---|
| 5th female | 0.1 / -0.1 / 0.0 | 0.0 / -0.1 / -0.1 | -0.1 / 0.1 / 0.0 | 2.1 / 0.3 / 0.0 |
| 5th male | 0.0 / 0.1 / 0.1 | 0.0 / 0.0 / 0.1 | 2.3 / 0.9 / 0.1 | 5.8 / 2.9 / 2.3 |
| 50th male | 0.4 / 0.9 / 0.3 | 3.8 / 2.9 / 2.5 | 7.3 / 4.8 / 4.7 | 10.8 / 7.8 / 6.8 |
| 95th male | 5.9 / 5.2 / 5.1 | 9.4 / 7.2 / 7.2 | 13.0 / 9.8 / 9.4 | 16.5 / 13.3 / 11.5 |

- The 50th percentile touches at 90 only, with the wrist already on the table (0.1 to 0.4 mm). The 95th never touches. Straight-line extrapolation of the table: the 50th wants about 91 to 92 mm, the 95th about 98 to 104 (v18's own note says 97).
- Reach 85 and 80 work only for a 5th percentile male hand and smaller, and 75 only for a 5th percentile female hand. They also shorten that player's win travel by 5, 10 and 15 mm.
- There is no room for a longer notch: the grip tail is 1.0 mm from the sled's centre bridge at reach 90 (6.0 / 11.0 / 16.0 at the others).
- Heel on the slope posture: every hand reaches every setting, and the setting then tunes the finger fold. PIP angle at 90 / 85 / 80 / 75: 5th female 40.5 / 53 / 62.5 / 71; 5th male 52.5 / 62 / 69 / 76; 50th 64 / 71 / 76 / 81; 95th 72 / 77 / 81.5 / 85.5. A half crimp is 66 to 75 (brief line 89); more fold than that moves toward a full crimp.

**Effect on a PETG prototype**: if people play flat, anyone with a larger than average hand has no palm contact and pulls with the arm. If people play arched, the four settings map sensibly onto small to large hands.

**Fix**: decide by test (same coupon and mock-up as E-05). If flat wins: a longer reach means moving each palm block out, not adding a notch. `palm_rear_y_mm` 133 to 143 gives 100 / 95 / 90 / 85; each half grows to 234 x 149 mm, still inside the bed. It contradicts the 90 mm maximum the owner set, so it is his call.

---

## E-07 Only the players' palms hold the device down and stop it skating

**Severity**: major.

**Where**: underside of both halves. `build.py` line 106 (flat floor); parts list lines 378 to 383 has no feet.

**Evidence** (`measure_geometry.py`, `underside` and `mass`; `use_loads.py`, `sliding_on_the_table` and `lifting_an_end`):

- Flat contact at Z = 0: 17,483.9 mm2 (half A) and 17,162.0 mm2 (half B). No downward face between Z 0.05 and 4.9, so there is no recess for a foot or a pad.
- Solid PETG mass: halves 264.6 g and 256.8 g, sled 100.5 g, grips 34.0 g each; whole device 689.9 g (6.77 N) as an upper bound.
- With no palm pressing down it slides at 1.4 to 2.7 N (friction 0.2 to 0.4, assumed). With both palms pressing 100 N each: 41 to 83 N. The brief measured rubber feet alone slipping at about 72 N and asks for the frame to be clamped (lines 266 and 297).
- The fingers follow only 6 to 14 mm by curling (brief line 57) and the win travel is 39.8 to 54.8 mm, so a winning hand has to move back with the sled. When the loser lets go, only the winner's palm load is left on the table.
- It is light enough for a finger pull to lift (sled centred, vertical forces only). With no palm on it, an upward pull of 4.7 to 5.1 N at one crimp raises that player's end and 6.8 N carries the whole device off the table. With only the puller's palm pressing 100 N down, 31 to 38 N upward at the crimp rocks it on that player's end and the opponent's end rises: a 400 N pull pointing 4.5 to 5.4 degrees above level. With both palms pressing 100 N each it takes 144 to 156 N (20 to 21 degrees above level at 400 N); with 190 N each, 269 to 292 N.

**Effect on a PETG prototype**: it holds still only while both palms press down. Any arm pull, and every win, drags it across the table toward the winner, and a pull that points a few degrees upward rocks it as soon as one palm comes off.

**Fix**: pockets for non-slip pads in the first layers of each half: 1.0 mm deep for 1.5 mm self-adhesive silicone or EPDM sheet (0.5 mm proud). Per half: one 100 x 12 mm strip under the palm block (X -50 to 50, Y 116 to 128), two 30 x 12 mm pads near the seam (X 16 to 46 on each side, Y 6 to 18, 4 mm clear of the seam tooth sockets at X 50 to 66), one 50 x 6 mm strip under each thumb wall (X 61 to 111, Y 125 to 131, a 2 mm rim each side). Keep 3 mm or more from every other edge; the pockets bridge 12 mm at most. Cost: five shallow pockets on the bed face of each half. Hemispherical bumper feet work too but lift the frame about 3 mm, which changes the wrist height in E-06.

Pads stop sliding, not lifting: only the palms or a clamp do that. There is no ledge for a table clamp. If the first session shows lifting matters, a 30 x 15 x 5 mm tab on the outside of each seam boss (X 70 to 100, Y 3 to 18 on each half) would take one clamp per side across the seam and stays inside the 234 mm width; it is not checked for strength. A non-slip mat is the fallback.

---

## E-08 The crimp bar is 78 mm wide with square ends

**Severity**: major.

**Where**: both grips. `build.py` line 200 (`prism_x(profile,-39,39)`), line 22.

**Evidence** (`measure_geometry.py`, `crimp_section_x0` and `sharp_convex_edges_over_30deg`; `hand_pose_v18.py`, `fingers`):

- Bar from X -39 to +39. Its two end faces are flat cuts: 64.02 mm of unrounded 90 degree edge per grip.
- Proxy four-finger span 66.6 / 75.0 / 81.4 / 88.8 mm (5th female, 5th, 50th, 95th male): 5.7 and 1.5 mm to spare per side, then 1.7 and 5.4 mm over. From the brief: four pads of 16.5 / 18.4 / 20.4 mm pressed together are 66.0 / 73.6 / 81.6 mm, four PIP breadths 77 / 86 / 96, and it asks for an active edge of at least 100 (line 332).
- Beside each bar end: 1.0 mm of deck, a 1.27 mm running slot, then the fixed guide wall top 2.8 mm lower.

**Effect on a PETG prototype**: an average hand just fits; a large one has its index or little finger on a square corner, off the end rubbing on the fixed guide wall while the bar moves, or tucked into the pocket of E-01.

**Fix**: round the ends: 3 mm radius on the four vertical end edges and carry the 2 mm crest radius around them. To gain width, take the bar to 88 mm (X +/-44): it then overhangs the guide lips by 2.7 mm per side with 2.8 mm of vertical clearance (under the 4 mm a fingertip needs to enter) and clears the seam bosses (X 46) by 2 mm. Cost: about 4 g per grip and a new running gap to check; the pointer wedges of E-11 must then stay 0.5 mm lower.

---

## E-09 The 2 mm crests print as stair steps where fingers and palm press hardest

**Severity**: major. Needs a test print.

**Where**: crimp crest (`build.py` line 199, radii `[.5,.5,2,2]`) and palm crest (line 119), in the planned orientation: every part prints flat with assembled Z up (`print_copy`, lines 234 to 238; print meshes are 33.8 and 17.6 mm tall).

**Evidence** (`measure_geometry.py`, `layer_steps`, `crimp_section_x0`, `palm_section_x0`):

- Fitted radii on the meshes: crimp crest 2.0 mm on both top edges, 0.5 at the bar root; palm crest 2.0; wrist edge 2.0. The brief recommends 3 to 4.5 for a contest crimp crest (line 162).
- A 2 mm radius built from horizontal layers has these tread widths, counted down from the top:

| Layer height | 1st | 2nd | 3rd | 4th | 5th |
|---|---|---|---|---|---|
| 0.20 mm | 0.872 | 0.328 | 0.228 | 0.172 | 0.132 |
| 0.12 mm | 0.682 | 0.268 | 0.195 | 0.155 | 0.128 |
| 0.08 mm | 0.560 | 0.224 | 0.166 | 0.135 | 0.115 |

- The 45 degree palm slope becomes 86 steps of 0.2 x 0.2 mm, pitch 0.283 mm, ridges running across the pull. That is useful texture (the brief wants ridges at 90 degrees to the pull, line 364), though finer than its 1.0 to 2.5 mm pitch.
- The finger face and the thumb face are vertical: no steps, layer lines run along the bar.

**Effect on a PETG prototype**: at 0.2 mm layers the crest the finger pads wrap over is a 0.87 mm ledge followed by sharp little risers. Same on the palm crest, which carries the whole brace load in the flat posture (E-05).

**Fix**: no geometry change needed for a first print.

- Slice the top 2.4 mm of each grip (Z 15.2 to 17.6 in the print file) and of each palm crest (Z 31.4 to 33.8) at 0.08 mm with variable layer height. Cost: about 20 more layers per part.
- Sand the two crests with 220 grit (brief line 299).
- Paint the slicer seam onto the bar ends and the frame's outer sides, away from the finger face and the palm wall (a seam ridge on the palm wall also holds the stop off).
- If the test still feels sharp: crimp crest radius 2 to 3 on the finger side (changes the effective depth by 0.29 mm, brief line 159).

---

## E-10 No setting marks, and a grip left past the last notch is not latched

**Severity**: major.

**Where**: grip adjustment. `build.py` line 40 (`index_positions_mm`), line 49 (teeth), lines 175 to 176 (rails and rib end at Y 54), lines 545 to 549 (instructions); stale header lines 1 to 6 and line 38.

**Evidence** (code and `measure_geometry.py`, `tail_to_bridge_gap_mm`; `use_loads.py`):

- Teeth at local Y -20 and -30 with notches at Y 20 to 45 in 5 mm steps give exactly four latched positions (hold centres 50 / 55 / 60 / 65, reach 90 / 85 / 80 / 75).
- Outboard of 65 the rib and rails carry on to Y 54 with no notch and no stop (it is the removal path, line 549). A grip can sit anywhere from hold centre 65 to 88 with its tail still fully hooked and nothing latched. Up to 84 a tooth rides on the rib top, so it sits tilted 5.7 degrees with its front edge 4.7 mm high.
- The file header still names 90 / 80 / 70 / 60 mm as the reaches (line 2) and "10 mm fit settings" (line 38). Hold centres 70 and 80 are exactly such unlatched positions.
- Nothing on the parts says which notch is which. The only cue is the gap between grip tail and centre bridge: 1.0 / 6.0 / 11.0 / 16.0 mm.
- Adjusting is tool free as described, but takes two hands: the sled runs free, and the front has to lift 5.5 mm (3.9 mm at the bar) while the grip slides.
- A grip left between two notches seats itself at the next shorter reach under the first pull (a jolt of up to 5 mm). One left past 65 never seats: under the first pull it slides the remaining 17 to 40 mm to the palm wall and comes off the rails on the way.

**Effect on a PETG prototype**: two players can easily end up on different or unlatched settings without knowing, and the 70 mm "setting" in the header is a loose grip.

**Fix**:

- Recessed ticks and numerals on both guide wall tops (Z 16): lines 0.8 wide and 0.4 deep at Y = +/-43, 48, 53, 58 with 4 mm numerals 90, 85, 80, 75. With the sled centred the bar's far face lines up with its tick, so they also show a mis-centred sled.
- Correct lines 1 to 6 and 38.
- Mark the unlatched zone: hatch both guide wall tops from Y = +/-59 to 77, where the bar's far face sits when a grip is past the last notch. A stop there is not practical: it would have to fit under the grip's channel roof, 1.0 mm above the rib top (Z 16 against 15, lines 51 and 197), while a grip lifted until its hook stops raises its 2 mm tooth about 4 mm (hand calculation from the 1.2 mm of hook lift in `DESIGN_DECISIONS.md`), and removal needs that path open (line 549).
- Add one line to the instructions: after adjusting, press the front of the grip down; if its front edge stands proud of the sled, it is not latched.

---

## E-11 The start line is hard to line up

**Severity**: minor.

**Where**: sled centre mark, `build.py` line 180; instruction at lines 545 and 552.

**Evidence** (`measure_geometry.py`, `start_mark`):

- The mark is 0.7 mm wide, 36 mm long (X -18 to +18) and 0.3 mm high on a bridge that is 81.5 mm wide.
- The nearest straight piece of seam is on the guide lip top: 23.27 mm to the side of the mark's end and 3.1 mm lower. Seen along the pull at 20 / 30 / 45 / 60 degrees above the table that height difference shifts the apparent position by 8.5 / 5.4 / 3.1 / 1.8 mm, in opposite directions for the two players.
- On the boss tops, the surface nearest the mark's height, the seam is not a straight line: the tooth carries it out to Y = 6 between X 50 and 66.
- Nothing holds the sled at the centre while players take hold.

**Effect on a PETG prototype**: a 3 to 5 mm start error is 6 to 13 percent of a 39.8 to 54.8 mm win travel, and the players will not agree on it.

**Fix**: run the mark the full width of the bridge (line 180: X +/-18 to +/-40.77). Add a pointer wedge on each guide wall top at the seam on both halves: X 41.8 to 46.0, rising to Z 18.8, 5 mm long, tip on the seam plane, 45 degree chamfer toward the lane. Mark and pointer then sit 1 mm apart at the same height. It clears the grip base (X 40) and the bar (X 39). Cost: negligible.

---

## E-12 Unrounded edges in the hand zones

**Severity**: minor.

**Where and evidence** (`measure_geometry.py`, `sharp_convex_edges_over_30deg`: convex edges with a dihedral over 30 degrees, per half or per grip). The brief asks for at least 3 mm on exposed edges (line 267).

| Edge | Length of unrounded edge | Cause |
|---|---|---|
| Palm block sides, crest to wrist, at X = +/-57 | 61.1 mm, with a 16.69 mm straight 90 degree run on each side | `prism_x(palm_profile,-57,57)`, line 123 |
| Palm inner wall vertical corners | 2 x 15.8 mm | line 123 |
| Thumb wall outer rear corner | 14.0 mm vertical at X 117, Y 133, plus 8.24 mm along the top | the brace clip `box(46,117,60,133,...)` at line 130 fills in the wall's own 1.5 mm round |
| Guide wall top edges, Z 16 | 411.15 mm | lines 110 to 111 |
| Seam boss top perimeter, Z 19 | 204.25 mm | line 138 |
| Grip deck perimeter, Z 18.8 | 259.3 mm | line 190 |
| Crimp bar ends | 64.02 mm | see E-08 |

**Effect on a PETG prototype**: none of these cuts, but the thenar, the thumb and an overhanging little finger meet square corners under load.

**Fix**: clip the brace 1.5 mm inside the wall (`box(46,115.5,60,131.5,-1,20)`, line 130) so the wall's rounds survive. 2 mm chamfer on the palm block sides, 1 mm on the guide wall tops, 1.5 mm on the boss tops, 0.8 mm on the grip deck. Cost: none for printing; all are top-side chamfers.

---

## E-13 The sled hits a rigid stop with nothing to soften it

**Severity**: question. The geometry is measured; the load is not.

**Where**: win stop, both ends. `build.py` lines 53 and 562.

**Evidence**: flat PETG on flat PETG, 879.52 mm2, backup stop 0.5 mm behind, no compliant part in the model. Moving mass at most 168.5 g. Work done by an unopposed finger force before the stop: 0.75 to 3.0 J for 50 to 200 N over 15 mm, up to 11 J for 200 N over the full 54.8 mm (`use_loads.py`, assumed forces). The blow lands at Z 16 to 26.8 on the winner's half, which at reach 90 is no longer locked to the other half (E-04) and has no feet (E-07).

**Effect on a PETG prototype**: a loud, hard stop on every win; the winner's half jumps or slides. Whether the wall and the grip teeth take it is for the strength review.

**Fix, if the first test shows it is harsh**: a 2 mm EVA or silicone strip, 76 x 6 mm, in a 1.5 mm recess on the palm wall at Z 20 to 26 (where the bar's flat strip lands), standing 0.5 mm proud. Cost: the stop position is soft over the last 0.5 mm.

---

## E-14 The seam moves 0.3 mm and its edges are square

**Severity**: minor.

**Where**: seam at Y = 0 and the seam bosses, `build.py` lines 90 to 103 and 136 to 139.

**Evidence**: 0.3 mm of slack before the teeth bite (`v18/checks.json`, `taper_bite_mm`). Unrounded edges on the split faces and socket walls: 42.51 mm per half. The bosses stand 3.0 mm above the guide wall top (Z 19 against 16), 5 mm from the lane, with square ends at Y = +/-18.

**Effect on a PETG prototype**: the seam opens and closes 0.3 mm as the pull changes sides. A hand steadying the frame on the boss tops can get skin nipped; a little finger sliding along the guide wall meets the 3 mm step.

**Fix**: 0.8 mm chamfer on every seam edge that reaches an outside surface, and a 45 degree ramp on the boss ends. Cost: tooth height drops from 19 to 18.2 mm, about 4 percent of the interlock.

---

## E-15 Can the notch above the stop contact nip skin?

**Severity**: question. No evidence that it does.

**Where**: crimp rear top fillet against the palm wall, `build.py` line 199.

**Evidence** (`measure_geometry.py`, `closing_gap`): above the flat contact the 2 mm fillet leaves a V between bar and wall at the stop: 0 mm at Z 26.8, 0.064 at 27.3, 0.268 at 27.8, 0.677 at 28.3, 2.0 at the crimp top. The wall carries on 3.0 mm above it. The rigid proxy's finger skin is 4.2 mm or more above the crimp top there; soft tissue is not modelled.

**Fix, only if a tester feels it**: radius 2 to 5 on the bar's palm-side top edge (the V becomes 5 mm wide and is still 1.0 mm open 2 mm down). Cost: the bar's flat stop strip shrinks from 7.8 to 4.8 mm high, 608 to 374 mm2.

---

## E-16 User-facing text that no longer matches the model

**Severity**: minor.

**Where and evidence**:

- `build.py` lines 1 to 6: reaches given as 90 / 80 / 70 / 60 (now 90 / 85 / 80 / 75, line 24). Line 38: "Four independent 10 mm fit settings". Feeds E-10.
- `build.py` line 54 (`fastening`): "two reinforced frame keys retained by ... D-flat screws". v18 has neither.
- `build.py` lines 555 to 557 (`print_notes`): "broad keys"; seam teeth "at 14 mm pitch, 6 mm wide ... 10 mm ..., 0.25 mm clearance per face" (the model has one tooth per side, 8 and 16 mm, 0.2 mm, lines 62 to 63); grip teeth "2.5 and 1.25 mm proud ... print as the first layers" (2.0 and 1.0 mm, line 49, and they hang from the channel roof at Z 16).
- `v18/model.json` line 3 (`status`): "the frame halves are held by integral snap latches at the seam".
- `v18/checks.json` `clearances_mm`: `total_seam_opening_upper_bound` 0.42 and `cartridge_uplift_upper_bound` 0.61, against 0.3 and 1.2 in `DESIGN_DECISIONS.md`.

**Effect on a PETG prototype**: none on the print. The adjustment and assembly instructions are generated from the same file, so a builder reading them gets the wrong settings and a latch that does not exist.

**Fix**: correct the strings. Cost: none.

---

## Checked and fine

- A hand that stays hooked is never between the closing faces: 0.0 mm3 in all 48 postures at gaps of 25, 10, 5 and 1 mm, lowest skin 4.2 mm above the crimp top.
- Fingers do not touch the frame in any posture where the palm touches the block (0.0 mm3).
- The running slot between grip and guide lip is 1.27 mm wide and 4.8 mm deep, constant along the travel: too narrow for a fingertip (4 mm).
- The gap between grip tail and centre bridge (16 down to 1 mm) closes only while adjusting, by hand.
- Pressing down on a palm ramp or a thumb wall cannot tip the device: both are inside the footprint, which reaches Y +/-133 and X +/-117.
- With both palms pressing 100 N down, an end rises only when a player's fingers pull upward with more than 144 to 156 N (269 to 292 N at 190 N each). E-07 has the cases with a palm off.
- The far finger face is vertical and flat for 7.8 mm (Z 19.0 to 26.8) with a 0.5 mm root radius: no undercut, no secondary lip.
- The thumb faces are flat and planar as claimed (57.5 x 11.0 mm each); left and right are mirrored, so neither hand is favoured.
- The palm block is 114 mm wide against a 95th percentile hand breadth of 96.
- Palm and crimp radii on the meshes match the parameters (2.0, 2.0, 2.0, 0.5).

**Not checked**: no print, no real hands, no measured forces or friction, soft tissue, left hands (assumed mirror images), sweat, children's hands, or wear; no file under `v19/review/` other than this one and its folder was opened.
