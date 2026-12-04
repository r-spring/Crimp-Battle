# frame_seam, least change (`frame_seam_least_change`)

Area `frame_seam`, clusters K-01 to K-09. Angle: keep v18's concept and parts, and fix each finding with the
smallest change that fully resolves it.

Conventions in this file:

- Line numbers are those of v18's `build.py`.
- "Measured" numbers come from the build copy in `v19\review\panel\work\frame_seam_least_change\`, with the
  script named. "Calculated" numbers are by hand.
- "As printed" is the brief's allowance applied by hand: typical = +0.10 mm per face in XY and a further
  +0.2 mm on layer 1; worst = +0.15 mm per face and a further +0.3 mm on layers 1 and 2. Every as-printed
  number is calculated.
- Half A is `compact_frame_a` (-Y, teeth). Half B is `compact_frame_b` (+Y, sockets).

## 1. Concept

1. v18's frame stays: two halves split at Y = 0, one trapezoid tooth per side on half A (centre X +/-58, 10.0 mm wide at the seam plane, reach 6.0), sockets in half B, joined by lowering one half onto the other, printed underside down. Sled, grips, palm, thumb faces, reach settings and win travel are untouched.
2. Fit (K-01): the socket becomes a true offset of the tooth outline, 0.55 mm square to every face (v18: 0.09 to 0.18 mm). The butt faces stay in contact at Y = 0. Every bed-side seam edge gets a 45 degree relief, and tooth top and socket top get 1.0 mm lead-ins.
3. Boss (K-02, K-06): `seam_boss_x_mm` goes from [46, 70] to [47, 74]: out of the sled channel, and the wall outboard of the socket is 7.8 mm instead of 3.9 mm.
4. Park (K-04): the channel runs to the palm inner wall, so the parked sled clears the seam by 1.79 mm instead of 0.29 mm. The sled keeps its 110 mm.
5. Catch (K-03, K-08): the one new feature. Half A grows a sprung arm beside each seam boss; its barb clicks into a V groove in half B's outer boss face and holds the halves together when the sled is not across the seam. It is part of half A (five parts still) and one parameter switches it off.
6. Printing (K-05, K-09): square bottom edges on braces and root blocks; four one-layer ears per half in the print STLs only. The thumb walls keep their rounded bottom edge (approved feature).
7. Price: the seam can open 1.23 mm on a perfect print (0.58 mm typical, 0.26 mm worst, as printed) before the teeth bite, against 0.21 mm in v18. That is acceptable only while the seam is in compression in play (K-07).

## 2. Parameters

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| `seam_fit_mm` (build.py:63) | 0.2, applied at build.py:101 by moving corner points: 0.09 to 0.18 mm on the flanks | 0.55, applied as a true offset square to every face | drops together on the worst print with 0.116 mm to spare (formula below) | K-01, K-05 |
| `seam_boss_x_mm` (build.py:59) | [46.0, 70.0] | [47.0, 74.0] | inner face 0.631 mm outside the channel wall (X 46.369); outboard socket wall 7.82 mm; room for the arm | K-02, K-06, K-03 |
| `stop_inner_y_mm` (build.py:83) | `sled_length_mm/2 + travel_each_mm + backup_stop_clearance_mm` = 110.287 | `palm_front_y_mm` = 111.787 | the channel ends at the palm wall whatever the win travel is | K-04 |
| `backup_stop_clearance_mm` (build.py:17) | 0.5, typed | derived: `stop_inner_y_mm - sled_length_mm/2 - travel_each_mm` = 2.0 (the typed 0.5 is overwritten; delete it) | follows from the line above | K-04 |
| `sled_park_margin_mm` (new, derived) | none (0.287, unnamed) | `stop_inner_y_mm - sled_length_mm` = 1.787, asserted at least 1.0 | names and guards the park clearance | K-04 |
| `channel_length_mm` (build.py:84) | 220.574 | 223.574 (same formula) | follows | K-04 |
| `seam_tooth_tip_radius_mm` (new) | none (sharp 63.4 degree corners) | 0.6 | printable tip corners; gives the socket inside corners radius 1.15 | K-01, K-06 |
| `seam_bed_chamfer_mm` (new) | none | 0.6 | 45 degree relief at the bed on the tooth, the socket mouth, the outer boss face and the arm's inner edge | K-01 |
| `seam_face_bed_chamfer_mm` (new) | none | 0.8 | 45 degree relief on the bed edge of both butt faces; must differ from 0.6 (mesh note in section 9) | K-01 |
| `seam_lead_in_mm` (new) | none | 1.0 | 45 degree lead-in on the tooth top and the socket top | K-01 |
| `seam_floor_top_chamfer_mm` (new) | none | 0.4 | floor top edge at the seam, channel width only, so a sled end rides over a step | K-01, K-04 |
| `seam_boss_top_chamfer_mm` (new) | none | 1.0 | outer top edge of the boss; the barb rides over it | K-03 |
| `detent_enabled` (new) | none | True | switch for the whole catch | K-03, K-08 |
| `detent_slot_mm` (new) | none | 1.2 | gap between arm and boss face | K-03 |
| `detent_arm_thickness_mm` (new) | none | 2.4 | arm, in X | K-03 |
| `detent_arm_height_mm` (new) | none | 8.0 | arm, Z 0 to 8 | K-03 |
| `detent_arm_y_mm` (new) | none | [-18.0, 12.5] | arm from the back of half A's boss to 12.5 mm past the seam | K-03 |
| `detent_slot_end_y_mm` (new) | none | -14.0 | centre of the slot's round end: free length 23 mm to the barb centre | K-03 |
| `detent_barb_y_mm` (new) | none | [6.0, 12.0] | barb, on half B's side of the seam | K-03 |
| `detent_centre_z_mm` (new) | none | 4.0 | barb and groove centre height | K-03 |
| `detent_engagement_mm` (new) | none | 0.9 | barb tip inside half B's boss face | K-03, K-08 |
| `detent_barb_tip_flat_mm` (new) | none | 0.4 | flat on the barb tip, Z 3.8 to 4.2 | K-03 |
| `detent_groove_y_mm` (new) | none | [3.0, 15.0] | groove; 3 mm free each way in Y, more than the seam slack | K-03 |
| `detent_groove_tip_clearance_mm` (new) | none | 0.4 | the barb seats on its faces, never on its tip | K-03 |
| `detent_groove_z_clearance_mm` (new) | none | 0.3 | free lift and drop on a perfect print; about 0 as printed | K-03, K-08 |
| `ears_enabled`, `ear_thickness_mm` (new) | none | True, 0.2 | one-layer hold-down ears, print STL only | K-05 |
| build.py:129 brace `rounded_block` bottom Z | 0 | -2, and the clip box on build.py:130 starts at Z 0 (was -1) | square bottom edge | K-09 |
| build.py:131 root `rounded_block` bottom Z | 0 | -2, clipped by `box(40,70,60,90,0,20)` | square bottom edge | K-09 |

Unchanged on purpose, although reviews proposed changes: `seam_tooth_centres_x_mm` [58.0],
`seam_tooth_neck_half_mm` 4.0, `seam_tooth_head_half_mm` 8.0, `seam_tooth_reach_mm` 6.0, the tooth root at
Y -2.0 (build.py:101), `seam_boss_half_y_mm` 18.0, `seam_boss_top_z_mm` 19.0, `sled_length_mm` 110.0,
build.py:127 (thumb wall, radius 1.5 on every edge).

**How 0.55 was chosen** (calculated). The flank is at theta = 26.565 degrees to Y (tan = 4/8). As printed,
tooth and socket faces each grow d, and the two butt faces grow d each, which stands the halves 2d apart
and closes each flank by a further 2d sin(theta). Flank clearance with the halves butted:
`c' = seam_fit_mm - 2 d (1 + sin theta) = seam_fit_mm - 2.894 d`. Slack before the teeth bite: `c' / sin theta`.
Side play each way: `c' / cos theta`.

| `seam_fit_mm` | slack in CAD | flank clearance as printed, typical / worst | slack as printed, typical / worst |
|---|---|---|---|
| 0.45 (F-01's figure) | 1.01 | 0.161 / 0.016 | 0.36 / 0.04 |
| 0.50 | 1.12 | 0.211 / 0.066 | 0.47 / 0.15 |
| **0.55** | 1.23 (measured 1.2298) | 0.261 / 0.116 | 0.58 / 0.26 |

A 0.1 percent shrink difference between the halves (0.12 mm across the 116 mm tooth spacing, F-14) takes a
further 0.054 mm from one flank of each tooth: 0.062 mm is left at 0.55, 0.012 at 0.50, and 0.45 interferes
by 0.038. The judge can step down this table if K-07 is refuted or K-05's shrink worry is dropped.

**Why a new feature for K-03 and not a sled length.** With the channel ending at the palm wall
(Y 111.787), park clearance = 111.787 - L and the sled left in the losing half at the reach 90 win
= L/2 - 54.787, for a sled of length L. So 2 x (lock margin) + (park clearance) = 2.213 mm for every L
(calculated). Each mm of sled buys 0.5 mm of lock and costs 1 mm of park; no length gives both.

## 3. New and changed features

Coordinates are in the assembly frame. Features on the +X side are described; the -X side is the mirror image.

**F1. Seam tooth (`compact_frame_a`), at X = +58 and -58.** Plan outline (54, -2), (62, -2), (66, 6),
(50, 6): v18's trapezoid, with the two corners at Y 6 rounded to radius 0.6. The rounding makes the head
15.257 mm wide (X 50.371 to 65.629, measured) at Y 5.4, where v18 had 16.0 at Y 6.0. Z 0 to 19. Bottom: 45
degree chamfer, outline shrunk 0.6 mm at Z 0, full from Z 0.6. Top: 45 degree lead-in, full to Z 18.0, shrunk
1.0 mm at Z 19.0. Vertical walls between.

**F2. Socket (`compact_frame_b`).** The tooth outline moved out 0.55 mm square to every face, with round
joins (`CrossSection.offset(0.55, JoinType.Round)`), so its inside corners are radius 1.15. At Z 10 it is
11.23 mm wide at the mouth (X 52.385 to 63.615 at Y 0), 16.357 mm at its widest (X 49.821 to 66.179 at
Y 5.4) and ends at Y 6.55 (calculated from the outline; measured sections agree, section 9). Cut right
through, Z 0 to 19. Bottom flare: a further 0.6 mm out at Z 0, tapering at 45 degrees to the socket outline
at Z 0.6. Top flare: from Z 18.0, a further 1.0 mm out at Z 19.0.

**F3. Seam face reliefs (both halves).**

- Bed edge of the whole seam face, every X: 45 degree chamfer 0.8 mm, through (Y 0, Z 0.8) and
  (Y -0.8, Z 0) on half A, (Y +0.8, Z 0) on half B.
- Top edge of the floor at the seam, |X| <= 46.369 only: 45 degree chamfer 0.4 mm, through (Y 0, Z 4.6)
  and (Y -/+0.4, Z 5.0).
- The butt faces are not relieved above Z 0.8. They stay coincident at Y = 0 (1005.3 mm2 common, measured)
  and are the datum the halves close against. Relieving them would only move the same play to the closing
  side.

**F4. Seam boss (both halves).** |X| 47.0 to 74.0, |Y| <= 18, Z 0 to 19, plan corner radius 2
(construction unchanged, build.py:136 to 139). Outer face |X| = 74.0, for |Y| <= 18: 45 degree chamfer 0.6 mm
at the bed, through (X 73.4, Z 0) and (X 74.0, Z 0.6); 45 degree chamfer 1.0 mm at the top, through
(X 74.0, Z 18.0) and (X 73.0, Z 19.0).

**F5. Detent arm (`compact_frame_a`), one per side.**

- Arm: X 75.2 to 77.6, Y -18.0 to +12.5, Z 0 to 8.0. Section in (X, Z): (75.8, 0), (77.6, 0), (77.6, 7.6),
  (77.2, 8.0), (75.6, 8.0), (75.2, 7.6), (75.2, 0.6): a 0.6 mm chamfer on the inner bottom edge, 0.4 mm
  on both top edges.
- Slot between arm and boss: X 74.0 to 75.2, from a full round end (radius 0.6, centre X 74.6, Y -14.0) to
  the seam face, open above and at the seam end. With the two 0.6 mm bed chamfers it is 2.4 mm wide at Z 0.
- Root web: X 72.0 to 75.81, Y -18.0 to -13.4, Z 0 to 8, less the slot's round end. It joins the arm to
  the boss.
- Barb: on the arm's inner face, Y 6.0 to 12.0. Section in (X, Z): (75.2, 1.7), (73.1, 3.8), (73.1, 4.2),
  (75.2, 6.3). Tip flat 0.4 mm centred on Z 4.0, 0.9 mm inside half B's boss face, both faces at 45 degrees.
- Free length from the slot end to the barb centre: 23 mm. 12.5 mm of arm stands past half A's seam face.

**F6. Detent groove (`compact_frame_b`), one per side.** In the outer boss face |X| = 74.0, Y 3.0 to 15.0.
Section in (X, Z): (74.0, 2.6), (72.7, 3.9), (72.7, 4.1), (74.0, 5.4): 45 degree faces, 1.3 mm deep, 2.8 mm
wide at the face. Clearance to the seated barb in CAD: 0.3 mm in Z each way, 0.3 mm in X, 0.4 mm at the tip,
3.0 mm in Y each way.

**F7. Channel end (both halves).** `stop_inner_y_mm` = 111.787. v18's low stop ledge (|X| <= 46.369,
Y 110.287 to 111.787, Z 4.8 to 10; build.py:116) now lies wholly inside the palm block. The floor runs flat
at Z 5 to the palm inner wall, and that wall is the bare sled's stop. Line 116 may stay or be deleted.

**F8. Braces and root blocks (both halves).** Bottom edges square: each `rounded_block` is built from Z -2
and trimmed at Z 0 (build.py:129 to 131). Top and upright edges keep radius 2. Thumb walls are unchanged.

**F9. Ears (print STLs only; not in the assembly STLs).** 0.2 mm thick, Z 0 to 0.2.

- Half A: 12 mm rounds centred (+/-115, -121); 6 x 8 mm tabs, |X| 67 to 73, Y -2 to +6 (between the tooth
  and the arm slot; a round does not fit there).
- Half B: 12 mm rounds centred (+/-115, +121) and (+/-76, +2).

## 4. Clusters

| K-id | severity | resolved | how, in one line | depends on an in-doubt claim (which) |
|---|---|---|---|---|
| K-01 | critical | yes | socket = true 0.55 mm offset; butt faces kept as the datum; 0.6 / 0.8 mm bed reliefs; 1.0 mm lead-ins; flank clearance 0.549 measured, 0.261 / 0.116 as printed | K-07: the slack (0.58 mm typical) is harmless only if the seam stays in compression in play. K-25: relief sizes assume a foot of 0.2 to 0.3 mm on one or two layers. If K-07 is refuted, step `seam_fit_mm` down the table in section 2 |
| K-02 | critical | yes | boss start X 46 to 47: sled side clearance at the seam 0.5 mm measured (0.30 / 0.20 as printed), 0.45 mm in total with the halves at their side-play limit | none |
| K-03 | major | yes, if an integral snap is allowed (default); partly if not | a sprung arm per side on half A clicks into a groove on half B: 15 N (perfect print) to 24 N (typical) to pull the halves apart, against 4.3 N for the heaviest hanging half; calculated | K-35: if a stop nose is adopted, the win-stop case is also solved there and the arms serve only handling (grip off, sled parked, carried). The judge can then drop them with `detent_enabled=False` |
| K-04 | major | yes | channel runs to the palm wall: parked sled 1.787 mm inside its half (measured), 1.49 / 1.34 as printed; asserted at least 1.0 | none (the park step assumes both grips are off, K-49) |
| K-05 | major | partly | every measure the reviews proposed except squaring the thumb walls: ears, square brace and root edges, reliefs that keep ear stubs off mating faces, +/-0.29 mm side play for shrink; warp cannot be shown on a mesh | K-05 itself: if refuted, set `ears_enabled=False` (bed margin returns to 11 mm); nothing else depends on it |
| K-06 | minor | yes | boss to X 74: outboard wall 7.82 mm at its thinnest (v18 3.9), inside corners radius 1.15; 12.1 MPa at 500 N per tooth (v18 34). Tooth root radii on half A deferred (need a matching relief on half B; neck stress 2.65 MPa) | K-07: the wall is loaded only if the seam carries tension |
| K-07 | minor | yes, as a statement | both load cases rated in section 7: compression across 1005.3 mm2 (0.99 MPa) in table play; tension on the teeth as the handling case (7.64 MPa on 130.9 mm2). Text is for `docs_checks` | K-07 itself. If the seam does open in play, the 0.58 mm typical slack opens and closes each pull; the catch does not stop it (the barb slides 3 mm in its groove) |
| K-08 | minor | partly | arms cut the free vertical shear from 0.90 to 0.30 mm (measured, perfect print; about 0 as printed) and resist with 9 to 21 N/mm beyond it; the hinge grows from 0.70 to about 1.9 degrees typical (calculated), the price of the K-01 fit | none |
| K-09 | minor | partly | braces and root blocks square at the bed (measured); thumb walls keep their radius because squaring them changes the approved thumb face | none |

## 5. Printing

Both halves: one piece each, assembled Z up, underside on the bed, as v18. The pull stays in the layers.

| | `compact_frame_a` | `compact_frame_b` |
|---|---|---|
| on the bed | floor, palm block, thumb walls, braces, roots, seam bosses, two teeth, two arms, four ears | the same without teeth and arms |
| supports | none on any new or changed feature. The guide lip underside (Z 9.9) is unchanged and belongs to K-13 | same |
| steepest overhang added | 45 degrees: bed reliefs (0.6 and 0.8 mm), barb underside (2.1 mm long) | 45 degrees: bed reliefs, socket bottom flare (0.6 mm), groove upper face (1.3 mm) |
| longest bridge added | none | none |
| bed-side mating edges and relief | butt face 0.8 mm; tooth 0.6 mm; outer boss face 0.6 mm; arm inner edge 0.6 mm | butt face 0.8 mm; socket mouth flared 0.6 mm; outer boss face 0.6 mm |
| ears | two 12 mm rounds at the thumb tips, two 6 x 8 mm tabs on the seam edge | four 12 mm rounds (thumb tips, seam corners) |
| size with ears (measured) | 242.0 x 145.5 x 33.8 | 242.0 x 137.0 x 33.8 |
| margin on a 256 x 256 bed, centred (measured) | 7.0 mm in X, 55.25 mm in Y | 7.0 mm in X, 59.5 mm in Y |
| front-left 18 x 28 mm (P1S, X1C) | clear: the part starts at Y 55.25 | clear: the part starts at Y 59.5 |
| first layer, section at Z 0.1 (measured) | 18,583.7 mm2 (18,308.5 without ears) | 18,219.2 mm2 (17,834.9 without ears) |

- Heights are on the 0.2 mm grid: arm top 8.0, barb flat Z 3.8 to 4.2, groove Z 2.6 to 5.4, reliefs 0.4 /
  0.6 / 0.8 / 1.0.
- First layers as printed (worst print): tooth to socket 0.52 mm on layer 1 and 0.12 mm on layer 2 (the same
  as the body above); butt faces 0.8 mm apart on layer 1 and 0.4 mm on layer 2 when the faces above are in
  contact; arm slot 1.3 mm on layer 1, 0.9 mm above. No foot touches.
- The reliefs work with any first-layer compensation from 0 to 0.15 mm.
- Ears: trim with a knife after printing. A 0.2 mm stub left on a seam edge sits inside the 0.8 mm relief.
- At least 3 walls, so the 2.4 mm arm is all perimeter.
- Keep the slicer's Z seam off the seam end of each half (paint it onto the palm end). A seam ridge on a butt
  face stands the halves off; on a tooth flank or the barb it eats clearance.
- Both halves from one spool, in one session (F-14).

## 6. Hand steps

**Assemble**

1. Take both grips off the sled. The frame cannot close with a grip on the sled.
2. Lay half B (sockets, no prongs) flat on the table. Slide the bare sled into its channel from the seam
   end, flanges under the guide lips, and push it until it stops against the palm wall. Its end is then
   1.8 mm inside half B.
3. Hold half A level above half B with the seam ends together. Lower it straight down: its two teeth enter
   half B's sockets and its two prongs pass outside half B's seam bosses.
4. Press down on half A's two seam bosses, not on its palm end, until both prongs click and both floors lie
   flat on the table. About 15 to 30 N (calculated).
5. Slide the sled to the middle (its raised line on the seam).
6. Drop each grip in at its palm end and slide it onto its rails to its setting (`sled_grips` steps).

The other way round also works and was measured clear: sled parked in half A, half B lowered onto it.

**Take apart**

1. Take both grips off.
2. Push the bare sled all the way into one half, until it stops against that palm wall.
3. Hold that half down with one hand on its seam bosses. With the other hand lift the empty half straight up
   by its seam bosses. The prongs let go at about 15 to 30 N (calculated).
4. Slide the sled out of its half at the seam end.

**What holds the halves together between those two**

| situation | what holds | numbers |
|---|---|---|
| in play on a table | the palms and the table; the stop load presses the seam faces together (K-07 as stated); the sled across the seam; the catch | 55 mm of sled in each half at the start, 0.213 mm in the losing half at the reach 90 win (unchanged) |
| carried by one end | along the pull: the teeth, after the slack. Bending: teeth and butt faces, after about 1.9 degrees of hinge (typical print). Dropping out: the catch, and the sled flange when the sled is across the seam | catch 15 N (perfect print) to 24 N (typical) for the pair, 12 to 36 N across friction 0.2 to 0.4 and print growth; hanging half 2.6 N solid, 4.3 N with sled and both grips in it (calculated) |
| at a win stop, reach 90 | the catch keeps the halves level within 0.3 mm (perfect print; about 0 typical) and together up to the same force | a lift with hooked fingers raises the winner's half, sled and grips (4.3 N) and the other half comes with it. The halves part only if the other half is held down and the lift passes the catch force |
| with a grip off | the catch alone (the bare sled can slide to an end, 1.8 mm inside one half) | same force |

It is a catch, not a lock: a deliberate pull of 15 to 30 N at the seam parts the halves, which is also how
they come apart.

**If the catch is ruled out (`detent_enabled=False`)**: the steps are the same without the click and without
the 15 to 30 N. Only the sled holds the halves together vertically, as in v18, and the instructions must say:
"The frame is locked only while the sled lies across the seam. Do not lift it by one half with a grip off or
after a win at the 90 mm setting."

## 7. Stresses

theta = 26.565 degrees. Nominal sections, no stress concentration factor. All calculated, on measured sections.

| section | load case | stress at 1000 N, MPa | in-plane or across layers | target | miss |
|---|---|---|---|---|---|
| butt faces, whole seam (1005.3 mm2) | table play: the stop load returns through the frame as compression (K-07 as stated) | 1000 / 1005.3 = 0.99 | in-plane | 17 | none |
| butt faces, top band on the bosses, Z 16 to 19 (91.3 mm2) | the same load carried only at the top of the seam (load line at Z 24, above the faces) | 1000 / 91.3 = 10.95 | in-plane | 17 | none |
| tooth flanks, bearing (130.9 mm2 projected on a plane across Y) | seam in tension, 1000 N: hand-held, or K-07 refuted | 1000 / 130.9 = 7.64 | in-plane | 17 | none |
| tooth neck at the seam plane (10.02 x 19 less the two chamfers = 189.0 mm2) | same, 500 N per tooth | 500 / 189.0 = 2.65 | in-plane | 17 | none |
| outboard socket wall, half B, root at Y 6.5 (t = 8.68, h = 17.4 between the flares) | same. Spreading force per wall S = T / (2 tan theta) = 500 N without friction; it acts at Y 1.95, so the arm e = 4.55 | bending 6 S e / (h t^2) = 10.4, plus direct 250 / (h t) = 1.7: 12.1 (7.2 with friction 0.3; v18 34 by the same formula) | in-plane | 17 | none |
| inboard socket wall above the guide wall, half B (base at Z 16: 6.55 long x 2.82 thick) | same. Its share of S over Z 16 to 18: 500 x 2.0 / 17.4 = 57.5 N, 1.0 mm above the base | 57.5 x 1.0 / (6.55 x 2.82^2 / 6) = 6.6 (v18, 3.90 thick: 3.3) | across layers | 9 | none |
| detent arm root, half A (t = 2.4, h = 8.0, free length a = 23) | snapping on or off; not the 1000 N pull. Stress = 3 E t x / (2 a^2), E = 2000 MPa, x = deflection | 12.2 in CAD (x 0.90); 16.2 typical print (x 1.10, t 2.6); 18.4 worst print (x 1.20, t 2.7); 20.5 with the halves at their side-play limit while snapping (x 1.39, t 2.6) | in-plane | 17 | 1.4 on the worst print; 3.5 at the side-play limit; both only for the moment of the snap |

The 0.8 mm bed relief and the 0.4 mm floor chamfer are already in the 1005.3 mm2. The groove in half B's
boss face runs along the wall (1.95 mm2 out of 151 mm2) and is not in the 12.1 MPa figure.

Catch numbers behind the last row and section 6 (calculated; k = E h t^3 / (4 a^3)):

| case | deflection x | arm t | k, N/mm | spring force per arm | root strain | pull to part the pair, friction 0.3 (0.2 to 0.4) |
|---|---|---|---|---|---|---|
| CAD | 0.90 | 2.4 | 4.55 | 4.1 N | 0.61 % | 15.2 N (12.3 to 19.1) |
| typical print | 1.10 | 2.6 | 5.78 | 6.4 N | 0.81 % | 23.6 N (19.1 to 29.7) |
| worst print | 1.20 | 2.7 | 6.47 | 7.8 N | 0.92 % | 28.8 N (23.3 to 36.2) |

Pull to part = 2 x spring force x (1 + mu) / (1 - mu) for 45 degree faces. As printed the barb's 0.3 mm of
Z clearance closes to 0.02 mm (typical) or the barb seats 0.12 mm short of home with 0.8 N of preload
(worst): no rattle, no harm.

## 8. Interfaces

| interface | what this design needs from the other area | what it changes for the other area |
|---|---|---|
| sled length, channel length, park clearance | `sled_grips`: `sled_length_mm` <= 110.787 (the assert keeps `sled_park_margin_mm` >= 1.0). A relieved bottom edge on the sled ends (F-08) lifts the as-printed park margin from 1.09 / 0.74 to 1.49 / 1.34 mm | channel half 110.287 to 111.787; park clearance 0.287 to 1.787; the low ledge in front of each palm wall is gone; a sled with no grip overruns its win position by 2.0 mm instead of 0.5. Sled left in the losing half at the reach 90 win: 0.213 mm, unchanged |
| guide lip and sled flange | `sled_grips`: whichever lip shape is chosen, break the lip's seam-end edges (underside and inner face) 0.4 mm at 45 degrees, to match the floor chamfer | nothing. Lip, flange and their 0.5 mm are untouched. Free vertical step between the halves is 0.3 mm or less with the catch |
| seam boss and channel width | keep `seam_boss_x_mm[0]` >= `channel_lower_width_mm`/2 + 0.5 if the channel width changes | boss inner face at X +/-47.0 above Z 16 (was 46.0): 1 mm more room for a wider crimp bar and for E-11's wedges. Inboard socket wall above Z 16: 2.82 mm (was 3.90) |
| grip height against palm height | nothing | nothing |
| grip drop-in window | nothing | 56.787 mm with the sled centred, unchanged; the floor under it is now flat up to the palm wall |
| win travel and reach settings | nothing | nothing: 54.787 / 49.787 / 44.787 / 39.787 mm. `stop_inner_y_mm` no longer depends on `travel_each_mm`, so a stop nose (K-35) or any change of travel leaves the channel end where it is; if the palm inner wall moves (E-06), the channel end follows it |
| boss outer face and top (`hands_table`) | keep |X| 74.0 to 78.6, Y -19 to +13.5, Z 0 to 9 clear on both halves: the arm lives there. E-07's clamp tab (X 70 to 100, Y 3 to 18, K-39) cannot sit there. Boss-end ramps (E-14) must leave the root web (|X| 72.0 to 75.8, Y -18.0 to -13.4, Z 0 to 8 on half A) | boss outer face at X +/-74 (was 70). Its outer top edge already has a 1.0 mm chamfer that the barb rides over; 1.5 mm there (E-12) is fine. A 0.8 mm chamfer on the boss top edges at the seam (E-14) would cut the top band from 91.3 to about 67 mm2 and raise its worst-case bearing from 10.95 to about 15 MPa (calculated). The prong's two tip corners are square in plan; a 0.5 mm plan radius is free |
| bed-side edges and slicer settings | nothing: reliefs sized for a 0.3 mm foot on two layers (K-25) | first-layer compensation may be anything from 0 to 0.15 mm for the frames |
| table face (pads, K-39) | keep pad pockets 2 mm clear of the seam edge and of the arm slot | first-layer contact rises (section 5) |
| checks and text (`docs_checks`) | three v18 checks to rewrite (section 9): the lowering paths (build.py:451 to 455, assert at 632), the interlock formula and its 150 mm2 limit (466 to 475, assert at 633), the typed 0.5 (512, assert at 638). Stale text: build.py:542, 556, 572, 583, the assembly strings | new parameters and the `sled_park_margin_mm` assert; `seam_teeth(clear)` is replaced by `seam_teeth()` and `seam_sockets()` |

## 9. Checked

Each once, on the build copy (v18's `build.py` with the edits listed below). Scripts are in the scratch
folder: `measure.py` (writes `measure.json`), `measure2.py`, `show_checks.py`, `diag_mesh.py`,
`probe_volumes.py`.

Method, the same in every script: solids are rebuilt from the edited `build.py` and passed through the same
float32 round trip that `build.py` applies. Overlap is the volume of the intersection. Free movement is found
by bisection on overlap (tolerance 1e-4 mm3). Section distances use `Manifold.slice(z)` and shapely.

```python
def solid(m): return Manifold(m.to_mesh())
def ov(a, b): return max(0.0, float((a ^ b).volume()))
def first_contact(moving, fixed, direction, hi, lo=0.0, iters=24):
    d = np.asarray(direction, float)
    if ov(moving.translate([float(v) for v in d * hi]), fixed) <= 1e-4: return None
    for _ in range(iters):
        mid = (lo + hi) / 2
        if ov(moving.translate([float(v) for v in d * mid]), fixed) > 1e-4: hi = mid
        else: lo = mid
    return round((lo + hi) / 2, 4)
```

| # | what was built and measured | result |
|---|---|---|
| 1 | both halves, catch on and off: manifold status, components | no error; one component each |
| 2 | seam fit, halves without the catch: smallest tooth-to-socket distance in the section at Z 10 | 0.5493 mm (flanks, corners and tip) |
| 3 | the same at Z 0.1 / 0.3 / 0.5 / 18.9 | 1.55 / 1.1498 / 0.7496 / 2.35 mm |
| 4 | free movement of half A from seated: apart along Y; +X; -X; together along Y; seated overlap | 1.2298; 0.5498; 0.5501; 0.000 (butt faces touch); 0.0 mm3 |
| 5 | tooth outline; width at the seam plane (Z 10) | X 50.3714 to 65.6286, Y -2 to 6; 10.02 mm |
| 6 | interlock: overlap with half A drawn back by the slack + 0.5 mm, divided by 0.5 | 130.9 mm2 |
| 7 | butt faces: common area; top; area above Z 16 (`measure2.py`); gap between the halves at Z 0.1 / 0.3 / 0.5 / 0.7 / 0.9 | 1005.3 mm2; Z 19.0; 91.3 mm2; 1.4 / 1.0 / 0.6 / 0.2 / 0.0 mm |
| 8 | half B material beside the socket, section at Z 10 | Y 0.3: up to X 52.2401 and from 63.7599 to 74.0; Y 3.0: 50.8901 and 65.1099; Y 6.0: 49.9966 and 66.004; Y 6.5: 50.6785 and 65.3215. At Z 17.5 the same edges, with the inboard wall starting at X 47.0 |
| 9 | frame's smallest X within 25 mm of the seam at Z 5.2 / 7.0 / 9.7 / 17.0; sled flange; free sled movement in X, sled centred | 46.369 / 46.369 / 46.369 / 47.0; 45.869; 0.5 mm each way |
| 10 | half A pushed 0.5488 mm in X (the seam's limit): sled room (`measure2.py`) | 0.2256 + 0.2256 = 0.4512 mm |
| 11 | bare sled travel to its stop; parked end to the seam plane | 56.7868 mm; 1.7868 mm |
| 12 | lowering paths, sled parked, 80 positions each from 40 to 0.5 mm above seated: A onto B; B onto A; seated; A onto B with the sled 1.5 mm short of its stop | 0.0 mm3; 0.0; 0.0; 0.0 |
| 13 | catch: barb tip inside half B's boss face; overlap seated; free movement of half A up / down / in X / apart along Y | 0.9 mm; 0.0 mm3; 0.3 / 0.3 / 0.3 / 1.2298 mm |
| 14 | barbs alone against half B along the two paths, 0.25 mm steps | A onto B: interference from 15.0 to 0.5 mm above seated, 14.04 mm3 at most. B onto A: from 4.25 to 0.5 mm, 13.92 mm3. This is the snap |
| 15 | half A with the barbs cut off, both paths | 3.7e-5 mm3 at most (under the tolerance: clear) |
| 16 | arm slot width at Z 0.1 / 0.3 / 0.5 / 4.0 | 2.2 / 1.8 / 1.4 / 1.2 mm |
| 17 | print bodies with ears: size; components; first layer | section 5; one component each |
| 18 | bottom edges: section area in a window on a brace at Z 0.1 / 0.3 / 1.9; on a root block; on a thumb wall | 91.421 / 91.421 / 91.421; 411.406 / 411.406 / 411.406; 207.02 / 214.968 / 228.282 (thumb wall still rounded, as intended) |
| 19 | the build copy run once (`cad\build.py`); `show_checks.py` | all five parts and print meshes watertight, one component, fit the 256 mm cube. Motion tests, sweeps and fixed pairs 0.0 mm3. Win stops, terminal grips, contact faces, palm, thumb faces and braces pass. Three v18 checks fail, as expected (below) |
| 20 | volumes, reference build against the copy (`probe_volumes.py`) | half A 208,316.8 to 211,608.1 mm3 (+4.2 g at 1.27 g/cm3); half B 202,201.5 to 203,763.0 mm3 (+2.0 g); sled and grips unchanged |

Arithmetic on measured values (calculated): far barb still engaged 0.350 mm and arm 0.650 mm clear of half B's
boss with the halves at their side-play limit (0.9 - 0.5498 and 1.2 - 0.5498); thinnest outboard wall 7.82 mm
and thinnest inboard wall above Z 16 2.82 mm (74 and 47 against the outline's 58 +/- 8.179).

`measure2.py` ran before the last three edits (butt relief 0.6 to 0.8 mm, the slot's round end, the tab
width). None of them touches the channel walls or the faces above Z 16, so it was not rerun.

**v18 checks that fail on the copy** (not repaired; for the builder and `docs_checks`):

- `max_fastener_path_overlap_mm3` = 14.04, so the assert on build.py:632 ("Nominal interference") stops the
  run. Cause: the barbs on the two `frame_*_lowers_onto_parked_sled` paths (build.py:454 to 455), which is the
  designed snap. Fix: run those two paths on halves built with `detent_enabled=False`, and assert separately
  that the barbs interfere between 1 and 14 mm of lift and not when seated.
- `seam_interlock_projected_area` = 81.8 mm2 < 150 (build.py:466 to 475, assert on 633). v18's bite is
  `fit/slope` with slope 4/6; the tooth is 8 mm long, so the true slack is `fit / sin(atan(4/8))` = 1.2298 mm
  (matches the measurement). Fix: `bite = fit / math.sin(math.atan((w - n) / (L + 2.0)))`, area from the
  overlap at `bite + 0.5` divided by 0.5 (130.9 mm2), limit 120.
- `backup_stops_verified` False: build.py:512 has a typed `-0.5`. Fix: `-P['backup_stop_clearance_mm']`.

**Mesh note for the builder.** With the butt-face relief and the tooth chamfer both at 0.6 mm, the exported
halves had zero-area facets where the two chamfers meet at a union and read as not watertight (5 to 7
components, `diag_mesh.py`). With 0.8 mm on the butt faces and 0.6 mm on tooth and socket they are
watertight. Keep the two heights different. For the same reason the socket cutter is built from pieces that
do not share a face.

**Exact edits to v18's `build.py`**

Lines 11 to 12, old:

```python
from manifold3d import Manifold, Mesh
from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl
```

new:

```python
from manifold3d import Manifold, Mesh, CrossSection, JoinType
from cadlib import poly, cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl
```

Line 59, old:

```python
       seam_boss_x_mm=[46.0,70.0],seam_boss_half_y_mm=18.0,seam_boss_top_z_mm=19.0,
```

new:

```python
       seam_boss_x_mm=[47.0,74.0],seam_boss_half_y_mm=18.0,seam_boss_top_z_mm=19.0,
```

Line 63, old:

```python
       seam_tooth_reach_mm=6.0,seam_fit_mm=0.2,
```

new:

```python
       seam_tooth_reach_mm=6.0,seam_fit_mm=0.55,
       # v19 seam: true normal offset, plan radius on the tooth tip corners, 45 degree reliefs.
       seam_tooth_tip_radius_mm=0.6,seam_bed_chamfer_mm=0.6,seam_face_bed_chamfer_mm=0.8,seam_lead_in_mm=1.0,
       seam_floor_top_chamfer_mm=0.4,
       seam_boss_top_chamfer_mm=1.0,
       # v19 seam detent: a sprung arm on each side of half A, a V groove in half B's outer boss face.
       detent_enabled=True,detent_slot_mm=1.2,detent_arm_thickness_mm=2.4,detent_arm_height_mm=8.0,
       detent_arm_y_mm=[-18.0,12.5],detent_slot_end_y_mm=-14.0,detent_barb_y_mm=[6.0,12.0],
       detent_centre_z_mm=4.0,detent_engagement_mm=0.9,detent_barb_tip_flat_mm=0.4,
       detent_groove_y_mm=[3.0,15.0],detent_groove_tip_clearance_mm=0.4,detent_groove_z_clearance_mm=0.3,
       # v19 print aid: one-layer ears, print STL only.
       ears_enabled=True,ear_thickness_mm=0.2,
```

Line 83, old:

```python
P['stop_inner_y_mm']=P['sled_length_mm']/2+P['travel_each_mm']+P['backup_stop_clearance_mm']
```

new:

```python
# v19: the channel runs to the palm inner wall, whatever the win travel is. The palm wall is the
# bare sled's backup stop; the clearance and the park margin are derived, not typed.
P['stop_inner_y_mm']=P['palm_front_y_mm']
P['backup_stop_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']/2-P['travel_each_mm']
P['sled_park_margin_mm']=P['stop_inner_y_mm']-P['sled_length_mm']
assert P['sled_park_margin_mm']>=1.0 and P['backup_stop_clearance_mm']>=0.5,'Sled cannot park clear of the seam'
```

Lines 90 to 103: delete `seam_teeth(clear=0.0)` and put these functions in its place:

```python
def seam_tooth_outline(cx):
    """Plan outline of one seam tooth of half A: v18's trapezoid with its two tip corners rounded."""
    n=P['seam_tooth_neck_half_mm'];w=P['seam_tooth_head_half_mm'];L=P['seam_tooth_reach_mm'];r=P['seam_tooth_tip_radius_mm']
    return poly(fillet_pts([(cx-n,-2.0),(cx+n,-2.0),(cx+w,L),(cx-w,L)],[0,0,r,r],n=12))

def _ring(cs,z):
    return [(float(x),float(y),float(z)) for contour in cs.to_polygons() for x,y in contour]

def chamfered_prism(cs,z0,z1,bottom,top,extend=0.0):
    """Convex plan outline cs from z0 to z1 with a 45 degree chamfer at each end.

    bottom and top are signed plan offsets of the outline at the two ends: negative shrinks it
    (a chamfer on a solid), positive grows it (a flared mouth on a cut). extend adds a straight
    slab of the end outline beyond each end, for a cut that has to pass right through a part.
    """
    def off(d): return cs if d==0 else cs.offset(d,JoinType.Round,2.0,64)
    def hull(*rings): return Manifold.hull_points(np.asarray(sum((_ring(c,z) for c,z in rings),[]),dtype=float))
    if bottom<=0 and top<=0:
        # Narrower at both ends: one convex body.
        return hull((off(bottom),z0),(cs,z0-bottom),(cs,z1+top),(off(top),z1))
    # Wider at an end: not convex in profile. One convex flare per end, each with its own straight
    # extension, and a straight prism between them that starts and ends inside the flares, so no
    # two pieces share a face.
    assert bottom>0 and top>0
    low=hull((off(bottom),z0-extend),(off(bottom),z0),(cs,z0+bottom)) if extend>0 else hull((off(bottom),z0),(cs,z0+bottom))
    high=hull((cs,z1-top),(off(top),z1),(off(top),z1+extend)) if extend>0 else hull((cs,z1-top),(off(top),z1))
    mid=cs.extrude((z1-top/2)-(z0+bottom/2)).translate([0,0,z0+bottom/2])
    return low+mid+high

def seam_teeth():
    """Half A's teeth, reaching across the seam into half B.

    v18's trapezoid in plan, narrow at the seam and wide at its tip, walls vertical, so the halves
    still mesh by lowering one onto the other. 0.6 mm chamfer at the bed, 1.0 mm lead-in at the top.
    """
    top=P['seam_boss_top_z_mm']
    return union_all([chamfered_prism(seam_tooth_outline(cx),0.0,top,-P['seam_bed_chamfer_mm'],-P['seam_lead_in_mm'])
                      for c in P['seam_tooth_centres_x_mm'] for cx in (-c,c)])

def seam_sockets():
    """Half B's sockets: the tooth outline moved out seam_fit_mm square to every face, flared at bed and top."""
    top=P['seam_boss_top_z_mm']
    return union_all([chamfered_prism(seam_tooth_outline(cx).offset(P['seam_fit_mm'],JoinType.Round,2.0,64),0.0,top,
                                      P['seam_bed_chamfer_mm'],P['seam_lead_in_mm'],extend=1.0)
                      for c in P['seam_tooth_centres_x_mm'] for cx in (-c,c)])

def seam_face_reliefs(sign):
    """45 degree reliefs cut along one half's seam face. sign=-1 for half A, +1 for half B.

    The bed edge of the whole face (elephant foot), and the top edge of the floor inside the
    channel so the sled's end rides over the seam.
    """
    c=P['seam_face_bed_chamfer_mm'];f=P['seam_floor_top_chamfer_mm'];t=P['floor_thickness_mm'];e=0.01
    lower=P['channel_lower_width_mm']/2;clip_x=P['frame_overall_width_mm']/2+5
    bed=prism_x([(sign*(c+e),-e),(-sign*e,-e),(-sign*e,c+e)],-clip_x,clip_x)
    floor=prism_x([(sign*(f+e),t+e),(-sign*e,t+e),(-sign*e,t-f-e)],-lower,lower)
    return bed+floor

def detent_arms():
    """Half A's two sprung arms. Each runs along the outer boss face and past the seam; its barb
    clicks into a V groove in half B's outer boss face. Printed on the bed, it flexes in the layers."""
    x1=P['seam_boss_x_mm'][1];s=P['detent_slot_mm'];t=P['detent_arm_thickness_mm'];h=P['detent_arm_height_mm']
    y0,y1=P['detent_arm_y_mm'];ys=P['detent_slot_end_y_mm'];b0,b1=P['detent_barb_y_mm']
    zc=P['detent_centre_z_mm'];flat=P['detent_barb_tip_flat_mm'];c=P['seam_bed_chamfer_mm']
    xi=x1+s;xo=xi+t;tip=x1-P['detent_engagement_mm'];rise=xi-tip
    arm=prism_y([(xi+c,0),(xo,0),(xo,h-0.4),(xo-0.4,h),(xi+0.4,h),(xi,h-0.4),(xi,c)],y0,y1)
    # Root web: fills the slot behind ys. The slot ends in a full 0.6 mm radius (one convex cutter: a
    # round at ys joined to the straight slot). The web reaches under the arm's bed chamfer so no
    # tunnel is left at the root.
    slot_end=Manifold.batch_hull([cyl(s,h+2,z0=-1,x=x1+s/2,y=ys),box(x1,xi,ys,ys+s,-1,h+1)])
    web=box(x1-2.0,xi+c+0.01,y0,ys+s/2,0,h)-slot_end
    barb=prism_y([(xi+0.01,zc-flat/2-rise-0.01),(tip,zc-flat/2),(tip,zc+flat/2),(xi+0.01,zc+flat/2+rise+0.01)],b0,b1)
    one=arm+web+barb
    return one+one.mirror([1,0,0])

def detent_grooves():
    """Half B's two V grooves for the barbs, cut in the outer boss faces."""
    x1=P['seam_boss_x_mm'][1];g0,g1=P['detent_groove_y_mm'];zc=P['detent_centre_z_mm']
    depth=P['detent_engagement_mm']+P['detent_groove_tip_clearance_mm']
    half=P['detent_barb_tip_flat_mm']/2+P['detent_engagement_mm']+P['detent_groove_z_clearance_mm']
    one=prism_y([(x1+0.01,zc-half-0.01),(x1-depth,zc-half+depth),(x1-depth,zc+half-depth),(x1+0.01,zc+half+0.01)],g0,g1)
    return one+one.mirror([1,0,0])

def halves():
    """Both frame halves with the v19 seam. Half A keeps the teeth and the arms, half B the sockets and grooves."""
    whole=frame();clip_x=P['frame_overall_width_mm']/2+5;clip_y=P['frame_length_mm']/2+5
    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,35))-seam_face_reliefs(-1)+seam_teeth()
    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,35))-seam_face_reliefs(1)-seam_sockets()
    if P['detent_enabled']:
        a+=detent_arms();b-=detent_grooves()
    return a,b

def print_ears(sign):
    """One-layer hold-down ears for one half, print STL only. sign=-1 for half A, +1 for half B."""
    if not P['ears_enabled']:return None
    t=P['ear_thickness_mm'];x1=P['seam_boss_x_mm'][1];out=[]
    for sx in (-1,1):
        # Thumb wall tip: a 12 mm round in front of the wall's outer front corner.
        out.append(cyl(12.0,t,x=sx*115.0,y=sign*121.0))
        # Seam boss corner. Half B: a 12 mm round that wraps the outer corner. Half A: the detent arm is
        # in that place, so a 6 x 8 mm tab on the seam edge between the tooth and the detent slot.
        if sign>0:out.append(cyl(12.0,t,x=sx*(x1+2.0),y=2.0))
        else:out.append(box(min(sx*67.0,sx*(x1-1.0)),max(sx*67.0,sx*(x1-1.0)),-2.0,6.0,0,t))
    return union_all(out)
```

Lines 129 to 131 (in `frame()`), old:

```python
        brace=rounded_block(-5,5,-length/2-5,length/2+5,0,14,2,32).rotate([0,0,-45]).translate([83,103,0])
        brace=brace^box(46,117,60,133,-1,20)
        root=rounded_block(48,63,66,86,0,14,2,32)
```

new:

```python
        # v19: brace and root are built from Z=-2 and trimmed at the bed, so their bottom edges are square.
        brace=rounded_block(-5,5,-length/2-5,length/2+5,-2,14,2,32).rotate([0,0,-45]).translate([83,103,0])
        brace=brace^box(46,117,60,133,0,20)
        root=rounded_block(48,63,66,86,-2,14,2,32)^box(40,70,60,90,0,20)
```

Line 140 (end of `frame()`), old:

```python
    return union_all(bits)
```

new:

```python
    # v19: 45 degree chamfers on the outer boss face. 0.6 mm at the bed (elephant foot; it also keeps the
    # detent slot open on the first layers) and 1.0 mm at the top (the detent barb rides over it).
    x1=P['seam_boss_x_mm'][1];hy=P['seam_boss_half_y_mm']+0.01;c=P['seam_bed_chamfer_mm'];k=P['seam_boss_top_chamfer_mm']
    top=P['seam_boss_top_z_mm'];e=0.01
    cut=prism_y([(x1-c-e,-e),(x1+e,-e),(x1+e,c+e)],-hy,hy)+prism_y([(x1-k-e,top+e),(x1+e,top+e),(x1+e,top-k-e)],-hy,hy)
    return union_all(bits)-cut-cut.mirror([1,0,0])
```

Lines 348 to 352 (in `main()`), old:

```python
    whole=frame();clip_x=P['frame_overall_width_mm']/2+5;clip_y=P['frame_length_mm']/2+5
    # Half A keeps its own teeth, which reach across the seam; half B gets the matching sockets.
    teeth=seam_teeth();sockets=seam_teeth(P['seam_fit_mm'])
    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,35))+(whole^teeth)
    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,35))-sockets
```

new:

```python
    # Half A keeps its own teeth, which reach across the seam; half B gets the matching sockets.
    a,b=halves()
```

Lines 357 and 359 (in `add()`), old:

```python
    def add(name,m,role,color,motion='fixed',kind=None,notes=None):
        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'));tp=export_stl(print_copy(m,kind),str(ROOT/'print'/f'{name}.stl'))
```

new:

```python
    def add(name,m,role,color,motion='fixed',kind=None,notes=None,print_extra=None):
        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'))
        tp=export_stl(print_copy(m if print_extra is None else m+print_extra,kind),str(ROOT/'print'/f'{name}.stl'))
```

Lines 378 and 379: add one argument to each call, nothing else:
`add('compact_frame_a',a,'frame','#3d6e71',print_extra=print_ears(-1),notes=...)` and
`add('compact_frame_b',b,'frame','#3d6e71',print_extra=print_ears(1),notes=...)`.

## 10. Not checked

- Nothing was printed. No slicer run: the 1.2 mm slot, the 2.4 mm arm and the ears were not sliced.
- Every as-printed figure is a hand calculation from the brief's allowance; no grown mesh was built.
- The catch's stiffness, strain, snap force and pull-apart force are calculated (E 2000 MPa, friction 0.2 to
  0.4, free length 23 mm, no root flexibility). Its life over repeated snaps and its creep are not assessed.
- Hinge (about 1.9 degrees typical) and roll angles are calculated from the slack, not measured on the meshes.
- Stresses are hand calculations on nominal sections, no stress concentration, no finite elements.
- Warp and shrink: not modelled. Whether the ears and the square bottom edges are enough is not known.
- Whether the seam stays in compression in play (K-07) and how big the elephant foot is (K-25): taken as stated.
- Lowering a half that is tilted or off-line: only straight vertical paths were sampled.
- The three failing v18 checks were not repaired, and no new check was written into `build.py`.
- The other areas' changes (lip shape, sled edges, grips, stop nose, chamfers, pads) are not in the copy.

## 11. User decisions

| decision | default the builder builds | if he decides the other way |
|---|---|---|
| Does "no fasteners" allow a sprung arm that is part of half A and clicks into half B? It is printed, not metal, not a separate part; the part count stays five. | Yes: build the catch (`detent_enabled=True`). | `detent_enabled=False`. K-03 falls to "partly" (text only: the frame is locked only while the sled is across the seam) and K-08 to "no". All seam fit numbers in this file were measured without the catch and stay valid. The boss stays at X 74 for K-06. |
| Square the bottom edge of the thumb walls for more bed contact at the tips (K-09, K-05)? The flat thumb face would then start at Z 0 instead of Z 1.5 and be 12.5 mm high instead of 11.0. | No: keep the approved thumb face. Braces and root blocks only. | Build the wall from Z -1.5 and trim at Z 0 (build.py:127), and change the thumb check (build.py:299 to 312). First layer under each wall 10.0 mm wide instead of 8.05. |
| Ears: eight one-layer ears per pair of halves to trim with a knife. | Modelled in the print STLs (`ears_enabled=True`). | `ears_enabled=False`: bed margin 11 mm; use the slicer's brim ears or nothing. |

## 12. Risks and first-print tests

| risk on the first PETG print | small test that finds out |
|---|---|
| 0.55 mm is looser than an accurate printer needs (1.2 mm of slack, 4 degrees of hinge on a perfect print), or still tight on a wet spool | Seam coupon: cut X 44 to 80, Y -22 to +22, Z 0 to 19 from both halves (boss, tooth, socket, arm, groove). Print three pairs with `seam_fit_mm` 0.45, 0.50, 0.55. Take the smallest that drops together without force apart from the click and lifts apart by hand |
| the catch is too weak, too stiff, or whitens at the root | On the coupon: snap 20 times, look at the arm root for whitening, measure the pull to part with a luggage scale. Target 5 to 15 N for the one arm of a coupon (10 to 30 N for the pair). Tune with `detent_engagement_mm` (0.7 to 1.0) or `detent_arm_thickness_mm` (2.0 to 2.4) |
| a prong is bent or snapped when half A is loose in a bag: 10 N sideways at the tip reaches the low-end strength (calculated: 34 MPa x 9.2 mm4 / 1.2 mm / 26.5 mm) | Store the device assembled. Bend one coupon arm outward by hand until it yields, to learn the margin. If it is too easy, shorten the prong and accept a stiffer catch |
| strings or a fused first layer in the arm slot | Look through the slot after printing; clear with a blade. If it fuses, widen `detent_slot_mm` to 1.6 |
| seam corners or thumb tips lift (K-05) | Lay each half on a flat plate: feeler gauge under the four extremities, 0.2 mm or less. Join the halves on the plate: both floors flat, no gap at the seam above Z 1 |
| the halves shrink differently and the teeth bind | Print both from one spool in one session; if they bind, measure the tooth spacing (116.0) on both halves |
| a Z seam ridge on a butt face or flank | Check where the slicer put it before printing; paint it to the palm end |
| the sled drags at the seam | With the halves joined and pushed sideways to their limit, slide the bare sled end to end: no drag at the seam |
| the sled does not park clear | Push the bare sled home, lower the other half, then check with a 1.0 mm feeler between sled end and seam face |
| the jointed feel when carried by one end (hinge about 2 degrees) bothers the user | Carry the assembled prototype by one end. If it bothers, take the smaller fit from the coupon test |
