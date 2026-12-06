# sled_grips: robust prototype (designer proposal)

Angle: a first PETG print that works first time and survives two adults squeezing hard. Designed against the
panel lead's fixed frame (sled 110.0, grip deck Z 18.8, crimp top Z 28.8, reaches 90 / 85 / 80 / 75 kept) and the
hands design's 25 mm stop nose, 88 mm crimp bar and rib ending at Y 55.0.

## 1. Concept

The tilt-to-release lock stays (lift the front about 4.2 degrees, slide, drop), but each part that carried the pull
across a thin layer-line root is rebuilt. The two teeth become a **rack that bears on the rib and both rail heads at
once** (bearing width 56.2 mm measured, v18 30 mm): equal teeth 2.0 mm, lands 2.3 mm, 0.35 mm fit per face, a
1.1 mm contact band, chamfered roots on both parts. Each tooth runs wall to wall across the channel and both
grooves, so it prints as a bridge anchored at both ends. The grip **seats on the three land tops around its teeth**
(roof Z 15.4 on rack top Z 15.4): not on a tooth tip, not on the deck. The **tail hook moves to the two inner legs
only**, with a solid lip on each face of each leg: one under the rail's inner 45 degree flank, one under a new
45 degree flank on the rib. The two sideways pushes on each leg oppose, so the leg root carries tension, not
bending; the outer legs carry no hook load. The tail recess goes: the release pivots on the tail's bottom edge. The
guide lip and the sled flange become parallel 45 degree faces. Pitch stays 5 mm and the four reaches stay: one tooth
carrying everything is 1.5 times over the 9 MPa layer target seated (1.8 times when the grip has rocked onto its
hook); the two teeth sharing 60/40 are under it seated and 1.09 times over rocked. The grip body behind the crimp
(1.21 to 1.36 times over 17 MPa) and the sled at the free notch nearest the hook (up to 1.48 times, if the frame
takes none of the couple) are the other open misses.

Changes, one line each:
- Teeth at local Y -15.5 and -20.5, 2.0 mm, Z 14.0 to 15.4, wall to wall across X +/-35.4.
- Five notches at Y 29.5 to 49.5 across rib and rail heads, 2.7 mm wide, floor Z 13.4, chamfered.
- Seat roof Z 15.4 over local Y -24.15 to -11.85; other roofs Z 16.0, hook-zone groove roof Z 15.8.
- Rails at X +/-28: inner flank 45 degrees, outer side solid and vertical, top Z 15.4.
- Rib with 45 degree flanks (neck +/-12), top Z 15.4; rack runs Y 4 to 55.0 with 1.0 mm lead-ins.
- Hook: four lips on the inner legs only, local Y -45 to -37, catch gap 1.4 to 1.2 mm.
- Fits: tooth 0.35 per face, groove 0.40 per side; 0.4 mm x 45 degree relief on every grip bed edge.
- Corner fills: tooth roots 0.3, notch floors 0.5, inner-leg roof corners 0.4, crimp finger-face root 1.0.
- Tail recess removed. Guide lip underside and sled flange top at 45 degrees with a 0.8 mm gap.
- Sled deck 0.6 lower (Z 10.4) under the grip's front at |Y| 38 to 55, so a rocking grip never lands on the sled end.
- Centre mark 1.2 mm wide, Z 18.8 to 19.2.

## 2. Parameters

v18 values cite the v18 build.py line. New values live in the `G19` dict in the build copy (section 9).

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| index_teeth_local_y_mm | -20.0, -30.0 (build.py:49) | teeth_y -15.5, -20.5 | both teeth over the rack; -15.5 is the most forward that still blocks a seat at hp 70 | K-11, K-12, K-41 |
| index_tooth_heights_mm | 2.0, 1.0 (build.py:49) | both: tip Z 14.0, root Z 15.4 | equal teeth can share the load | K-11, K-15, K-16 |
| index_tooth_width_mm | 2.0 (build.py:50) | 2.0 (tooth_half 1.0) + 0.3 x 45 deg root fill | tooth and land come out equal, 13.6 and 13.8 MPa | K-11, K-19 |
| index_tooth_fit_mm | 0.25 (build.py:50) | 0.35 per face (notch_half 1.35) | as-printed loss 0.2 to 0.3 per face | K-23 |
| index_tooth_half_x_mm | 15.0 (build.py:50) | teeth span X -35.4 to 35.4 | anchored at both walls; bear on rib and both rail heads | K-10, K-11 |
| index_positions_mm | 20 to 45, six (build.py:40) | notch_y 29.5, 34.5, 39.5, 44.5, 49.5; notch_half_x 37.0 | five notches serve four settings with two teeth | K-12, K-41 |
| index_notch_floor_z_mm | 13.0 (build.py:51) | notch_floor_z 13.4; land_root_ch 0.5; land_top_ch 0.3 | 0.45 mm tip clearance; no sharp floor corner | K-12, K-15, K-19 |
| index_rib_top_z_mm | 15.0 (build.py:51) | rack_top_z 15.4 (rib and rail heads) | seat datum; on the layer grid from Z 5.4 | K-15, K-31 |
| dovetail_centres_x_mm | -29, 29 (build.py:39) | rail_x +/-28 | inner leg 5.1, outer leg 4.6 in the 80 mm grip | K-14 |
| male_rail_profile | 36 deg flanks both sides, top 15.5 (build.py:166) | rail_profile19: neck +/-4 to Z 12.0, inner flank 45 deg to Z 15.0, outer side vertical, top 15.4 | printable flank; solid outer side adds section | K-26, K-18, K-31 |
| rib | box X +/-15, Z 10.8 to 15.0 (build.py:176) | rib_profile19: neck +/-12 to Z 12.0, 45 deg flanks to +/-15 at Z 15.0, top 15.4 | the inner legs hook it | K-14 |
| dovetail_end_y_mm | 54.0 (build.py:39) | rack_y1 55.0, lead_in 1.0 x 45 deg | flush end per the hands design; entry lead-in | K-32, K-41 |
| hook_local_y0_mm, y1 | -46.0, -34.0 (build.py:43) | hook_y0 -45.0, hook_y1 -37.0 | inside the base; lip rise at release 0.56 at -37 | K-14, K-22 |
| hook_lip_drop_mm | 0.55 (build.py:43) | hook_gap0 1.4 at -45, hook_gap1 1.2 at -37 (vertical) | release margin on a poor print; even contact when the grip rocks | K-14, K-22 |
| hook_roof_z_mm | 16.6 (build.py:43) | hook_roof_z 15.8 | roof 3.0 thick over the hook | K-14 |
| index_channel_roof_z_mm | 16.0 (build.py:51) | roof_z 16.0; seat_y0/seat_y1 -24.15/-11.85 at Z 15.4 | grip seats on land tops | K-15, K-16 |
| female rail groove | x0 +/-7.3 (build.py:170) | groove 7.4 | 0.40 per side | K-24 |
| tail_recess_y_mm | 2.0, 46.0 (build.py:45) | removed | release pivots on the tail edge | K-28 |
| guide_lip_bottom_z_mm | 9.9 flat (build.py:19, 111) | 45 deg underside: Z 7.8 at X 46.369 to Z 12.9 at X 41.2725 | prints without support; 0.8 mm gap | K-13 |
| sled flange | Z 5.4 to 9.4, deck 81.545 wide (build.py:173) | base 91.738 to Z 7.5, 45 deg bevel to X +/-42.369 at Z 11.0 | parallel to the lip | K-13 |
| sled_deck_top_z_mm | 11.0 (build.py:19) | 11.0, but 10.4 over X +/-40.4 at abs(Y) 38 to 55 | grip rock pivots on its seat at every setting; 0.8 gap at the sled end against a 0.56 drop | K-16 |
| centreline mark | 0.7 x 0.4, Z 18.7 to 19.1 (build.py:180) | 1.2 wide, Z 18.8 to 19.2 | three perimeters, two layers, on grid | K-30, K-31 |
| relief | none | 0.4 x 45 deg on every grip bed edge | first-layer foot | K-25 |
| finger_ch | sharp (build.py:199) | 1.0 x 45 deg at local Y -7, Z 18.8 | crimp root | K-19 |
| leg corners | sharp | 0.4 x 45 deg at the four inner-leg roof corners, local Y -45 to -30 | hook load path | K-14, K-19 |

## 3. New and changed features

Grip, local axes (player B; player A is the same part turned 180 degrees). Bed Z 11.2, deck top Z 18.8.
- Base: 80 x 52 at Y -45 to +7 (v18 outline), bottom edge relieved 0.4 x 45 deg all round.
- Channel X +/-15.5 and grooves X +/-28 +/- 7.4, open from Y -46 to +8, roofs Z 16.0, bed edges relieved.
- Seat: roofs over channel and both grooves drop to Z 15.4 from Y -24.15 to -11.85. That span is exactly the
  land behind the rear tooth, the land between the teeth and the land ahead of the front tooth.
- Teeth: Y -15.5 +/- 1.0 and -20.5 +/- 1.0, Z 14.0 to 15.4, X -35.4 to 35.4 (joined to the inner legs and both
  groove walls); 0.3 x 45 deg fill at the root, so 2.39 mm wide at Z 15.3 (measured).
- Hook zone Y -45 to -37: groove roof Z 15.8. Four lips, two on each inner leg. Rail-side lip: from the groove
  wall at |x| 20.6 to its tip at 5.0 from the rail centre (1.0 clear of the neck). Rib-side lip: from the channel
  wall at |x| 15.5 to its tip at |x| 13.0 (1.0 clear of the rib neck). Each catch face runs parallel to its 45 deg
  flank, 1.4 mm below it at Y -45 and 1.2 mm below at Y -37 (measured 1.375, 1.28, 1.185 at Y -44.8, -41, -37.2).
  The lip tip edge is relieved 0.4 x 45 deg, which leaves a 90 deg edge, not a knife edge.
- Outer legs X 35.4 to 40.0: plain, no lip.
- Corner fills 0.4 x 45 deg at the channel and groove roof corners of both inner legs, Y -45 to -30.
- Crimp bar unchanged (X +/-39, Y +/-7, top Z 28.8) plus a 1.0 x 45 deg fill at its finger-face root (Y -7).

Sled, world axes (+Y half shown, -Y half turned 180 degrees). Bottom Z 5.4.
- Body: 91.738 wide to Z 7.5, 45 deg bevel to 84.738 wide at Z 11.0 (deck top), 110.0 long. Deck top Z 10.4
  over X +/-40.4 from abs(Y) 38.0 to the ends (rail and rib bottoms sit at Z 10.0, inside the deck).
- Rails at X +/-28, Y 4 to 55.0: neck 8 wide to Z 12.0; inner flank 45 deg to X 28 - 7 at Z 15.0; outer side
  vertical at X 35; top Z 15.4.
- Rib Y 4 to 55.0: neck +/-12 to Z 12.0, flanks 45 deg to +/-15 at Z 15.0, top Z 15.4.
- Notches at Y 29.5, 34.5, 39.5, 44.5, 49.5 (mirrored), 2.7 wide, across X +/-37 (rib and both rail heads), floor
  Z 13.4 with 0.5 x 45 deg floor fills, 0.3 x 45 deg chamfer on each land top edge. Lands 2.3 mm.
- Lead-in 1.0 x 45 deg on the rack's top edge at Y 54 to 55.
- Centre bridge as v18 (X +/-40.7725, Y +/-4, to Z 18.8); centre mark X +/-18, Y +/-0.6, Z 18.8 to 19.2.
- Tail recesses removed.

Frame (one line, in the frame's file): guide lip underside becomes a 45 deg face from (X 46.469, Z 7.7) to
(X 41.2725, Z 12.8965), top Z 16.0 unchanged. Vertical and sideways gap to the sled bevel: 0.8 mm.

## 4. Clusters

| K-id | severity | resolved | how | depends on in-doubt claim |
|---|---|---|---|---|
| K-10 | critical | yes | teeth run wall to wall (anchored bridges, 31 mm over the channel, 14.8 over each groove); layer check finds no unsupported region on grip or sled | bridge sag on a 31 mm span is under the 0.45 mm tip clearance (not printed) |
| K-11 | critical | partly | rack bears on rib and both rail heads (60.6 mm tooth root, 56.2 mm contact); tooth root 13.6 MPa seated with one tooth carrying all (12.5 rocked), 8.2 MPa at 60/40; target 9 across layers; v18 67 to 100 | load sharing between the two teeth (60/40 assumed; 70/30 gives 9.5) |
| K-12 | critical | partly | lands 2.3 mm, 53.6 mm wide at the root, 0.5 mm floor fills; one tooth 13.8 MPa seated, 16.4 rocked; 60/40 gives 8.3 seated, 9.8 rocked; v18 21 to 32 | same sharing claim |
| K-13 | major | yes | guide lip underside 45 deg (prints unsupported), sled flange top 45 deg parallel, 0.8 mm gap | 45 deg facing-face loss 0.21 to 0.42 + 0.05 |
| K-14 | major | yes | solid lips 2.0 mm overlap, on the inner legs only, opposing pushes; leg 5.8 MPa nominal; lip root 13.5 MPa in-plane; roof 3.0; outer legs unloaded | corner peak at the 0.4 fills not computed |
| K-15 | major | yes | grip seats on three land tops; tooth tips 0.45 mm above the floor fills; X held by grooves 0.40, Y by teeth 0.35, up by the lips | none |
| K-16 | major | yes | rock pivots on the seat front edge at the rack, about 1.9 deg until the lips catch, at every setting (the front never meets the sled end: 0.8 gap against a 0.56 drop); teeth keep 1.01 and 0.85 of the 1.1 mm band (v18 0.25 to 0.47 left) | printed lip gap 1.1 at Y -44.8 |
| K-17 | major | partly | finger-face root fill; body top 20.6 to 23.1 MPa at every setting (target 17 in-plane, miss 1.21x to 1.36x); I chose the seat pivot for the teeth over sled-end support for the body | finger line Z 25.05 to 26.3 |
| K-18 | major | partly | solid outer rail sides; centre section 16.3 to 17.5 MPa; the free notch nearest the hook reaches 18.0 to 25.1 MPa at hp 55 to 65 if the frame carries none of the couple | frame support of the sled (not modelled) |
| K-19 | major | partly | fills at tooth roots 0.3, notch floors 0.5, inner-leg roof corners 0.4, crimp root 1.0; rail foot and lip-to-wall corners still sharp | Kt values not computed |
| K-20 | major | partly | covered by the 17 / 9 MPa targets (ADDENDUM); every miss in section 7 is also a fatigue miss | targets as fatigue proxy |
| K-21 | major | partly | no rake (keeps index stress and fit); a pull more than 17 to 19 deg above level (no friction; about 26 deg with friction 0.3) can lift the grip; forearm-level rule and angle pull test | friction 0.3 |
| K-22 | major | yes | release needs 4.24 deg (tooth tips 0.3 above the lands); lip rise 0.56 at Y -37 against 1.185 CAD gap (0.92 typical, 0.71 poor print); collision-free tilt 7.6 deg (hp 50) and 9.4 deg (hp 65) | print loss 2.83 g_w + 0.05 |
| K-23 | major | yes | 0.35 mm per face, measured at rib and rail head | as-printed loss 0.2 to 0.3 |
| K-24 | major | yes | grooves 0.40 per side; channel 0.5 per side | none |
| K-25 | major | yes | 0.4 x 45 deg relief on every grip bed edge, lip tips included; sled sides keep 0.5 mm side gap | foot 0.15 |
| K-26 | minor | yes | 45 deg flanks on rails and rib | none |
| K-27 | minor | partly | no seat beyond hp 65 (blocked at hp 70, measured); an unseated grip still slides to the palm wall, where the hands design's nose stops it | hands design nose |
| K-28 | minor | yes | tail recess removed | none |
| K-29 | minor | partly | no fins at the deck edge (bevel); slivers not sliced | slicer not run |
| K-30 | minor | yes | mark 1.2 wide, 0.4 tall | none |
| K-31 | minor | yes | rack top 15.4, notch floor 13.4, mark 19.2, lip 7.8 to 16.0 on the 0.2 grid; chamfer starts off grid only | none |
| K-32 | minor | partly | 1.0 mm lead-ins on rack ends; entry window is the frame's and the nose lengthens the grip to 77 mm | hands design nose |
| K-33 | minor | partly | instructions: no load at rest, keep under 50 C; loaded stresses still above half strength at hp 60 to 65 | none |
| K-34 | minor | partly | teeth now 2.0 mm bridges joined at both ends, lips solid; drop not tested | none |

## 5. Printing

- Grip: bed-down at Z 11.2, no supports. Bridges: seat roof and channel roof 31 mm, groove roofs 14.8 mm, each
  tooth's first layer 31 mm over the channel and 14.8 mm over each groove, all anchored at both ends. Lip tops and
  corner fills are 45 deg. Heights from the bed: tooth tip 2.8, seat 4.2, hook roof 4.6, roof 4.8, deck 7.6, all on
  the 0.2 grid. Volume 28.2 cm3.
- Sled: bottom down at Z 5.4, no supports. Rail and rib flanks and the body bevel are 45 deg overhangs; notches
  open upward. Rack top 10.0 and notch floor 8.0 above the bed. Volume 79.5 cm3.
- Frame lip: the 45 deg underside prints without support (the frame's other faces are the frame designer's).
- Settings: Generic PETG, 0.2 layers, 0.4 nozzle, at least 4 walls on grip and sled so the teeth, lands and lips are
  solid perimeters (a 2.0 mm tooth is five 0.4 lines). Keep the first-layer foot at or below 0.15 mm (the 0.4 relief
  covers it).

## 6. Hand steps (only those this design changes)

1. Fit a grip: hold it level at the palm end of its half, tail first, grooves over the rails. Push it onto the rail
   ends (1 mm lead-ins), lift the front a little and slide it in until the teeth drop into a setting.
2. Change reach: lift the front of the grip about 3.5 mm at the crimp bar (4.2 deg), slide it one 5 mm step, let it
   drop. It must sit flat and not rock. It will not seat outside the four settings.
3. Remove: lift the front, slide out past the rail ends at the palm end.
4. Pull with the forearm level along the table. A pull angled more than about 17 deg upward can lift the grip.

## 7. Stresses at 1000 N

Load: 1000 N at the finger line Z 25.05 to 26.3 (crimp top 28.8). Tooth contact centroid Z 14.55 (band 14.0 to
15.1). Hook load R = F (z_f - 14.55) / 29.15 = 360 to 403 N, where 29.15 mm runs from the seat front edge (local
-11.85) to the lip centroid (local -41.0). Bending: sigma = 6 P a / (b t^2). Section properties from mesh slices.

| section | load case | stress at 1000 N | in-plane or across layers | target | miss |
|---|---|---|---|---|---|
| tooth root, Z 15.1: b 60.6 (31 + 2 x 14.8), t 2.0 | one tooth carries all, a = 15.1 - 14.55 = 0.55 | 6 x 1000 x 0.55 / (60.6 x 2.0^2) = 13.6 | across | 9 | 1.51x |
| tooth root | two teeth 60/40 | 0.6 x 13.6 = 8.2 | across | 9 | none (70/30: 9.5, 1.06x) |
| land root, Z 13.9: b 53.6 (measured), t 2.3 | one tooth, a = 14.55 - 13.9 = 0.65 | 6 x 1000 x 0.65 / (53.6 x 2.3^2) = 13.8 | across | 9 | 1.53x |
| land root | two teeth 60/40 | 8.3 | across | 9 | none (70/30: 9.6, 1.07x) |
| tooth and land shear | one tooth | 1000 / (53.6 x 2.3) = 8.1 | across (interlayer) | 9 | none |
| contact bearing | one tooth, band 1.1 x 56.2 | 1000 / 61.8 = 16.2 compression | either | 17 | none |
| hook lip root, vertical face 8 x 2.8 | R/4 = 101 N down at 1.4 from the wall | 6 x 141 / (8 x 2.8^2) = 13.5 | in-plane | 17 | none |
| inner leg root, t 5.1, length 8 + 4.6 spread = 12.6 | tension R/2 = 202 N; 60/40 imbalance between its two lips, 146 N mm | 202 / (12.6 x 5.1) + 6 x 146 / (12.6 x 5.1^2) = 3.1 + 2.7 = 5.8 | across | 9 | none (nominal; corner peak not computed) |
| outer leg | no hook load | 0 | - | - | none |
| seat front land, 1.7 x 58 flat | R = 403 N | 4.1 bearing | - | 17 | none |
| tooth root, rocked 1.9 deg | front tooth keeps band 14.09 to 15.1 (a 0.505); rear tooth 14.25 to 15.1 (a 0.425) | one tooth: 12.5 (front), 10.5 (rear) | across | 9 | 1.39x |
| land root, rocked 1.9 deg | front tooth a 0.695; rear tooth a 0.775 | one tooth: 14.7 (front), 16.4 (rear); 60/40 with 60 on the rear: 9.8 | across | 9 | 1.82x one tooth; 1.09x shared |
| grip body at local -10 (and -8.1, same section): A 316.5, z_c 16.294, I 1259.2, top 18.8 | every setting: nothing under the front of the grip, M = F (z_f - z_c) = 8756 to 10006 N mm | 1000/316.5 + M x 2.506 / 1259.2 = 20.6 to 23.1 | in-plane | 17 | 1.21x to 1.36x |
| grip body at local -12.5 (seat region): A 352.8, z_c 16.233, I 1271.8 | same | 20.6 to 23.2 | in-plane | 17 | 1.21x to 1.36x |
| grip legs bottom, local -10 | same | 3.16 - M x 5.094 / 1259.2 = -32.3 to -37.3 compression | in-plane | about half of compressive strength | flag (leg buckling not checked) |
| sled at Y 5 (inboard of the hook): A 726.7, z_c 9.755, I 5780.7, top 15.4 | M = F (z_f - z_c) | 16.3 to 17.5 | in-plane | 17 | 0 to 1.03x |
| sled at a notch: A 615.8, z_c 8.915, I 2894.6, top 13.4 | M = F (14.55 - z_c) + R (Y_seat - Y_notch), free body, no help from the frame; worst notch is the free one nearest the hook | hp 50: 15.8; hp 55: 18.0 to 18.9; hp 60: 20.8 to 22.0; hp 65: 23.5 to 25.1 | in-plane | 17 | up to 1.48x |
| sled at a notch beside a tooth | M = F (14.55 - z_c) = 5635 N mm | 1.62 + 5635 x 4.485 / 2894.6 = 10.4 | in-plane | 17 | none |

Upward pull (K-21): about the tail edge pivot (local -44.6, Z 11.2) the grip lifts when
tan(alpha) > (z_f - 11.2) / 44.6, so alpha > 17.3 deg (z_f 25.05) or 18.7 deg (26.3) with no friction. Friction 0.3
at the teeth adds 0.3 x 26.6 mm of lever: alpha > about 26 deg. v18: 21.7 to 32 deg with no friction.

## 8. Interfaces

| interface | other side | this design | status |
|---|---|---|---|
| sled length 110.0, stops on the palm wall at Y 111.787, parks 1.787 clear of the seam | frame (judged) | unchanged | ok |
| channel wall X +/-46.369 | frame | sled base +/-45.869, 0.5 per side, unchanged | ok |
| seam boss inner face X +/-47.0 | frame | sled base edge 45.869 (1.13 clear); my lip starts at the channel wall | ok |
| guide lip underside Z 9.9 | frame, mine to change | 45 deg face from (X 46.469, Z 7.7) to (41.2725, 12.8965); sled bevel parallel, 0.8 gap; frame line 111 edit in section 9 | the frame file must adopt it |
| backup stops, top Z 10.0 | frame | grip bed Z 11.2 (1.2 clear); sled end face still meets the stops | ok |
| grip deck Z 18.8, crimp top Z 28.8 | hands (fixed) | unchanged | ok |
| reach 90/85/80/75 at hp 50/55/60/65 | hands (fixed) | unchanged mapping; teeth and notches moved together | ok |
| 25 mm stop nose, base local Y -45 to +32, slots end at local Y 8 | hands | yes, my grip can carry it: my slots already end at local 8; the nose is past the sled end at every setting (sled end at local +5, 0, -5, -10), so it never sits on the rack; give its bed edges the same 0.4 relief; it rises 76.6 x sin 4.24 = 5.7 mm at the release tilt (headroom over it is the hands design's to keep) | yes |
| 88 mm crimp bar | hands | yes, if each bar end beyond the 80 mm base gets a 45 deg underside from (X +/-40, Z 18.8) to (+/-44, 22.8); it sits above the guide top Z 16.0. The base cannot widen: the guide lip inner face is at X +/-41.27 | yes, with that underside |
| rib ends at Y 55.0 flush, no fifth seat | hands | yes: rib and both rails end at 55.0 with a 1.0 mm lead-in; seats refused at hp 45 and hp 70 (measured overlap 1505 and 92 mm3) | yes |
| grip entry | frame window 56.8 mm at the palm end | the lips sit under the flanks, so the grip enters tail first at a rail end, not by a vertical drop. With the nose the grip is 77 mm long, longer than the window, so it must go in tail-down at an angle | not checked |
| win travel | hands | set by the grip's front face: 111.787 - hp - 7 with the v18 front, 79.787 - hp with the nose | hands design's call |
| release swing at hp 50 | sled centre bridge Y +/-4 | the tail top corner moves 0.56 toward the bridge at 4.24 deg against a 1.0 gap; collision-free to 7.6 deg (measured) | ok |
| player A grip | same part turned 180 deg | all features are symmetric under that turn | ok |

## 9. Checked

Each number measured once, on the mesh from the build copy, by `work/sled_grips_robust_prototype/cad/measure19.py`
(output `out19/measure19.json`, STLs `out19/grip19.stl`, `out19/sled19.stl`) and `probe19.py` for the deck change.

- Print islands, layer by layer every 0.2 mm (each region must overlap the layer below): grip none, sled none.
- Grip on sled, overlap volume: hp 50, 55, 60, 65: 0.0 mm3. hp 45: 1505 mm3. hp 70: 92 mm3 (seat refused).
- Land width across rib and rail heads: 53.6 at Z 13.9, 54.4 at 14.1, 56.2 at 14.55, 58.0 at 15.0 mm.
- Tooth Y width: 2.0 at Z 14.5 and 15.05; 2.39 at Z 15.3 (root fill).
- Tooth-to-land gap at hp 50, Z 14.5: 0.35 both faces, at X 0 (rib) and X 28 (rail head).
- Hook catch gap (vertical, lip top to flank) at both lips: 1.375 at local Y -44.8, 1.28 at -41.0, 1.185 at -37.2.
- Release: tilt for every tooth tip to clear the land tops by 0.3 mm = 4.24 deg; lip rise at Y -37 then 0.56 mm.
- Collision-free tilt about the tail edge: 7.63 deg at hp 50, 9.39 deg at hp 65.
- Grip-to-deck gap at hp 50: 0.8 at Y 54.9 (lowered deck), 0.2 at Y 37; drop of the base at the sled end for a
  1.91 deg rock = 0.56.
- Sections (A mm2, z_c, I mm4, top Z): sled Y 5: 726.7, 9.755, 5780.7, 15.4. Sled notch Y 29.5: 615.8, 8.915,
  2894.6, 13.4. Grip local -10 and -8.1: 316.5, 16.294, 1259.2, 18.8. Grip local -12.5: 352.8, 16.233, 1271.8.
- Volumes: grip 28.24 cm3, sled 79.51 cm3.

Build edits, to reproduce in a fresh copy of v18 `cad/build.py`:
1. Line 111: replace the flat lip with
   `lip=prism_y([(upper,7.8+(lower-upper)),(lower+0.1,7.7),(lower+0.1,P['guide_top_z_mm']),(upper,P['guide_top_z_mm'])],-guide_end,guide_end)`
2. Replace `sled()` and `cartridge()` (v18 lines 172 to 201) with the block below. The v18 helpers
   `hook_female_profile`, `index_teeth`, `tail_recess`, `index_notches`, `male_rail_profile` (lines 142 to 167) are
   then unused.
3. Not updated: `main()`'s sweeps, release check and asserts (v18 lines 400 to 499 and 630 to 639) still describe
   v18 and will fail; I measured with `measure19.py` instead.
4. After the measuring run I trimmed the leg corner fills to the grip outline (`ch^env`, removes a 0.1 mm stub
   past the tail face). No measured number depends on it.

```python
# ---- v19 sled_grips robust prototype: rack on rib + rail heads, seat on land tops, 45 degree rails ----
G19=dict(rail_x=28.0,neck=4.0,head=7.0,neck_top_z=12.0,flank_top_z=15.0,rack_top_z=15.4,rack_y0=4.0,rack_y1=55.0,
         rib_half=15.0,notch_y=[29.5,34.5,39.5,44.5,49.5],notch_half=1.35,notch_floor_z=13.4,notch_half_x=37.0,
         land_top_ch=0.3,land_root_ch=0.5,lead_in=1.0,
         teeth_y=[-15.5,-20.5],tooth_half=1.0,tooth_tip_z=14.0,tooth_root_ch=0.3,
         seat_y0=-24.15,seat_y1=-11.85,roof_z=16.0,hook_roof_z=15.8,hook_y0=-45.0,hook_y1=-37.0,
         hook_gap0=1.4,hook_gap1=1.2,lip_tip=5.0,groove=7.4,channel=15.5,bed=11.2,top=18.8,relief=0.4,finger_ch=1.0)

def rail_profile19(x):
    """45 degree flank on the inner side only (the inner-leg lip hooks it); outer side solid and vertical."""
    g=G19;n,h=g['neck'],g['head'];s=1 if x>0 else -1
    pts=[(-n,10.0),(h,10.0),(h,g['rack_top_z']),(-h,g['rack_top_z']),(-h,g['flank_top_z']),(-n,g['neck_top_z'])]
    return [(x+s*u,z) for u,z in pts]

def notch19(y):
    """One rack notch across the rib and both rail heads, with land-top and land-root chamfers."""
    g=G19;w=g['notch_half'];f=g['notch_floor_z'];t=g['rack_top_z'];a=g['land_top_ch'];r=g['land_root_ch']
    prof=[(y-w+r,f),(y+w-r,f),(y+w,f+r),(y+w,t-a),(y+w+a,t),(y+w+a,t+0.5),(y-w-a,t+0.5),(y-w-a,t),(y-w,t-a),(y-w,f+r)]
    return prism_x(prof,-g['notch_half_x'],g['notch_half_x'])

def rib_profile19():
    """Rib with 45 degree flanks under its top edges, so the inner legs can hook it too."""
    return [(-12,10.0),(12,10.0),(12,12.0),(15,15.0),(15,15.4),(-15,15.4),(-15,15.0),(-12,12.0)]

def lip19(xc,s,gap,y0,y1,tip,k,wall):
    """Solid tail-hook lip under a 45 degree flank z = u + k (u measured from xc, side s)."""
    b=G19['bed'];zt=tip+k-gap;zb=min(b+G19['relief'],zt);w=wall+0.1
    pts=[(tip+(zb-b),b),(w,b),(w,w+k-gap),(tip,zt)]+([(tip,zb)] if zt>zb+1e-6 else [])
    return prism_y([(xc+s*u,z) for u,z in pts],y0,y1)

def lip_hull19(xc,s,tip,k,wall):
    g=G19
    return Manifold.batch_hull([lip19(xc,s,g['hook_gap0'],g['hook_y0']-0.01,g['hook_y0'],tip,k,wall),
                                lip19(xc,s,g['hook_gap1'],g['hook_y1'],g['hook_y1']+0.01,tip,k,wall)])

def inner_leg_lips19():
    """Lips on both faces of each inner leg only: under the rail's inner flank and under the rib flank."""
    g=G19;out=[]
    for x0 in (-g['rail_x'],g['rail_x']):
        sx=1 if x0>0 else -1
        out.append(lip_hull19(x0,-sx,g['lip_tip'],g['neck_top_z']-g['neck'],g['groove']))
        out.append(lip_hull19(0.0,sx,13.0,0.0,g['channel']))
    return out

def leg_corner_chamfers19():
    """0.4 x 45 degree fills in the four re-entrant roof corners of the inner legs, over the hook zone."""
    g=G19;c=0.4;out=[]
    for sx in (-1,1):
        for xw,z,y0,y1 in ((g['channel'],g['roof_z'],-45.1,-30.0),
                           (g['rail_x']-g['groove'],g['hook_roof_z'],-45.1,-37.0),
                           (g['rail_x']-g['groove'],g['roof_z'],-37.0,-30.0)):
            d=1 if xw<20 else -1
            prof=[(xw+0.01*d,z+0.01),(xw-d*c,z+0.01),(xw+0.01*d,z-c)]
            out.append(prism_y([(sx*x,zz) for x,zz in prof],y0,y1))
    return out

def flared_cut(x0,x1,y0,y1,z1):
    """Cut up from the bed with a 0.4 x 45 degree relief on its two long bed edges."""
    g=G19;b=g['bed'];e=g['relief']
    flare=Manifold.batch_hull([box(x0-e,x1+e,y0,y1,b-1,b),box(x0,x1,y0,y1,b-1,b+e)])
    return flare+box(x0,x1,y0,y1,b-1,z1)

def sled():
    g=G19;L=P['sled_length_mm']
    body=Manifold.batch_hull([rr(91.738,L,3,5.4,7.5),rr(84.738,L,3,10.99,11.0)])
    for sign in (-1,1):body-=end(box(-40.4,40.4,38.0,L/2+0.1,10.4,11.01),sign)
    bits=[body]
    for sign in (-1,1):
        for x in (-g['rail_x'],g['rail_x']):bits.append(end(prism_y(rail_profile19(x),g['rack_y0'],g['rack_y1']),sign))
        bits.append(end(prism_y(rib_profile19(),g['rack_y0'],g['rack_y1']),sign))
    bits.append(box(-40.7725,40.7725,-4,4,10.8,18.8))
    bits.append(box(-18,18,-.6,.6,18.8,19.2))
    m=union_all(bits)
    y1=g['rack_y1'];li=g['lead_in'];t=g['rack_top_z']
    lead=Manifold.batch_hull([box(-38,38,y1-li-0.01,y1+0.01,t,t+0.01),box(-38,38,y1,y1+0.01,t-li-0.01,t+0.01)])
    for sign in (-1,1):
        for y in g['notch_y']:m-=end(notch19(y),sign)
        m-=end(lead,sign)
    return m

def cartridge():
    g=G19;b=g['bed'];t=g['top'];e=g['relief']
    m=Manifold.batch_hull([rr(80-2*e,P['hold_base_length_mm']-2*e,2-e,b,b+0.01,y=-19),
                           rr(80,P['hold_base_length_mm'],2,b+e,t,y=-19)])
    env=m
    for x0 in (-g['rail_x'],g['rail_x']):
        m-=flared_cut(x0-g['groove'],x0+g['groove'],g['hook_y1'],8,g['roof_z'])
        m-=box(x0-g['groove'],x0+g['groove'],g['hook_y0']-1,g['hook_y1']+0.01,b-1,g['hook_roof_z'])
    m-=flared_cut(-g['channel'],g['channel'],g['hook_y0']-1,8,g['roof_z'])
    m+=box(-35.4,35.4,g['seat_y0'],g['seat_y1'],g['rack_top_z'],g['roof_z']+0.1)
    for lip in inner_leg_lips19():m+=lip^env
    for ch in leg_corner_chamfers19():m+=ch^env
    for y in g['teeth_y']:
        h=g['tooth_half'];c=g['tooth_root_ch'];z=g['rack_top_z']
        m+=box(-35.4,35.4,y-h,y+h,g['tooth_tip_z'],z+0.05)
        m+=prism_x([(y-h-c,z+0.01),(y+h+c,z+0.01),(y+h,z-c),(y-h,z-c)],-35.4,35.4)
    profile=fillet_pts([(-7,18.5),(7,18.5),(7,28.8),(-7,28.8)],[.5,.5,2,2],n=12)
    m+=prism_x(profile,-39,39)
    f=g['finger_ch'];m+=prism_x([(-7-f,t-0.01),(-6.99,t-0.01),(-6.99,t+f)],-39,39)
    return m
```

## 10. Not checked

- No slicing, no print, no load test. All stresses are hand formulas on measured sections.
- Sag of the 31 mm tooth bridges against the 0.45 mm tip clearance.
- Peak stresses (Kt) at the 0.4 fills, the rail foot and the lip-to-wall corner (the last two are still sharp).
- Buckling of the grip legs at -32 to -37 MPa.
- How much of the grip couple the frame carries through the sled (lift against the 0.8 lip gap, floor support):
  the K-18 notch numbers are the free-body worst case.
- No as-printed simulation: I used the panel's loss rules (0.2 to 0.3 per face; 2.83 g_w + 0.05 for facing 45 deg
  faces; 0.15 first-layer foot).
- Load sharing between the two teeth (60/40 assumed) and the friction value (0.3) in the upward-pull threshold.
- `main()` sweeps and asserts in build.py (still v18).
- The hands design's nose and 88 mm bar are not built into my grip; the entry of a 77 mm grip through the frame
  window.
- Drop, creep, heat and fatigue.

## 11. Changed approved features and decisions

### Changed approved features

| old | new | why | cluster |
|---|---|---|---|
| two unequal teeth (2.0 and 1.0 deep) at local -20 and -30 in rib-only notches at Y 20 to 45 | two equal teeth at -15.5 and -20.5 in notches across rib and both rail heads at Y 29.5 to 49.5 | bearing width 30 to 56 mm; equal teeth share | K-11, K-12 |
| 36 deg dovetail rails at X +/-29, flanks both sides | X +/-28, 45 deg flank on the inner side only, outer side vertical | printable flank; solid side adds section | K-26, K-18 |
| plain rib | rib with 45 deg flanks (neck +/-12) | the inner legs hook it | K-14 |
| tail hook: four first-layer wedge lips, both sides of each rail | four solid lips on the two inner legs (rail inner flank and rib flank) | opposing pushes, no leg bending; outer legs unloaded | K-14 |
| grip sits on tooth 1 tip and floats over the deck | grip seats on three land tops (roof Z 15.4) | defined seat, rock pivots at the rack | K-15, K-16 |
| tail recesses in the deck | removed; release pivots on the tail edge | K-28 slot gone | K-28 |
| flat guide lip underside Z 9.9 (frame) | 45 deg underside, 0.8 mm gap | prints unsupported | K-13 |
| flat sled flange top Z 9.4 | 45 deg bevel up to the deck | parallel to the lip | K-13 |
| flat deck Z 11.0 | Z 10.4 at abs(Y) 38 to 55 under the grip | the grip never lands on the sled end | K-16 |

### Needs the user's decision

1. Upward pull (K-21). (A, default) No rake: release is a plain lift; a pull angled more than about 17 to 19 deg
   above level (no friction; about 26 deg with friction) can lift the grip out, so players keep the forearm level.
   (B) 10 deg rake on the loaded tooth and land faces, 14 deg draft on the other faces: the grip cannot lift while
   pulled, release needs easing it back first, but index stress rises about 40 % (already over target) and a tight
   print can jam.
2. Grip body and sled at 1000 N (K-17, K-18). (A, default) Keep the fixed heights and settle it by the pull test at
   hp 65, the worst setting for both. (B) Make the grip 1.2 mm deeper (bed Z 10.0, deck under it Z 9.8): grip body
   about 16.4 to 18.2 MPa by hand calculation. It moves the nose and the frame stop clearance and does not help the
   sled notch. Not modelled.

## 12. Risks and first-print tests

1. Index, highest risk: if one tooth takes the whole pull on a rocked grip, the land root reaches 16.4 MPa across
   layers at 1000 N (PETG about 18). Test: print one grip and one sled, seat at hp 65, ink the land faces, pull with
   a crane scale in 100 N steps to 1000 N. Look for contact marks on both teeth and for whitening at land and tooth
   roots.
2. Grip body top behind the crimp, 20.6 to 23.1 MPa in-plane: watch the deck top at local Y -8 to -12.
3. Sled at the free notch nearest the hook (hp 65: notch Y 29.5), up to 25 MPa if the frame takes none of the
   couple: watch that notch floor.
4. Do not proof to 2000 N at hp 60 or 65: the predicted stresses there exceed PETG strength.
5. Fit: the grip drops into all four settings, refuses hp 45 and 70, sits flat, slides on the rails without binding.
6. Release: lift the front about 3.5 mm at the bar and slide. On a poor print the tight spot is the lip front end
   (0.71 mm printed gap against 0.56 needed).
7. Angle pull at 300 N at 10, 15 and 20 deg above level to find where the grip starts to lift.
8. Bridges: the tooth tips must stay at least 0.2 mm above the notch floor fills after printing.
