# frame_seam, angle ROBUST PROTOTYPE: side-shift hook seam

Designer label `frame_seam_robust_prototype`. Clusters K-01 to K-09. Build copy, scripts and logs:
`v19\review\panel\work\frame_seam_robust_prototype\` (not kept; the build edit and the measurement scripts are in
section 9). This run finished an earlier run that was cut off (ADDENDUM section 3). Its concept is kept. This run
thickened the hook neck (10 to 12 mm) and the click finger (2.0 to 2.4 mm), added two R 0.5 fillets and the channel
lead-ins, answered how the sideways slide and the parked sled coexist (section 3), and measured what section 9 lists.

## 1. Concept

- v18's drop-in dovetail teeth go. Each half gets one L-shaped **hook** (on its -X boss) and one **pocket** (in its +X
  boss); half B is half A turned 180 degrees about Z, so **both halves are one print file printed twice**.
- Join: park the bare sled wholly in one half; bring the other half up **7 mm to the side** (set down, or pushed along
  the table) so each hook stands in the other half's open bay; **slide it 7 mm sideways** to a hard stop and a click.
  Part: the reverse. No force fit anywhere on the path.
- Locked, it holds without the sled: square shoulders take tension, a 45 degree ridge in a groove takes vertical shear
  both ways, the lands take compression, a stop and a spring click (and the sled, when across) fix the slide.
- Bosses move clear of the channel (X 47.0 to 83.0, \|Y\| <= 24); floor, walls and lips stand 0.3 mm back so only the
  lands touch; park clearance 1.787 mm; brim ears, relieved bed edges, square bottom edges at the thumb tips.
- Unchanged: sled, grips, channel, lips, palm, crimp, reach settings, flat print. Cost: both grips come off to open (v18: one).

## 2. Parameters

`build.py:<line>` refers to v18's `build.py`. New parameters are listed with v18 "none". u = distance outboard of a
pocket boss's inner face, d = depth into the pocket half from the seam plane (see section 3).

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| backup_stop_clearance_mm (build.py:17) | 0.5 | 2.0 | parked sled clears the seam plane by 1.787 mm instead of 0.287; backup stop face then flush with the palm wall (Y 111.787) | K-04 |
| build.py:512 typed `0.5` in the backup-stop check | 0.5 | `P['backup_stop_clearance_mm']` | the check followed the old typed value | K-04 |
| sled_park_margin_min_mm | none | 1.5 | asserted in `main()`: stop_inner_y_mm - sled_length_mm >= 1.5 | K-04 |
| seam_boss_x_mm (build.py:59) | [46.0, 70.0] | [47.0, 83.0] | inner face 0.631 mm outside the channel wall (X 46.369); outer part carries bay, outer prong and the 12 mm neck | K-02, K-06 |
| seam_boss_half_y_mm (build.py:59) | 18.0 | 24.0 | room for hook head, cavity, finger and slot behind it | K-01, K-03 |
| seam_boss_top_z_mm | 19.0 | 19.0 | unchanged | |
| seam_boss_min_gap_to_channel_mm | none | 0.5 | asserted: boss inner face at least 0.5 mm outside the channel wall | K-02 |
| seam_tooth_centres_x_mm, seam_tooth_neck_half_mm, seam_tooth_head_half_mm, seam_tooth_reach_mm, seam_fit_mm (build.py:62-63) | 58 / 4 / 8 / 6 / 0.2 | removed | teeth replaced by hooks | K-01 |
| seam_relief_mm | none | 0.3 | floor, guide walls and lips of each half stand back 0.3 mm from Y = 0 (for \|X\| < 47): only the boss lands touch | K-01, K-05 |
| seam_shift_mm | none | 7.0 | sideways slide from entry to locked | K-01 |
| seam_hook_wall_u_mm | none | 5.5 | solid inboard wall of the pocket boss (X 47.0 to 52.5); with the lip and floor beside it, it carries the hook load back into the half | K-06 |
| seam_hook_stop_gap_mm | none | 0.2 | hook head end to that wall with the channels lined up: the hard stop | K-01 |
| seam_hook_overhang_mm | none | 6.0 | head overhang inboard of the neck: the shoulder | K-01, K-07 |
| seam_hook_neck_mm | none | 12.0 | neck width in X (earlier run: 10.0; at 12 the neck is at 12.6 MPa at 1000 N and 14.8 MPa at the 1170 N hand-held worst case, measured section) | K-07 |
| seam_hook_neck_len_mm, seam_hook_head_len_mm | none | 8.0, 8.0 | neck d 0 to 8, head d 8 to 16 | K-01 |
| seam_hook_root_radius_mm | none | 1.5 | fillet at the neck's inboard root (tension side) | K-07 |
| seam_hook_corner_radius_mm | none | 0.5 | fillets at the two re-entrant corners on tension sides: hook neck-to-shoulder, cavity corner at the block root (new in this run) | K-06, K-07 |
| seam_play_y_mm | none | 0.7 | shoulder gap with the lands touching: survives 0.15 mm wall growth per face (0.1 mm left) | K-01 |
| seam_side_fit_mm, seam_back_fit_mm | none | 0.5, 0.5 | neck to bay side, head back to bay back | K-01 |
| seam_key_z_mm, seam_key_depth_mm, seam_key_tip_mm | none | [7.0, 12.0], 2.0, 1.0 | 45 degree ridge on each hook shoulder: root Z 7 to 12, 2 mm deep, 1 mm flat tip | K-03, K-08 |
| seam_key_fit_z_mm, seam_key_floor_fit_mm | none | 0.6, 0.3 | groove flank clearance in Z with the shoulders touching; ridge tip to groove floor | K-03, K-05 |
| seam_finger_thick_mm | none | 2.4 | click finger (earlier run: 2.0; 2.4 gives a firmer click: 13.35 N/mm, 16.3 MPa at its largest deflection) | K-03 |
| seam_finger_slot_mm, seam_finger_tip_gap_mm | none | 2.0, 0.8 | slot behind the finger; gap at its free tip | K-03 |
| seam_bump_height_mm, seam_bump_u_mm, seam_notch_fit_mm | none | 1.5, [8.2, 9.7, 10.3, 12.9], 0.25 | click bump: 45 degree holding flank inboard, 30 degree lead flank outboard; notch in the hook = bump + 0.25 | K-03 |
| seam_bed_relief_mm, seam_lead_in_mm | none | 0.6, 1.0 | stepped 45 degree reliefs on hook and pocket: 0.6 mm at the bed (3 layers), 1.0 mm lead-in at the top (5 layers) | K-01, K-05 |
| seam_land_bed_relief_mm, seam_land_top_chamfer_mm, seam_land_corner_chamfer_mm | none | 0.7, 0.9, 1.0 | 45 degree chamfers on the land's bed edge and top edge, outer plan corner (set 0.1 mm off the layer grid on purpose; slice as 0.6 and 0.8) | K-01, K-05 |
| seam_channel_lead_in_mm | none | 0.5 | 45 degree plan chamfer on the guide-wall face (Z 5 to 9.9) and lip edge (Z 9.9 to 16) at each channel seam end (new in this run) | K-02, K-03 |
| seam_ear_radius_mm, seam_ear_height_mm | none | 7.0, 0.2 | four one-layer brim ears per half, print mesh only | K-05 |
| build.py:127 thumb wall `rounded_block(55,117,123,133,0,14,1.5,32)` | round bottom edge | `rounded_block(55,117,123,133,-1.5,14,1.5,32)^box(50,120,118,138,0,20)` | square bottom edge: full 10 mm first layer, flat thumb face from Z 0 | K-09, K-05 |
| build.py:129 brace, build.py:131 root block | round bottom edges (r 2) | built from Z -2, trimmed at Z 0 | square bottom edges | K-09, K-05 |

## 3. New and changed features

Frame of reference: everything is modelled once on **half A's +X boss (the pocket)**, with u = X - 47.0 and
d = -Y. The solid built there in the locked position is half B's hook. Half A's own hook is that solid turned 180
degrees about Z (it stands on half A's -X boss and reaches into half B's -X pocket). **Half B = half A turned 180
degrees about Z.** Coordinates below are assembly coordinates for half A's +X pocket, locked, lands touching.

**Seam bosses** (both halves, both sides): X +/-47.0 to +/-83.0, \|Y\| <= 24 (each half owns 24 mm), Z 0 to 19, plan
corner radius 2 as v18. The pocket boss is half A's +X and half B's -X; the hook boss is half A's -X and half B's +X.

**Pocket (cut from half A's +X boss, full height Z -1 to 20):**
- Bay: X 58.2 to 78.2, from the seam face to Y -16.5. Open at the seam face, the top and the bed.
- Cavity behind the shoulder block: X 52.5 to 58.3, Y -7.3 to -16.5.
- Shoulder block (what stays): X 52.5 to 58.2, Y 0 to -7.3, joined to the inboard wall X 47.0 to 52.5 (which is
  backed by the guide wall from X 46.369 and by the floor). 0.7 mm 45 degree lead chamfer on its outboard back corner
  (X 58.2, Y -7.3); 2.0 mm 45 degree chamfer at its outboard seam corner (triangle X 55.2 Y +1, X 58.25 Y +1, X 58.25
  Y -2.05) to nest the hook's root fillet; R 0.5 fillet left in the cavity corner at X 52.5, Y -7.3.
- Groove in the block's back face (Y -7.3), running X 52.5 to 58.7 (closed at the wall, open into the bay):
  Z 6.4 to 12.6 at Y -7.3, flanks at 45 degrees, floor Z 8.7 to 10.3 at Y -5.0.
- Click finger = the back wall of bay and cavity: Y -16.5 to -18.9 (2.4 thick), free tip at X 53.3, root at the
  outer prong (X 78.2). Slot behind it Y -18.9 to -20.9 from X 52.5 to 77.2 with a R 1.0 round end (to X 78.2);
  tip gap X 52.5 to 53.3, Y -16.0 to -20.9. Bump on its front face (plain prism Z 0 to 17.8): footprint X 55.2 to
  59.9; peak Y -15.0 between X 56.7 and 57.3; 45 degree flank inboard (X 55.2 to 56.7), 30 degree flank outboard
  (X 57.3 to 59.9).
- Outer prong X 78.2 to 83.0 (4.8 mm), its seam face is part of the land.
- Behind the slot, Y -20.9 to -24, the boss is solid (3.1 mm strip joining wall, prong and finger root).
- Every cut outline is grown 0.6 / 0.4 / 0.2 mm on layers 1 to 3 and 0.2 to 1.0 mm on the top five layers
  (`_relieved_prism`, grow +1), so the pocket is relieved at the bed and funnels at the top.

**Hook (half B's, standing in half A's +X pocket; the same solid turned 180 degrees is half A's hook):**
- Neck X 58.7 to 70.7 (12 wide), from Y +2 (rooted 2 mm into its own boss) to Y -8.2.
- Head X 52.7 to 70.7, Y -8.0 to -16.0. Its inboard part (X 52.7 to 58.7) is the shoulder that hooks behind the block.
- R 1.5 root fillet on the neck's inboard side at the seam plane; R 0.5 fillet in the neck-to-shoulder corner
  (X 58.7, Y -8.0); chamfers 0.6 mm (head inboard shoulder corner), 0.8 mm (head inboard back corner, rides onto
  the bump), 1.0 mm (head outboard back corner); click notch = bump outline grown 0.25 mm, cut into the head's back face.
- Ridge on the shoulder face (Y -8.0, sticking out to Y -6.0): Z 7.0 to 12.0 at the root, 45 degree flanks, tip Z
  9.0 to 10.0; full section from X 53.9 to 59.0 (runs into the neck), leading end tapered to a 0.6 mm nose from
  X 53.9 to 53.3.
- Outline shrunk 0.6 / 0.4 / 0.2 mm on layers 1 to 3 and 0.2 to 1.0 mm on the top five layers (grow -1).

**Lands (both bosses, both halves):** the boss seam faces at Y = 0 where nothing is cut: inboard land X 47 to about
55 (wall and block, up to the 2 mm mouth chamfer), outer land X 78.2 to 82.0 on the pocket boss; the hook boss's
seam face around the neck. 0.7 mm 45 degree chamfer on the bed edge, 0.9 mm on the top edge, 1.0 mm on the outer
plan corner (X 83, Y 0).

**Seam relief:** half A loses `box(-47, 47, -0.3, 1, -1, 35)`: floor, guide walls and lips end at Y -0.3 (half B
at +0.3), a 0.6 mm gap that never carries load.

**Channel lead-ins (new):** at each channel seam end of each half (Y -/+0.3), 0.5 mm 45 degree plan chamfers on the
vertical inner edges: guide-wall face X +/-46.369, Z 5.0 to 9.9; lip edge X +/-41.2725, Z 9.8 to 16.1.

**Park clearance:** backup stop face at Y +/-111.787 (stop_inner_y_mm), flush with the palm inner wall; the bare
sled parks at +/-56.787 with its near end 1.787 mm short of the seam plane.

**Sideways slide and the parked sled: how they coexist.** The 7 mm slide is only ever made with the bare sled parked
wholly inside the half that stays put (half B in the steps), and it needs no side clearance from the sled at all:
- In Y they never meet. The parked sled's near end is 1.787 mm short of the seam plane. Everything of the moving half
  lies at Y <= 0 (its channel floor, guide walls and lips end at Y -0.3, its boss lands at Y 0) except its own hook,
  which reaches to Y +16 but stands at \|X\| >= 52.7 (locked) to 59.7 (entry), far outboard of the sled (\|X\| <= 45.869)
  and of the channel wall (46.369). The gap between the parked sled and the moving half's channel is 2.087 mm in Y.
- So the channels do not have to line up while the halves slide. The 0.5 mm side clearance only matters afterwards,
  when the channels are lined up and the sled is pushed across the seam (0.501 mm each way, measured).
- Once centred, the sled lies in both channels: the halves cannot slide back further than the sled's side play
  allows. Whenever the sled is not across (parked, or at a win stop), the click holds the sideways position.
- A grip left on breaks this. The seam-side grip reaches past the seam into the moving half's path at settings 55 to
  65 (blocked from 1.5 mm of slide; clear at 50). The parking-side grip stops the sled on its win stop, 2.0 mm short
  of park, which leaves 0.213 mm or more of sled across the seam (calculated). So both grips come off first.
- Measured on the meshes (section 9): 0.0 mm3 overlap at every sample of the slide (29 samples, bare sled parked in
  half B), of lowering and of closing along the table at the entry offset, and of the sled's sweep from park to centre
  with half A anywhere in its locked play; the centred sled blocks the slide back (256.6 mm3 at a 2 mm shift).

**Brim ears (print mesh only, `print_copy` kind 'frame_a' / 'frame_b'):** four discs per half, 14 mm diameter,
0.2 mm thick, centred at X +/-113, Y -/+128 (thumb-wall tips) and X +/-86, Y -/+9 (outer face of each seam boss,
3 mm outboard). Trim after printing; none touches a mating face, and the seam-boss ears stop 0.2 mm short of the
bay's relieved first layer (X 78.8).

**Thumb wall, brace, root block:** bottom edges square (built from Z -radius, trimmed at Z 0); every other edge keeps
its round.

## 4. Clusters

| K-id | severity | resolved | how, in one line | depends on an in-doubt claim |
|---|---|---|---|---|
| K-01 | critical | yes | teeth replaced by a side-shift hook: 0.5 to 1.5 mm all round at entry, 0.7 mm shoulder and 0.5 mm back gap while sliding, relieved bed edges, only the lands touch; nothing is pressed or filed | no |
| K-02 | critical | yes | boss inner face X 47.0, 0.631 mm outside the channel wall; sled side play 0.501 mm each way at the seam (measured) | no |
| K-03 | major | yes | hooks (Y) and ridges (Z) hold the halves without the sled, at every win stop and with a grip off; the click finger holds the sideways position when the sled does not | no |
| K-04 | major | yes | backup_stop_clearance_mm 2.0: park clearance 1.787 mm, asserted >= 1.5 | no |
| K-05 | major | partly | brim ears at four corners per half, square bottom edges, chamfered seam corners; the ridge still enters its groove with up to 0.59 mm of vertical offset between the halves at the worst as-printed growth (calculated), so a seam end lifted by about 0.5 mm still assembles; only a print settles warp and shrink | K-05 (skeptic: overstated, major); ears and square edges cost nothing and stay if it is refuted |
| K-06 | minor | yes | square shoulders give no spreading force; block root 10.6 MPa and inboard wall 14.4 MPa at 1000 N tension (the wall counting the lip and floor joined to it; 30.6 for the wall alone, a bound); the outer prong carries no hook load | K-07 (confirmed): sized for 1000 N tension anyway, so no change either way |
| K-07 | minor | yes | lands carry compression (table play); hook shoulders carry tension, sized for 1000 N (the hand-held envelope); v18's 6.6 MPa row replaced by section 7 | K-07 (confirmed by both skeptics) |
| K-08 | minor | partly | vertical shear is now limited by the seam itself, 0.61 mm with the shoulders touching and 1.30 with the lands touching (measured; about 0.5 and 0.6 to 1.1 as printed, calculated), and still by the sled when it is centred; hinge when carried by one end 2.3 degrees in CAD from the 0.7 mm slack (0.3 to 1.6 as printed, calculated), which the centred sled still limits as in v18 (0.70, not re-measured) | no |
| K-09 | minor | yes | square bottom edges on thumb wall, brace and root block (the thumb face then starts at Z 0: see section 11a) | no |

## 5. Printing

Both halves are one print file printed twice (half B is half A turned 180 degrees about Z).

- Orientation: flat, underside on the bed, as v18. Bed contact is the whole underside (floor, palm block, bosses,
  thumb walls, braces, root blocks, hook): 19 001.5 mm2 measured.
- Supports: none. New overhangs: the ridge's lower flank and the groove's upper flank, 45 degrees; the stepped bed
  reliefs (0.2 mm step per 0.2 mm layer, 45 degrees on average); the land bed chamfer, 45 degrees. All seam walls
  are vertical. Measured on the print mesh: no sloped downward face shallower than 44 degrees (0.0 mm2). Flat
  downward faces off the bed: v18's guide-lip underside at Z 9.9 (1136.4 mm2, sled_grips area, K-13, unchanged), the
  0.2 mm treads of the stepped reliefs (23.3 and 23.0 mm2 at Z 0.4 and 0.6; Z 0.2 likewise), and a 0.1 mm2 sliver at
  Z 12.6 where the groove's top meets the cavity-corner fillet.
- Longest bridge: none added.
- Bed-side mating edges and their relief: hook outline 0.6 mm stepped (layers 1 to 3); pocket outline (bay, cavity,
  block, mouth chamfer) 0.6 mm stepped; lands 0.7 mm x 45 degrees; the bump is unrelieved but sits in a notch whose
  bed edge is relieved 0.6 mm. The verified design value for the residual first-layer foot is 0.15 mm per face
  (ADDENDUM 2): every relief exceeds it.
- Brim ears: four modelled ears per half (section 3); no full brim (it would cross the seam faces and the hook).
- Bed fit, measured on the exported print mesh with ears: 240.0 x 151.0 x 33.8 mm. Centred on 256 x 256 it leaves
  8.0 mm (X) and 52.5 mm (Y) to each edge. The P1S / X1C 18 x 28 mm front-left exclusion is clear either way round:
  the part's box starts 52.5 mm from the bed edge on one axis. Without ears 234 x 149 mm.
- Slicer: Generic PETG, 0.2 mm layers, first-layer compensation as the machine profile sets it (A1 0.075, P1S / X1C
  0.15). No slicer run was made for this proposal.

## 6. Hand steps

Directions are as seen by a person standing at half A's palm end (player A's seat, looking along +Y): right = +X.

Assemble (from: two halves, bare sled, two grips):
1. Put half B on the table. Slide the bare sled (no grips) into half B's channel from its seam end, under the guide
   lips, and push it until it stops against half B's backup stop. It now lies wholly inside half B, its near end
   1.8 mm short of the seam face.
2. Put half A on the table seam to seam with half B but **7 mm to the left** of line (the guide walls visibly
   offset by 7 mm). Push the halves together along the table until the seam faces meet; each hook enters the other
   half's open bay. (Lowering half A from above at the same offset works as well.)
3. Keeping the seam faces together, **slide half A 7 mm to the right** until it stops. It runs free for the first
   1.5 mm, drags while the hook rides over the click bump, and clicks just before the stop. The guide walls now line up.
4. Push the sled to the middle; it crosses the seam. Drop each grip in at its palm end and set its reach.

Take apart:
1. Take **both** grips off (a grip left on the sled reaches past the seam into the other half at settings 55 to 65
   and blocks the slide; the parking-side grip stops the sled short of park: section 3).
2. Push the bare sled all the way into one half (it stops against that half's backup stop).
3. Hold each half by its palm block and slide half A 7 mm to the left, past the click, until it stops.
4. Pull the halves apart along the table (or lift half A straight up). Slide the sled out of its half's seam end.

What holds the halves together between those two moments:
- In play on a table: the lands carry the compression (the seam is in compression equal to the weaker pull, K-07);
  the hooks take over if a half is lifted or the device is hand-held; the ridges hold vertical shear; the centred
  sled blocks the sideways slide (it cannot shift more than about 1 mm) and the click backs it up.
- Carried by one end: hooks and ridges hold the hanging half along Y and Z; it hinges at most 2.3 degrees in CAD
  until the shoulders bite (less with the sled centred, as in v18); nothing depends on the sled.
- At a win stop, including reach 90 (0.213 mm of sled left across the seam, which no longer blocks the slide): hooks
  and ridges hold; the click holds the sideways position; while the loser still pulls, the compression across the
  lands adds friction.
- With a grip off: the bare sled may roll to an end and park; hooks and ridges still hold; only the click holds the
  sideways position (15 to 50 N for the pair in CAD, 25 to 50 N as printed, calculated, section 7).

## 7. Stresses

PETG targets at 1000 N: 17 MPa in-plane, 9 MPa across layers. Print flat, so XY is the layer plane. Load cases:
T = seam tension 1000 N (hand-held or lifted while squeezing; K-07's skeptic gives 390 to 710 N with the load at
Z 24 to 28 and 1170 N with the palm on the crest), 500 N per hook; C = seam compression 1000 N (table play);
V = vertical shear 300 N between the halves (a design value: a winner lifting a half against the other palm),
150 N per ridge; F = click finger at its largest deflection. **Section properties are measured** on plane sections
of the build solids (`check_sections.py`, section 9); contact areas are measured by overlap (`check_seam.py`); the
loads, lever arms and formulas are hand calculations. Lever arms use the middle of the shoulder bearing band,
u 8.4 (X 55.4), from the band u 6.3 to 10.6 left between the chamfers and fillets of section 3.

| section (measured) | load case | stress at 1000 N, MPa | in-plane or across layers | target | miss |
|---|---|---|---|---|---|
| hook neck, plane Y +4 (d 4): X 58.7 to 70.7 by Z 0 to 19 less reliefs; A 226.3 mm2, S 447.0 mm3, centroid u 17.7 | T: N = 500 N, M = 500 x (17.7 - 8.4) = 4650 N mm | 500/226.3 + 4650/447.0 = 2.2 + 10.4 = **12.6** (14.8 at 1170 N) | in-plane | 17 | none |
| hook shoulder bearing: 96.9 mm2 for both hooks (overlap at a 0.02 mm push) | T | 1000/96.9 = **10.3** | in-plane | 17 | none |
| hook overhang root, plane u 11.69 on the hook: d 7.99 to 15.51 (at the notch) by Z 0 to 19; A 141.3, I 655.5, shoulder face 3.754 from the centroid | T: M = 500 x (11.7 - 8.4) = 1650 N mm, V = 500 N | 1650 x 3.754/655.5 = **9.5**; mean shear 500/141.3 = 3.5 | in-plane | 17 | none |
| shoulder block root, plane u 5.51: d 0 to 7.31, groove taken out; A 128.6, I 528.5, S 137.4 | T: M = 500 x (8.4 - 5.5) = 1450 N mm, V = 500 N | 1450/137.4 = **10.6**; mean shear 500/128.6 = 3.9 | in-plane | 17 | none |
| inboard wall beside the cavity, plane Y -12, X 41.27 to 52.5 (boss wall, guide wall, lip, floor under the lip): A 170.3, centroid X 47.59, I 1668.3, outboard fibre 4.91 from the centroid | T: N = 500 N at X 55.4, M = 500 x 7.81 = 3906 N mm | 500/170.3 + 3906 x 4.91/1668.3 = 2.9 + 11.5 = **14.4**. Counting the floor to X 34.5 (A 204.2, I 4455.7): 9.3. Boss and guide wall alone, X 46.37 to 52.5 (A 113.8, I 344.2): 30.6, a bound that ignores the lip and floor joined to it | in-plane | 17 | none at 14.4 (the least certain number here: section 12 tests it) |
| boss lands: 453.1 mm2 for the pair (overlap at a 0.02 mm push) | C | 1000/453.1 = **2.2**; about 11 if all of it bore on a 2 mm band (hinging) | in-plane | 17 | none |
| ridge root, plane Y -7.95 on the hook: X 53.3 to 58.7 by Z 7.05 to 11.95; A 25.2 mm2 (25.7 with the neck fillet's sliver above and below the ridge) | V: 150 N per ridge | mean shear 150/25.2 = 6.0, peak 1.5 x mean = **8.9**; bending 150 x 1.0/(25.2 x 4.9/6 = 20.6) = 7.3 (conservative: the flank's push along Y reduces it) | shear across layers; bending in-plane | 9; 17 | none (8.9 against 9; meets it up to 302 N) |
| ridge and groove flanks in contact: about 16.8 mm2 projected for the pair (8.4 read at a 0.02 mm lift that was only 0.01 mm past contact, so doubled) | V: 300 N | 300/16.8 = **17.9**, compressive bearing | bearing | 17 | 0.9 MPa (5 percent) if the in-plane target is applied to compressive bearing; meets it up to 285 N |
| click finger root, plane u 30.0 (X 77.0): Y -16.5 to -18.9 by Z 0 to 19; A 44.8, I 21.2, S 17.4; free length to the bump L = 21.2 | F: 1.0 mm (lands held together while sliding; also the as-printed case, because growth on the lands and on the bump cancel) | k = 3EI/L^3 = 3 x 2000 x 21.2/21.2^3 = 13.35 N/mm; k x 1.0 x L/S = 13.35 x 21.2/17.4 = **16.3** (strain 0.81 percent at E 2000 MPa) | in-plane | 17 | none |

Click hold (calculated): release force per hook = k x deflection x (1 + 0.3)/(1 - 0.3) over the 45 degree flank at
friction 0.3 = 1.857 k x deflection. Deflection 0.3 mm with the seam slack open (CAD) gives 7.4 N per hook, 14.9 N
for the pair; 0.7 mm (a typical print, slack 0.3) 34.7 N; 1.0 mm with the lands held together 49.6 N. As printed
(slack 0.1 to 0.5 mm) the slack-open hold is 25 to 45 N for the pair. Entry over the 30 degree lead flank takes
(tan 30 + 0.3)/(1 - 0.3 tan 30) = 1.06 k x deflection, 57 percent of the release force.

## 8. Interfaces

| interface | what this design needs from the other area | what it changes for the other area |
|---|---|---|
| sled length, channel length, park clearance | sled_length_mm stays 110 (or stop_inner_y_mm - sled_length_mm >= 1.5, asserted) | backup_stop_clearance_mm 2.0: channel half 111.787, backup stop block Y 111.787 to 120.4 (8.6 long, was 10.1), flush with the palm wall; the backup stop now catches a sled 2.0 mm past the win contact (was 0.5), so the terminal grip face and palm wall carry the win load alone up to 2.0 mm of deflection (sled_grips, hands_table) |
| guide lip and sled flange | nothing: the seam no longer relies on the flange for its vertical lock | the lip and wall seam ends get 0.5 mm plan lead-ins; a reshaped lip (K-13) takes the same lead-in on its new edge |
| seam boss and channel width | channel wall stays at X +/-46.369 or moves out by less than 0.13 mm (assert keeps 0.5 mm to the boss) | boss now X 47.0 to 83.0, \|Y\| <= 24; sled side play at the seam 0.501 mm each way |
| grip height against palm height | none | none |
| grip drop-in window | none (sled length unchanged) | none |
| win travel and the reach settings | none | none; at the reach 90 win the sled no longer has to hold the seam |
| opening the frame with grips fitted | none | both grips must be off to slide the halves apart (v18: only the parking-side grip); the seam-side grip at setting 50 happens to clear |
| hands_table: boss top and edges (E-12, E-14) | keep the hook and pocket top lead-in (1.0 mm) and the land top chamfer; a boss-top chamfer or end ramps elsewhere on the boss are free | boss top is now X 47 to 83, \|Y\| <= 24, with a 7.5 x 16.5 mm open bay outboard of each neck (it closes to 0.5 mm during the slide apart: a pinch point, section 12) and a 2 mm finger slot |
| hands_table: thumb rest | keep the square bottom edge if the wall is reshaped | flat thumb face starts at Z 0 (was 1.5), 12.5 mm tall |
| hands_table / docs_checks: markings on the frame | keep any marks 180-degree symmetric, or the halves stop being one print | none |
| docs_checks: checks and stale text | replace v18's seam rows (build.py:461-478, 572, 584, 597) with the measured rows in section 9; remove typed `guide_each_side=0.5` and `clear_of_the_channel=True` | new rows: seam retention (six directions), click, sled blocks slide back, park margin, boss-to-channel gap, all measured |

## 9. Checked

**Built:** v18's `build.py`, `cadlib.py` and `threads.py` copied per the brief into
`work\frame_seam_robust_prototype\cad\` (the starting `build.py` is byte-identical to `v18\cad\build.py`, SHA-256
3D4F3DB3C3FE502716EE4F6CE5D4134E93EC37B758FE8863CF1F190C300C9764), edited (the diff below), run once: exit 0, every
`pass_check` row true, no summary flag false, all assertions met. Then four measurement scripts beside it, each run
once (texts below). Sources: **build** = the edited copy's own rows in `checks.json`; **seam** = `check_seam.py`;
**sections** = `check_sections.py`; **ridge** = `check_ridge_root.py`; **print** = `check_print.py`. Everything here
is measured unless marked calculated.

| what | result | source |
|---|---|---|
| exported parts (two halves, sled, two grips) | all watertight, one component, assembly and print meshes | build |
| half A against half B | same volume, 215 938.42 mm3; print meshes with ears: volume difference 0.0 mm3, same extents | build, print |
| half A bounds | X -117 to 117, Y -133 to 16, Z 0 to 33.8 | seam |
| seated (locked, lands touching) | overlap 0.0 mm3; with the sled centred 0.0; least gap 0.0 (the lands touch) | seam, build |
| pull apart along -Y | free 0.699 mm; build row clear at 0.65, 31.74 mm3 at 1.0 | seam, build |
| lift / drop, lands touching | free 1.299 mm each way; build rows clear at 1.25, 3.28 mm3 at 1.6 | seam, build |
| lift / drop, shoulders touching | free 0.61 mm each way; build rows clear at 0.55, 4.90 mm3 at 0.9 | seam, build |
| slide on (+X) | free 0.2 mm, then the stop; build row clear at 0.15, 72.04 mm3 at 0.5 | seam, build |
| slide back (-X) | free 0.354 mm to the click bump (build row 22.36 mm3 at 1.0); without bumps 7.501 mm (the 7 mm shift, then 0.5 mm side fit at the entry end) | seam, build |
| contact areas (overlap / push, push 0.02 mm) | lands 453.1 mm2 (pair); shoulders 96.9 mm2 (both hooks); stop faces 230.4 mm2; ridge flanks 8.4 read, about 16.8 mm2 (this lift was only 0.01 mm past contact; calculated correction) | seam |
| lower half A at the 7 mm entry offset, bare sled parked in half B | 0.0 mm3 at all samples (41 over 40 mm; build 21) | seam, build |
| lower half B at the entry offset, sled parked in half A | 0.0 mm3 at all 21 samples | seam, build |
| close along the table (Y) at the entry offset | 0.0 mm3 at all samples (51 over 25 mm; build 21 over 40 mm) | seam, build |
| slide 7 mm sideways to lock, bare sled parked in half B, click bumps left out | 0.0 mm3 at all 29 samples | seam, build |
| click along the slide (bumps in; meant to interfere) | 0 mm3 from 0 to 0.25 mm off lock, rising to 60.5 mm3 at 2.75 mm, 0 again from 5.75 mm: the head rides over the bump between 5.5 and 0.25 mm before the lock | seam |
| grips lowered into the closed frame; v18's reindex and cartridge-swap paths | 0.0 mm3 (42, 122 and 38 samples) | build |
| centred sled, side travel | 0.501 mm each way | seam |
| boss inner face | \|X\| 47.0: 0.631 mm outside the channel wall (46.369), 1.131 mm outside the sled flange edge (45.869) | seam, build |
| parked sled | park travel 56.787 mm, near end 1.787 mm short of the seam plane; overlap with half A locked 0.0, at the entry offset 0.0; at the entry offset it can still move 1.786 mm toward half A (it then meets half A's offset boss land at Y 0) | seam, build |
| sled pushed from park to centre after locking | 0.0 mm3 with half A at -0.354, 0 and +0.2 mm (both ends of its locked play) | seam |
| centred sled blocks the slide back | 256.7 mm3 at a 2 mm shift (sled against one wall); build 256.57 | seam, build |
| seam-side grip left on a sled parked in half B, during the slide | setting 50: 0.0 (grip face 0.213 mm past the seam); 55: 83.1 mm3; 60: 171.9; 65: 260.7; each blocked from 1.5 mm of slide | seam |
| backup stop | bare sled limit = travel + 2.0 mm; build row passes with the typed 0.5 replaced | build |
| relief steps, plan sections of half A | neck 10.8 mm wide at Z 0.1, 12.0 at Z 3 to 15, 10.0 at Z 18.9; finger 1.8 / 2.4 / 1.4; block 5.0 deep at the groove (Z 9.5) | seam |
| plane sections behind section 7 | neck A 226.3, I 2681.9, S 447.0; wall (three windows) A 113.8 / 170.3 / 204.2, I 344.2 / 1668.3 / 4455.7; block root A 128.6, I 528.5, S 137.4; overhang root A 141.3, I 655.5; ridge root A 25.7, of which 25.2 in the ridge's own Z band (7.05 to 11.95; 23.2 leaving out X 58.3 to 58.7); finger A 44.8, I 21.2, S 17.4 | sections, ridge |
| print mesh of half A (with ears) | 240.0 x 151.0 x 33.8 mm; 8.0 / 52.5 mm to each edge centred; watertight, one component; 216.01 cm3 | print |
| bed contact | 19 001.5 mm2 | print |
| downward faces off the bed | flat 1182.7 mm2 = guide-lip underside 1136.4 (Z 9.9, v18) + relief treads 23.3 (Z 0.4) and 23.0 (Z 0.6) + 0.1 (Z 12.6); sloped and shallower than 44 degrees 0.0 mm2 | print |
| thumb wall first layer | 10.0 mm (the probe read 10.5: it runs 0.5 mm past the wall's inner face into the wing's open bay, which the script's ring union fills) | print |

### Exact edits to `build.py`

Unified diff from v18's `build.py` (left line numbers are v18's) to the edited copy that produced every number above.
Header paths shortened; hunks unchanged.

```diff
--- v18/cad/build.py
+++ v19/cad/build.py (this proposal)
@@ -9,11 +9,11 @@ import json, math, hashlib
 import numpy as np
 import trimesh
-from manifold3d import Manifold, Mesh
-from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl
+from manifold3d import Manifold, Mesh, JoinType
+from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl, poly
 ROOT=Path(__file__).resolve().parents[1]
 P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
        frame_length_mm=266.0,frame_main_width_mm=114.0,frame_overall_width_mm=234.0,frame_max_height_mm=33.8,
        floor_thickness_mm=5.0,channel_lower_width_mm=92.738,channel_upper_width_mm=82.545,
-       stop_top_z_mm=10.0,backup_stop_clearance_mm=0.5,guide_end_y_mm=120.4,
+       stop_top_z_mm=10.0,backup_stop_clearance_mm=2.0,guide_end_y_mm=120.4,
        sled_length_mm=110.0,sled_base_width_mm=91.738,sled_body_width_mm=81.545,sled_deck_width_mm=81.545,
        sled_bottom_z_mm=5.4,sled_base_top_z_mm=9.4,sled_deck_top_z_mm=11.0,guide_lip_bottom_z_mm=9.9,guide_top_z_mm=16.0,
@@ -56,10 +56,26 @@ P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
        fastener_free_grip='Tail hook on the dovetail rails plus two drop-in teeth in a notched central rib; no bolt, key, cover or spring',
        dovetail_roof_thickness_mm=3.2,sled_central_bridge_top_z_mm=18.8,
-       # Seam teeth: narrow where they leave their own half, wide where they reach into the other.
-       seam_boss_x_mm=[46.0,70.0],seam_boss_half_y_mm=18.0,seam_boss_top_z_mm=19.0,
-       # One tooth per side, in the seam boss. They stay clear of the channel: anything either half
-       # puts in the sled's path would stop the two halves ever being lifted apart.
-       seam_tooth_centres_x_mm=[58.0],seam_tooth_neck_half_mm=4.0,seam_tooth_head_half_mm=8.0,
-       seam_tooth_reach_mm=6.0,seam_fit_mm=0.2,
+       # v19 seam: one side-shift hook and one pocket per half (the halves are congruent under a
+       # half turn about Z). u = distance outboard of the boss inner face, d = depth past the seam plane.
+       seam_boss_x_mm=[47.0,83.0],seam_boss_half_y_mm=24.0,seam_boss_top_z_mm=19.0,
+       seam_boss_min_gap_to_channel_mm=0.5,   # asserted: boss inner face is at least this far outside the channel wall
+       seam_relief_mm=0.3,                    # floor, walls and lips stand back this far per half; only the boss lands touch
+       seam_shift_mm=7.0,                     # sideways slide from the entry position to the locked position
+       seam_hook_wall_u_mm=5.5,               # solid inboard wall of the pocket boss; the shoulder block grows from it
+       seam_hook_stop_gap_mm=0.2,             # hook end to that wall when the channels line up (the sideways stop)
+       seam_hook_overhang_mm=6.0,seam_hook_neck_mm=12.0,
+       seam_hook_neck_len_mm=8.0,seam_hook_head_len_mm=8.0,seam_hook_root_radius_mm=1.5,
+       seam_hook_corner_radius_mm=0.5,        # hook neck-to-shoulder corner and cavity corner at the block root (tension sides)
+       seam_channel_lead_in_mm=0.5,           # 45 degree plan chamfer on the channel's inner edges at each seam end
+       seam_play_y_mm=0.7,                    # shoulder gap with the lands touching = seam slack in tension
+       seam_side_fit_mm=0.5,seam_back_fit_mm=0.5,
+       seam_key_z_mm=[7.0,12.0],seam_key_depth_mm=2.0,seam_key_tip_mm=1.0,seam_key_fit_z_mm=0.6,seam_key_floor_fit_mm=0.3,
+       seam_finger_thick_mm=2.4,seam_finger_slot_mm=2.0,seam_finger_tip_gap_mm=0.8,
+       seam_bump_height_mm=1.5,seam_bump_u_mm=[8.2,9.7,10.3,12.9],seam_notch_fit_mm=0.25,
+       seam_bed_relief_mm=0.6,seam_lead_in_mm=1.0,
+       # Land edge chamfers are sloped faces set 0.1 mm off the layer grid, so their edges never lie in the
+       # hook's and pocket's 0.2 mm step planes (that would pinch two mesh vertices together). They slice as 0.6 and 0.8.
+       seam_land_bed_relief_mm=0.7,seam_land_top_chamfer_mm=0.9,seam_land_corner_chamfer_mm=1.0,
+       seam_ear_radius_mm=7.0,seam_ear_height_mm=0.2,sled_park_margin_min_mm=1.5,
        palm_actual_max_z_mm=33.8,crimp_to_palm_height_difference_mm=5.0)
 angle=math.radians(P['palm_pitch_deg'])
@@ -88,18 +104,149 @@ def rr(w,l,r,z0,z1,x=0,y=0):
 def end(m,sign): return m if sign>0 else m.rotate([0,0,180])
 def at_hold(m,sign,hp): return end(m.translate([0,hp,0]),sign)
-def seam_teeth(clear=0.0):
-    """The teeth that belong to the half at negative Y, reaching across the seam into the other.
+# ---------------------------------------------------------------- v19 seam: side-shift hook and pocket
+# Each half has one L-shaped hook on its left boss and one pocket in its right boss, so half B is
+# half A turned 180 degrees about Z. The halves meet seam_shift_mm off line (hooks drop, or push,
+# into the open bays), then one slides sideways to a stop. After that: square shoulders carry seam
+# tension, a 45 degree ridge in a groove locks the halves vertically both ways, the boss lands carry
+# compression, the sled (whenever it lies across the seam) and a click finger stop the slide back.
+# Everything is modelled once, in the frame of half A's +X boss: u = distance outboard of the boss
+# inner face, d = depth into half A from the seam plane. The solid built there is half B's hook.

-    Each is a trapezoid in plan: narrow at the seam, wide at its tip. The gaps between them are
-    therefore the other half's teeth, wide at the seam and narrow at their tips, so the two sets
-    interlock. Every wall is vertical, so they mesh by lowering one half onto the other.
+def seam_dims():
+    w=P['seam_hook_wall_u_mm'];u_h0=w+P['seam_hook_stop_gap_mm'];u_n0=u_h0+P['seam_hook_overhang_mm']
+    u_n1=u_n0+P['seam_hook_neck_mm'];a=P['seam_hook_neck_len_mm'];d1=a+P['seam_hook_head_len_mm']
+    return dict(w=w,u_h0=u_h0,u_n0=u_n0,u_n1=u_n1,a=a,d1=d1,
+                slot_u0=u_n0-P['seam_side_fit_mm'],slot_u1=u_n1+P['seam_shift_mm']+P['seam_side_fit_mm'],
+                block_d=a-P['seam_play_y_mm'],back_d=d1+P['seam_back_fit_mm'])
+
+def _seam_cs(points):
+    """Cross-section from (u, d) points, placed on half A's +X boss."""
+    x0=P['seam_boss_x_mm'][0]
+    return poly([(x0+u,-d) for u,d in points])
+
+def _relieved_prism(cs,z0,z1,grow,bottom=None,top=None,ext=0.0,step=0.2):
+    """Extrude cs from z0 to z1 with stepped 45 degree reliefs, one 0.2 mm layer per step.
+
+    grow=-1 narrows the first and last layers of a solid (first-layer flare, lead-in). grow=+1 widens
+    them for a cut, and ext carries the widest step past each end so the cut leaves no skin.
     """
-    n=P['seam_tooth_neck_half_mm'];w=P['seam_tooth_head_half_mm'];L=P['seam_tooth_reach_mm']
-    out=[]
-    for c in P['seam_tooth_centres_x_mm']:
-        for cx in (-c,c):
-            out.append(prism_z([(cx-n-clear,-2.0),(cx+n+clear,-2.0),(cx+w+clear,L+clear),(cx-w-clear,L+clear)],
-                               -1.0,P['seam_boss_top_z_mm']+1))
-    return union_all(out)
+    bottom=P['seam_bed_relief_mm'] if bottom is None else bottom
+    top=P['seam_lead_in_mm'] if top is None else top
+    nb=int(round(bottom/step));nt=int(round(top/step))
+    layers=[(cs,z0+bottom,z1-top)]
+    layers+=[(cs.offset(grow*(bottom-k*step),JoinType.Miter),z0+k*step,z0+(k+1)*step) for k in range(nb)]
+    layers+=[(cs.offset(grow*(k+1)*step,JoinType.Miter),z1-top+k*step,z1-top+(k+1)*step) for k in range(nt)]
+    if ext>0:
+        layers+=[(cs.offset(grow*bottom,JoinType.Miter),z0-ext,z0),(cs.offset(grow*top,JoinType.Miter),z1,z1+ext)]
+    return union_all([c.extrude(zb-za).translate([0,0,za]) for c,za,zb in layers if c.area()>1e-6])
+
+def seam_bump_cs():
+    """Click bump on the front of the finger: 45 degree holding flank inboard, 30 degree lead flank outboard."""
+    D=seam_dims();f=D['back_d'];t=f-P['seam_bump_height_mm'];b=P['seam_bump_u_mm']
+    return _seam_cs([(b[0],f+0.8),(b[0],f),(b[1],t),(b[2],t),(b[3],f),(b[3],f+0.8)])   # rooted 0.8 into the finger
+
+def seam_hook_cs():
+    D=seam_dims();R=P['seam_hook_root_radius_mm'];a=D['a'];d1=D['d1'];h0=D['u_h0'];n0=D['u_n0'];n1=D['u_n1']
+    neck=_seam_cs([(n0,-2.0),(n1,-2.0),(n1,a+0.2),(n0,a+0.2)])
+    head=_seam_cs([(h0,a),(n1,a),(n1,d1),(h0,d1)])
+    arc=[(R*math.sin(math.radians(t)),R-R*math.cos(math.radians(t))) for t in range(0,91,10)]
+    # Root fillet on the inboard side only: that is the tension side under a pull (the load sits inboard of
+    # the neck). The outboard root stays square so the neck can stand against the bay wall at the entry stop.
+    root_in=_seam_cs([(n0+0.1,-0.5),(n0-R,-0.5)]+[(n0-R+x,y) for x,y in arc]+[(n0+0.1,R)])
+    lead=_seam_cs([(h0-0.1,a-0.1),(h0+0.7,a-0.1),(h0-0.1,a+0.7)])        # 0.6 lead-in, shoulder side
+    back_in=_seam_cs([(h0-0.1,d1+0.1),(h0-0.1,d1-0.9),(h0+0.9,d1+0.1)])    # 0.8, rides onto the click bump
+    back_out=_seam_cs([(n1+0.1,d1+0.1),(n1+0.1,d1-1.1),(n1-1.1,d1+0.1)])   # 1.0, outer corner
+    notch=seam_bump_cs().offset(P['seam_notch_fit_mm'],JoinType.Miter)     # where the bump sits when locked
+    # Fillet in the corner where the neck meets the shoulder face: the tension side of the overhang's bending.
+    r=P['seam_hook_corner_radius_mm'];cu,cd=n0-r,a-r
+    arc2=[(cu+r*math.cos(math.radians(t)),cd+r*math.sin(math.radians(t))) for t in range(90,-1,-10)]
+    corner=_seam_cs(arc2+[(n0+0.1,a-r),(n0+0.1,a+0.1),(n0-r,a+0.1)])
+    return neck+head+root_in+corner-lead-back_in-back_out-notch
+
+def seam_hook():
+    """Half B's hook, standing in half A's +X pocket in the locked position, lands touching.
+
+    Half A's own hook is this solid turned 180 degrees about Z.
+    """
+    D=seam_dims();top=P['seam_boss_top_z_mm'];x0=P['seam_boss_x_mm'][0];a=D['a']
+    m=_relieved_prism(seam_hook_cs(),0.0,top,-1)
+    # The vertical lock: a 45 degree ridge on the shoulder face of the overhang, tapered at its leading end.
+    z0,z1=P['seam_key_z_mm'];k=P['seam_key_depth_mm'];t=P['seam_key_tip_mm'];zm=(z0+z1)/2
+    prof=[(-(a+0.5),z0),(-a,z0),(-(a-k),zm-t/2),(-(a-k),zm+t/2),(-a,z1),(-(a+0.5),z1)]
+    nose=[(-(a+0.5),zm-0.3),(-a,zm-0.3),(-(a-0.2),zm-0.1),(-(a-0.2),zm+0.1),(-a,zm+0.3),(-(a+0.5),zm+0.3)]
+    ua=x0+D['u_h0']+0.6;ub=x0+D['u_n0']+0.3
+    m+=prism_x(prof,ua+0.6,ub)
+    m+=Manifold.batch_hull([prism_x(prof,ua+0.6,ua+0.61),prism_x(nose,ua,ua+0.01)])
+    return m
+
+def seam_pocket_cut():
+    """Everything cut from half A's +X boss: bay and neck slot, cavity behind the shoulder block, key groove, finger slot."""
+    D=seam_dims();top=P['seam_boss_top_z_mm'];x0=P['seam_boss_x_mm'][0]
+    s0=D['slot_u0'];s1=D['slot_u1'];bd=D['block_d'];f=D['back_d'];w=D['w']
+    bay=_seam_cs([(s0,-1.0),(s1,-1.0),(s1,f),(s0,f)])
+    cavity=_seam_cs([(w,bd),(s0+0.1,bd),(s0+0.1,f),(w,f)])
+    c=P['seam_hook_root_radius_mm']+0.5
+    corner=_seam_cs([(s0-c-1.0,-1.0),(s0+0.05,-1.0),(s0+0.05,c+0.05)])       # nests the hook's root fillet
+    lead=_seam_cs([(s0+0.05,bd-0.65),(s0+0.05,bd+0.05),(s0-0.65,bd+0.05)])  # 0.6 lead-in on the shoulder block
+    # Fillet left in the cavity's inner corner, where the block's back face (its tension side) meets the wall.
+    r=P['seam_hook_corner_radius_mm'];cu,cd=w+r,bd+r
+    arc=[(cu+r*math.cos(math.radians(t)),cd+r*math.sin(math.radians(t))) for t in range(180,271,10)]
+    root=_seam_cs(arc+[(w+r,bd-0.1),(w-0.1,bd-0.1),(w-0.1,bd+r)])
+    cut=_relieved_prism(bay+cavity+corner+lead-root,0.0,top,+1,ext=1.0)
+    # Groove for the ridge. Flanks parallel to the ridge flanks, seam_key_fit_z_mm below and above them
+    # when the shoulder flats touch.
+    z0,z1=P['seam_key_z_mm'];v=P['seam_key_fit_z_mm'];gd=bd-P['seam_key_depth_mm']-P['seam_key_floor_fit_mm']
+    prof=[(-(bd+0.5),z0-v),(-bd,z0-v),(-gd,z0-v+(bd-gd)),(-gd,z1+v-(bd-gd)),(-bd,z1+v),(-(bd+0.5),z1+v)]
+    cut+=prism_x(prof,x0+w,x0+s0+0.5)
+    # The click finger is the back wall of bay and cavity, rooted in the outboard closure wall, free inboard.
+    ft=P['seam_finger_thick_mm'];fs=P['seam_finger_slot_mm'];tg=P['seam_finger_tip_gap_mm'];q0=f+ft;q1=q0+fs
+    slot=_seam_cs([(w,q0),(s1-fs/2,q0),(s1-fs/2,q1),(w,q1)])+_seam_cs([(w,f-0.5),(w+tg,f-0.5),(w+tg,q1),(w,q1)])
+    cut+=slot.extrude(top+2).translate([0,0,-1])+cyl(fs,top+2,-1,x=x0+s1-fs/2,y=-(q0+fs/2))
+    return cut
+
+def seam_bump():
+    """Plain prism from the bed to 1.2 mm below the boss top (below the bay's lead-in steps, off their planes)."""
+    return seam_bump_cs().extrude(P['seam_boss_top_z_mm']-1.2)
+
+def seam_land_relief():
+    """Reliefs on half A's two boss lands: 45 degree bed edge, 45 degree top edge, chamfered outer corner."""
+    x0,x1=P['seam_boss_x_mm'];top=P['seam_boss_top_z_mm'];b=P['seam_land_bed_relief_mm']
+    tc=P['seam_land_top_chamfer_mm'];cc=P['seam_land_corner_chamfer_mm']
+    bits=[]
+    for sx in (-1,1):
+        xa,xb=sorted((sx*(x0-1.0),sx*(x1+1.0)))
+        bits.append(prism_x([(-(b+0.1),-0.1),(0.1,-0.1),(0.1,b+0.1)],xa,xb))                  # bed edge
+        bits.append(prism_x([(-(tc+0.1),top+0.1),(0.1,top+0.1),(0.1,top-tc-0.1)],xa,xb))      # top edge
+        bits.append(prism_z([(sx*(x1-cc),0.0),(sx*(x1-cc),1.0),(sx*(x1+1.0),1.0),(sx*(x1+1.0),-cc),(sx*x1,-cc)],-1.0,top+1.0))
+    return union_all(bits)
+
+def seam_channel_lead_in():
+    """45 degree plan chamfers on half A's channel edges at the seam end: guide wall face (sled flange) and lip edge (sled body)."""
+    L=P['seam_channel_lead_in_mm'];y0=-P['seam_relief_mm'];bits=[]
+    for c,z0,z1 in ((P['channel_lower_width_mm']/2,P['floor_thickness_mm'],P['guide_lip_bottom_z_mm']),
+                    (P['channel_upper_width_mm']/2,P['guide_lip_bottom_z_mm']-0.1,P['guide_top_z_mm']+0.1)):
+        tri=[(c-0.05,y0+0.05),(c+L+0.05,y0+0.05),(c-0.05,y0-L-0.05)]
+        bits+=[prism_z(tri,z0,z1),prism_z([(-x,y) for x,y in tri],z0,z1)]
+    return union_all(bits)
+
+def frame_halves(whole,bump=True):
+    """Half A (negative Y) and half B, which is half A turned 180 degrees about Z."""
+    cx=P['frame_overall_width_mm']/2+5;cy=P['frame_length_mm']/2+5;x0=P['seam_boss_x_mm'][0]
+    assert x0-P['channel_lower_width_mm']/2>=P['seam_boss_min_gap_to_channel_mm'],'Seam boss stands in or too near the sled channel'
+    a=whole^box(-cx,cx,-cy,0,-1,35)
+    a-=box(-x0,x0,-P['seam_relief_mm'],1,-1,35)      # floor, walls and lips stand back: only the boss lands touch
+    a-=seam_land_relief()
+    a-=seam_channel_lead_in()
+    a-=seam_pocket_cut()
+    if bump:a+=seam_bump()
+    a+=seam_hook().rotate([0,0,180])
+    return a,a.rotate([0,0,180])
+
+def seam_print_ears(sign):
+    """One-layer discs, in the print mesh only, under the four corners of a half most likely to lift."""
+    r=P['seam_ear_radius_mm'];h=P['seam_ear_height_mm'];x1=P['seam_boss_x_mm'][1]
+    pts=[(sx*(P['thumb_outer_x_mm']-4.0),sign*(P['thumb_wall_front_y_mm']+5.0)) for sx in (-1,1)]
+    pts+=[(sx*(x1+3.0),sign*9.0) for sx in (-1,1)]
+    return union_all([cyl(2*r,h,0.0,x=x,y=y) for x,y in pts])

 def frame():
@@ -125,9 +272,11 @@ def frame():
     # Diagonal ribs are 45 degrees in plan; all material grows from bed.
     for xs in (-1,1):
-        wall=rounded_block(55,117,123,133,0,14,1.5,32)
+        # v19: thumb wall, brace and root block are built from Z = -radius and trimmed at the bed, so their
+        # bottom edges are square (full first-layer width); the flat thumb face then starts at Z 0, not 1.5.
+        wall=rounded_block(55,117,123,133,-1.5,14,1.5,32)^box(50,120,118,138,0,20)
         length=math.sqrt(60**2+60**2)
-        brace=rounded_block(-5,5,-length/2-5,length/2+5,0,14,2,32).rotate([0,0,-45]).translate([83,103,0])
-        brace=brace^box(46,117,60,133,-1,20)
-        root=rounded_block(48,63,66,86,0,14,2,32)
+        brace=rounded_block(-5,5,-length/2-5,length/2+5,-2,14,2,32).rotate([0,0,-45]).translate([83,103,0])
+        brace=brace^box(46,117,60,133,0,20)
+        root=rounded_block(48,63,66,86,-2,14,2,32)^box(40,70,60,90,0,20)
         wing=wall+brace+root
         palm+=wing if xs>0 else wing.mirror([1,0,0])
@@ -234,4 +383,5 @@ def sled_sweep_y(span):
 def print_copy(m,kind=None):
     p=m
+    if kind in ('frame_a','frame_b'):p=m+seam_print_ears(-1 if kind=='frame_a' else 1)
     if kind=='grip_bolt':p=m.rotate([0,90 if m.bounding_box()[1]<0 else -90,0])
     if kind=='key_bolt':p=m # D-flat is already at assembly Z=8.5, parallel to bed
@@ -346,10 +496,10 @@ def exported_bolt_print_measurements(parts):
 def main():
     for folder in ('assembly','print'): (ROOT/folder).mkdir(exist_ok=True)
-    whole=frame();clip_x=P['frame_overall_width_mm']/2+5;clip_y=P['frame_length_mm']/2+5
-    # Half A keeps its own teeth, which reach across the seam; half B gets the matching sockets.
-    teeth=seam_teeth();sockets=seam_teeth(P['seam_fit_mm'])
-    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,35))+(whole^teeth)
-    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,35))-sockets
+    whole=frame()
+    # v19: each half has one hook and one pocket; half B is half A turned 180 degrees about Z.
+    a,b=frame_halves(whole)
     sled_park_y=P['stop_inner_y_mm']-P['sled_length_mm']/2
+    sled_park_margin=P['stop_inner_y_mm']-P['sled_length_mm']
+    assert sled_park_margin>=P['sled_park_margin_min_mm'],'Parked sled does not clear the seam plane by enough'
     sl=sled();hc=cartridge()
     a,b,sl,hc=[Manifold(m.to_mesh()) for m in (a,b,sl,hc)]
@@ -376,6 +526,6 @@ def main():
                             volume_mm3=round(float(t.volume),3),bounds_mm=np.round(t.bounds,4).tolist(),
                             print_dimensions_mm=np.round(tp.extents,4).tolist(),print_min_z_mm=float(tp.bounds[0,2]),fits_provisional_256mm_cube=bool(np.all(tp.extents<=256.001))))
-    add('compact_frame_a',a,'frame','#3d6e71',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. Its seam teeth widen as they cross into half B, so the two halves cannot be drawn apart along the pull. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
-    add('compact_frame_b',b,'frame','#3d6e71',notes='Carries the matching sockets. Park the sled fully inside one half, lower this half straight down until the teeth mesh, then slide the sled back to centre and it locks the seam.')
+    add('compact_frame_a',a,'frame','#3d6e71',kind='frame_a',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. One seam hook on its left boss and one pocket in its right boss. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
+    add('compact_frame_b',b,'frame','#3d6e71',kind='frame_b',notes=f'The same shape as half A, turned 180 degrees. Park the bare sled fully inside one half, bring the halves together {P["seam_shift_mm"]:g} mm off line so each hook stands in the other half\'s open bay, slide one half sideways until it stops and clicks, then centre the sled.')
     add('low_captured_sled',sl,'sled','#759092',motion='sled',notes='The raised line at Y=0 aligns with the fixed frame seam for every reach setting.')
     for sign,letter,col in ((-1,'a','#dfaa50'),(1,'b','#65a6d0')):
@@ -449,9 +599,13 @@ def main():
         sweep('continuous_cartridge_swap_tilted',tilt_about_hook(at_hold(cartridge_sweep_y(rib_clear-hmax),sign,hmax),sign,hmax,release_deg),sl,player=letter,from_mm=hmax,to_mm=rib_clear)
         sweep('continuous_cartridge_swap_flat',at_hold(cartridge_sweep_y(swap_end-rib_clear),sign,rib_clear),sl,player=letter,from_mm=rib_clear,to_mm=swap_end)
-    frame_open_distance=40.0
+    frame_open_distance=40.0;shift=P['seam_shift_mm']
+    a_nb,b_nb=[Manifold(m.to_mesh()) for m in frame_halves(whole,bump=False)]
+    parked_in_b=sl.translate([0,sled_park_y,0])
     for distance in np.linspace(0,frame_open_distance,int(math.ceil(frame_open_distance/2))+1):
-        # Vertical assembly, with the sled parked clear of the seam inside the other half.
-        path('frame_a_lowers_onto_parked_sled',a.translate([0,0,float(distance)]),sl.translate([0,sled_park_y,0])+b,lift_mm=float(distance))
-        path('frame_b_lowers_onto_parked_sled',b.translate([0,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
+        # Entry from above: half A comes down seam_shift_mm to -X of its locked position, bare sled parked in half B.
+        path('frame_a_lowers_at_the_entry_offset',a.translate([-shift,0,float(distance)]),parked_in_b+b,lift_mm=float(distance))
+        path('frame_b_lowers_at_the_entry_offset',b.translate([shift,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
+        # Entry along the table: the same offset, the halves pushed together along Y.
+        path('frame_a_closes_along_the_table_at_the_entry_offset',a.translate([-shift,-float(distance),0]),parked_in_b+b,gap_mm=float(distance))
         # The grips cannot be on the sled while the frame closes: loaded, the assembly is longer than
         # one half of the channel. They drop in through the open top at the palm end afterwards.
@@ -459,22 +613,28 @@ def main():
             path('grip_lowers_into_the_closed_frame',at_hold(hc,sign,swap_end).translate([0,0,float(distance)]),
                  a+b+sl,player=letter,lift_mm=float(distance))
-    retention=[];fit=P['seam_fit_mm']
+    for offset in np.linspace(0,shift,29):
+        # The sideways slide between entry and lock. The click bumps are left out: they are meant to interfere.
+        path('frame_a_slides_sideways_to_lock',a_nb.translate([-float(offset),0,0]),parked_in_b+b_nb,offset_mm=float(offset))
+    retention=[];play=P['seam_play_y_mm'];vfit=P['seam_key_fit_z_mm'];stop_gap=P['seam_hook_stop_gap_mm']
     seated=overlap(a,b)
-    retention.append(dict(kind='seam_teeth_mesh_without_interference',free_overlap_mm3=seated,fit_per_face_mm=fit,
-                          pass_check=seated<0.01))
-    # The taper has to take up the fit before it bites, so bite_mm is where blocking must start.
-    slope=(P['seam_tooth_head_half_mm']-P['seam_tooth_neck_half_mm'])/P['seam_tooth_reach_mm']
-    bite=round(fit/slope,3)
-    for d in (0.1,1.0,2.0):
-        v=overlap(a.translate([0,-d,0]),b)
-        retention.append(dict(kind='seam_teeth_block_horizontal_separation',displacement_mm=d,overlap_mm3=v,
-                              taper_bite_mm=bite,pass_check=(v>0.1) if d>bite+0.2 else True))
-    # Projected interlock area read off the geometry rather than assumed.
-    d=2.0;interlock=overlap(a.translate([0,-d,0]),b)/(d-bite)
-    retention.append(dict(kind='seam_interlock_projected_area',measured_area_mm2=round(interlock,1),
-                          at_1000N_MPa=round(1000/interlock,2) if interlock>0 else None,pass_check=interlock>150))
-    # With the sled centred it lies in both halves, so it blocks the one direction the seam opens.
-    lift=overlap(a.translate([0,0,2.0]),sl)
-    retention.append(dict(kind='centred_sled_blocks_vertical_separation',lift_mm=2.0,overlap_mm3=lift,pass_check=lift>1.0))
+    retention.append(dict(kind='seam_seated_without_interference',free_overlap_mm3=seated,pass_check=seated<0.01))
+    # Locked position. Each row: half A moved along vec from base by 'free' must clear half B, and by 'stop' must not.
+    for kind,vec,free,stop,base in (
+            ('seam_blocks_pulling_the_halves_apart',(0,-1,0),play-0.05,play+0.3,(0,0,0)),
+            ('seam_blocks_lifting_half_a_with_the_lands_touching',(0,0,1),play+vfit-0.05,play+vfit+0.3,(0,0,0)),
+            ('seam_blocks_dropping_half_a_with_the_lands_touching',(0,0,-1),play+vfit-0.05,play+vfit+0.3,(0,0,0)),
+            ('seam_blocks_lifting_half_a_with_the_shoulders_touching',(0,0,1),vfit-0.05,vfit+0.3,(0,-(play-0.01),0)),
+            ('seam_blocks_dropping_half_a_with_the_shoulders_touching',(0,0,-1),vfit-0.05,vfit+0.3,(0,-(play-0.01),0)),
+            ('seam_stops_the_slide_at_the_locked_position',(1,0,0),stop_gap-0.05,stop_gap+0.3,(0,0,0))):
+        moved=lambda t:a.translate([base[0]+vec[0]*t,base[1]+vec[1]*t,base[2]+vec[2]*t])
+        clear=overlap(moved(free),b);block=overlap(moved(stop),b)
+        retention.append(dict(kind=kind,free_displacement_mm=free,blocked_displacement_mm=stop,free_overlap_mm3=clear,
+                              blocked_overlap_mm3=block,pass_check=clear<0.01 and block>0.1))
+    # What stops the slide back to the entry position: the click bumps always, the sled whenever it lies across the seam.
+    click=overlap(a.translate([-1.0,0,0]),b)
+    retention.append(dict(kind='click_bumps_resist_the_slide_back',displacement_mm=1.0,overlap_mm3=click,pass_check=click>0.1))
+    side=P['channel_lower_width_mm']/2-P['sled_base_width_mm']/2
+    across=overlap(a_nb.translate([-(2*side+1.0),0,0]),sl.translate([-side,0,0]))
+    retention.append(dict(kind='centred_sled_blocks_the_slide_back',displacement_mm=2*side+1.0,overlap_mm3=across,pass_check=across>1.0))
     for sign,letter in ((-1,'a'),(1,'b')):
         for hp in positions:
@@ -510,5 +670,5 @@ def main():
             clearance_after_maximum_primary_travel_mm=backup_limit-P['travel_each_mm'],
             at_limit_overlap_mm3=at,beyond_by_mm=0.1,beyond_limit_overlap_mm3=beyond,
-            pass_check=at<0.01 and beyond>0.1 and abs(backup_limit-P['travel_each_mm']-0.5)<0.00001))
+            pass_check=at<0.01 and beyond>0.1 and abs(backup_limit-P['travel_each_mm']-P['backup_stop_clearance_mm'])<0.00001))
     projection_checks=[dict(part='adjustable_crimp_'+letter,exported_width_mm=float(exported['adjustable_crimp_'+letter].extents[0]),
         pass_check=float(exported['adjustable_crimp_'+letter].extents[0])<=P['hold_base_width_mm']+0.0001) for letter in ('a','b')]
@@ -570,5 +730,6 @@ def main():
         backup_stop_checks=backup_checks,no_lateral_cartridge_stop_projections=projection_checks,
         exported_mesh_terminal_grip_checks=terminal_checks,dovetail_engagement_checks=engagement,reach_checks=reach_map,
-        clearances_mm=dict(guide_each_side=0.5,flange_under_lip=0.5,frame_half_play_upper_bound=0.21,total_seam_opening_upper_bound=0.42,
+        clearances_mm=dict(guide_each_side=0.5,flange_under_lip=0.5,seam_slack_before_the_shoulders_bite=P['seam_play_y_mm'],
+            seam_boss_to_channel_wall=P['seam_boss_x_mm'][0]-P['channel_lower_width_mm']/2,parked_sled_to_seam_plane=sled_park_margin,
             cartridge_uplift_upper_bound=0.61,backup_stop_after_primary_contact=P['backup_stop_clearance_mm'],
             terminal_grip_to_palm_at_win=palm_clearance,minimum_dovetail_engagement=min(r['engagement_mm'] for r in engagement),
@@ -580,9 +741,8 @@ def main():
             tooth_root_shear_area_mm2=round(2*P['index_tooth_half_x_mm']*P['index_tooth_width_mm']*len(P['index_teeth_local_y_mm']),2),
             notch_wall_width_mm=round(P['hold_pitch_mm']-P['index_tooth_width_mm']-2*P['index_tooth_fit_mm'],2)),
-        seam_teeth=dict(centres_x_mm=P['seam_tooth_centres_x_mm'],neck_width_mm=2*P['seam_tooth_neck_half_mm'],
-            head_width_mm=2*P['seam_tooth_head_half_mm'],reach_mm=P['seam_tooth_reach_mm'],fit_per_face_mm=P['seam_fit_mm'],
-            clear_of_the_channel=True,
-            assembly='Park the sled fully inside one half, lower the other half on until the teeth mesh, then centre the sled',
-            locked_by='The centred sled, which lies in both halves and blocks the only direction the seam opens'),
+        seam_hooks=dict(hooks_per_half=1,shift_mm=P['seam_shift_mm'],neck_width_mm=P['seam_hook_neck_mm'],
+            overhang_mm=P['seam_hook_overhang_mm'],slack_mm=P['seam_play_y_mm'],dims_u_d_mm=seam_dims(),
+            assembly='Park the bare sled fully inside one half, bring the halves together seam_shift_mm off line, slide one sideways to the stop, then centre the sled',
+            locked_by='Hook shoulders (pull), ridge in groove (lift and drop), boss lands (push), hook end stop one way; the sled across the seam and the click finger stop the slide back'),
         unverified=['Printed terminal face, palm wall and frame strength','Grip tooth root shear, notch wall bearing and tail hook lip strength',
                     'Whether an unloaded grip can be knocked out of its notch',
@@ -594,6 +754,5 @@ def main():
         fasteners=0,grip_fasteners=0,seam_fasteners=0,
         no_separate_fasteners_remain=len(bolt_print_measurements)==0,
-        seam_teeth_per_side=len(P['seam_tooth_centres_x_mm']),
-        seam_interlock_area_mm2=next((r['measured_area_mm2'] for r in retention if r['kind']=='seam_interlock_projected_area'),None),
+        seam_hooks_per_half=1,sled_park_margin_mm=sled_park_margin,
         release_tilt_deg=release_deg,hook_lift_needed_mm=hook_lift_needed,
         tooth_bearing_area_mm2=round(2*P['index_tooth_half_x_mm']*sum(P['index_tooth_heights_mm']),2),
```

### Measurement scripts

Each sits beside the edited copy: `<folder>\cad\build.py` (with `cadlib.py`, `threads.py`), the script in
`<folder>\`, run after the build copy has written `<folder>\assembly\` and `<folder>\print\`. `check_seam.py` is
shown trimmed: the run's file went on to a plane-section part that failed before writing anything (superseded by
`check_sections.py`), a print part and plots; the JSON it wrote holds exactly what the part below writes.

`check_seam.py`:

```python
"""Checks for the v19 side-shift seam, on the edited copy of build.py beside this file (cad/build.py).

Run:  python check_seam.py            (writes check_seam.json next to this file)
Each number is measured once on the solids the build functions return.
"""
import sys, json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'cad'))
import build as B                                    # module import: main() does not run
from manifold3d import Manifold
from cadlib import box, to_trimesh

P = B.P
out = {}


def vol(a, b):
    return max(0.0, float((a ^ b).volume()))


def solid(m):
    return Manifold(m.to_mesh())


def free_travel(moving, fixed, vec, limit, tol=0.002):
    """Largest t in [0, limit] for which moving, translated t*vec, still clears fixed (bisection)."""
    def hit(t):
        return vol(moving.translate([vec[0] * t, vec[1] * t, vec[2] * t]), fixed) > 1e-4
    if not hit(limit):
        return None                                   # free over the whole range
    lo, hi = 0.0, limit
    if hit(0.0):
        return 0.0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if hit(mid):
            hi = mid
        else:
            lo = mid
    return round((lo + hi) / 2, 3)


whole = B.frame()
a, b = [solid(m) for m in B.frame_halves(whole)]
a_nb, b_nb = [solid(m) for m in B.frame_halves(whole, bump=False)]
sl = solid(B.sled())
hc = solid(B.cartridge())
D = B.seam_dims()
shift = P['seam_shift_mm']
park_y = P['stop_inner_y_mm'] - P['sled_length_mm'] / 2
parked_b = sl.translate([0, park_y, 0])

out['dims_u_d'] = D
out['status'] = dict(a=str(a.status()), b=str(b.status()), a_volume_cm3=round(a.volume() / 1000, 2),
                     b_volume_cm3=round(b.volume() / 1000, 2), a_components=len(a.decompose()), b_components=len(b.decompose()))
bb = np.asarray(a.bounding_box()).reshape(2, 3)
out['half_a_bounds'] = np.round(bb, 3).tolist()

# 1 seated
out['seated_overlap_mm3'] = round(vol(a, b), 5)
out['seated_overlap_with_centred_sled_mm3'] = round(vol(a + b, sl), 5)
try:
    out['min_gap_a_to_b_mm'] = round(float(a.min_gap(b, 5.0)), 4)
except Exception as exc:                              # older manifold3d
    out['min_gap_a_to_b_mm'] = 'n/a: %s' % exc

# 2 free play of half A in half B from the locked position (bumps in place)
play = P['seam_play_y_mm']
out['free_play_locked'] = dict(
    pull_apart_minus_y=free_travel(a, b, (0, -1, 0), 3.0),
    slide_on_plus_x=free_travel(a, b, (1, 0, 0), 3.0),
    slide_back_minus_x_until_click_bump=free_travel(a, b, (-1, 0, 0), 3.0),
    slide_back_minus_x_without_bumps=free_travel(a_nb, b_nb, (-1, 0, 0), 12.0),
    lift_lands_touching=free_travel(a, b, (0, 0, 1), 5.0),
    drop_lands_touching=free_travel(a, b, (0, 0, -1), 5.0),
    lift_shoulders_touching=free_travel(a.translate([0, -(play - 0.01), 0]), b, (0, 0, 1), 5.0),
    drop_shoulders_touching=free_travel(a.translate([0, -(play - 0.01), 0]), b, (0, 0, -1), 5.0),
    lift_at_entry_offset=free_travel(a.translate([-shift, 0, 0]), b, (0, 0, 1), 40.0),
    pull_apart_at_entry_offset=free_travel(a.translate([-shift, 0, 0]), b, (0, -1, 0), 40.0),
    slide_past_entry_minus_x=free_travel(a_nb.translate([-shift, 0, 0]), b_nb, (-1, 0, 0), 3.0),
)

# 3 paths (overlap volume along the stated path, bare sled parked in half B)
fixed = parked_b + b
drop = [vol(a.translate([-shift, 0, float(z)]), fixed) for z in np.arange(0, 40.01, 1.0)]
close_y = [vol(a.translate([-shift, -float(g), 0]), fixed) for g in np.arange(0, 25.01, 0.5)]
slide = [vol(a_nb.translate([-float(x), 0, 0]), parked_b + b_nb) for x in np.arange(0, shift + 0.001, 0.25)]
slide_bump = [(round(float(x), 2), round(vol(a.translate([-float(x), 0, 0]), b), 3)) for x in np.arange(0, shift + 0.001, 0.25)]
out['paths'] = dict(
    lower_half_a_at_entry_offset=dict(samples=len(drop), max_overlap_mm3=round(max(drop), 5)),
    close_along_y_at_entry_offset=dict(samples=len(close_y), max_overlap_mm3=round(max(close_y), 5)),
    slide_to_lock_without_bumps=dict(samples=len(slide), max_overlap_mm3=round(max(slide), 5)),
    slide_to_lock_bump_interference_mm3=slide_bump,
)
# the mirror case: half B moved, sled parked in half A
drop_b = [vol(b.translate([shift, 0, float(z)]), sl.translate([0, -park_y, 0]) + a) for z in np.arange(0, 40.01, 2.0)]
out['paths']['lower_half_b_at_entry_offset'] = dict(samples=len(drop_b), max_overlap_mm3=round(max(drop_b), 5))

# 4 sled against the bosses and the seam: free side travel of the centred sled, and parking
out['sled'] = dict(
    side_travel_plus_x=free_travel(sl, a + b, (1, 0, 0), 2.0),
    side_travel_minus_x=free_travel(sl, a + b, (-1, 0, 0), 2.0),
    park_travel=round(park_y, 4),
    parked_end_to_seam_plane=round(P['stop_inner_y_mm'] - P['sled_length_mm'], 4),
    parked_sled_overlap_with_a_locked=round(vol(parked_b, a), 5),
    parked_sled_overlap_with_a_at_entry=round(vol(parked_b, a.translate([-shift, 0, 0])), 5),
    parked_sled_free_travel_toward_a_at_entry=free_travel(parked_b, a.translate([-shift, 0, 0]) + b, (0, -1, 0), 6.0),
    centred_sled_blocks_slide_back_overlap_mm3=round(vol(a_nb.translate([-2.0, 0, 0]), sl.translate([-0.4995, 0, 0])), 3),
)
# 4b grip left on the parked sled: does the sideways slide of the empty half hit it? (justifies 'both grips off')
grip_on = {}
for hp in P['hold_positions_mm']:
    g = B.at_hold(hc, -1, hp).translate([0, park_y, 0])        # grip A on the sled parked in half B
    vols = [vol(a_nb.translate([-float(x), 0, 0]), g) for x in np.arange(0, shift + 0.001, 0.5)]
    grip_on[str(hp)] = dict(max_overlap_mm3=round(max(vols), 3), first_blocked_offset_mm=next((float(x) for x, v_ in zip(np.arange(0, shift + 0.001, 0.5), vols) if v_ > 1e-3), None),
                            grip_face_past_seam_mm=round(-(park_y - hp - P['hold_terminal_face_local_y_mm']), 3))
out['grip_left_on_parked_sled_vs_slide'] = grip_on
# 4c sled pushed from park to centre with half A at the two ends of its locked play (click slack, stop)
sweep = solid(B.sled_sweep_y(park_y))                             # sled swept from centre to park in half B
out['sled_park_to_centre_overlap_mm3'] = {str(dx): round(vol(sweep, a.translate([dx, 0, 0]) + b), 4)
                                          for dx in (-out['free_play_locked']['slide_back_minus_x_until_click_bump'], 0.0,
                                                     out['free_play_locked']['slide_on_plus_x'])}

tm = to_trimesh(a)
v = tm.vertices
sel = v[(v[:, 2] > 16.5) & (np.abs(v[:, 1]) < 20) & (np.abs(v[:, 0]) < 60)]
out['sled']['boss_inner_face_abs_x'] = round(float(np.min(np.abs(sel[:, 0]))), 4)
out['sled']['flange_edge_abs_x'] = P['sled_base_width_mm'] / 2
out['sled']['boss_to_flange_gap'] = round(out['sled']['boss_inner_face_abs_x'] - P['sled_base_width_mm'] / 2, 4)
out['sled']['boss_to_channel_wall'] = round(out['sled']['boss_inner_face_abs_x'] - P['channel_lower_width_mm'] / 2, 4)

# 5 contact areas behind the stress numbers (projected area = overlap volume / push distance)
eps = 0.02
out['areas_mm2'] = dict(
    lands_in_compression=round(vol(a.translate([0, eps, 0]), b) / eps, 1),
    shoulders_in_tension_both_hooks=round(vol(a.translate([0, -(play + eps), 0]), b) / eps, 1),
    key_lifting_shoulders_touching=round(vol(a.translate([0, -(play - 0.01), P['seam_key_fit_z_mm'] + eps]), b) / eps, 1),
    stop_faces_plus_x=round(vol(a.translate([P['seam_hook_stop_gap_mm'] + eps, 0, 0]), b) / eps, 1),
)

# 6 sections: hook neck, shoulder block, finger (half A's own hook is on its -X boss, pocket on +X)
import trimesh
from shapely.geometry import box as sbox


from shapely.geometry import Polygon
from shapely.ops import unary_union


def section_xy(m, z):
    """Plan section of a Manifold at height z as a list of shapely polygons (holes cut out)."""
    outers, holes = [], []
    for ring in m.slice(float(z)).to_polygons():
        ring = np.asarray(ring, dtype=float)
        area = 0.5 * float(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))
        (outers if area > 0 else holes).append(Polygon(ring))
    g = unary_union(outers)
    if holes:
        g = g.difference(unary_union(holes))
    return list(g.geoms) if hasattr(g, 'geoms') else [g]


x0 = P['seam_boss_x_mm'][0]
secs = {}
for z in (0.1, 3.0, 9.5, 15.0, 18.9):
    polys = section_xy(a, z)
    u = unary_union(polys)
    # neck of half A's own hook: -X boss, crossing the seam; cut at Y = +4 (d = 4)
    neck = u.intersection(sbox(-(x0 + 40), 3.9, -(x0 - 1), 4.1))
    # shoulder block root in half A's +X boss: u from w to w+0.2, d 0..block_d
    blk = u.intersection(sbox(x0 + D['w'], -(D['block_d'] + 0.5), x0 + D['w'] + 0.2, 0.5))
    # finger: u = 18..18.2, d back_d-1 .. back_d+4
    fin = u.intersection(sbox(x0 + 18.0, -(D['back_d'] + P['seam_finger_thick_mm'] + 1.0), x0 + 18.2, -(D['back_d'] - 1.0)))
    wall = u.intersection(sbox(x0 - 1.0, -12.1, x0 + D['w'] + 0.01, -11.9))
    secs[str(z)] = dict(neck_width_x=round(neck.area / 0.2, 3), shoulder_block_depth_y=round(blk.area / 0.2, 3),
                        finger_thickness_y=round(fin.area / 0.2, 3), inboard_wall_width_x=round(wall.area / 0.2, 3))
out['sections_by_z'] = secs

(HERE / 'check_seam.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
```

`check_sections.py`:

```python
"""Plane-section properties behind the stress table (section 7), on the edited build copy. One run.

Writes check_sections.json. Rotations: [90,0,0] maps (x, y, z) to (x, -z, y), so slicing at level L cuts old Y = L
with slice coordinates (x, -z); [0,-90,0] maps (x, y, z) to (-z, y, x), so slicing at L cuts old X = L with slice
coordinates (-z, y).
"""
import sys, json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'cad'))
import build as B
from manifold3d import Manifold

P = B.P
D = B.seam_dims()
x0 = P['seam_boss_x_mm'][0]
w = D['w']
a = Manifold(B.frame_halves(B.frame())[0].to_mesh())


def section(m, rot, level):
    outers, holes = [], []
    for ring in m.rotate(rot).slice(float(level)).to_polygons():
        ring = np.asarray(ring, dtype=float)
        ar = 0.5 * float(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))
        (outers if ar > 0 else holes).append(Polygon(ring))
    g = unary_union(outers)
    return g.difference(unary_union(holes)) if holes else g


def props(g, window, axis):
    """window = (min0, max0, min1, max1) in slice coordinates; axis = slice coordinate the bending stress varies along."""
    g = g.intersection(sbox(window[0], window[2], window[1], window[3]))
    polys = [p for p in (list(g.geoms) if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1e-6]
    A = sum(p.area for p in polys)
    c = sum(p.centroid.coords[0][axis] * p.area for p in polys) / A
    I = 0.0
    for p in polys:
        p = orient(p, 1.0)
        for ring in [p.exterior] + list(p.interiors):
            r = np.asarray(ring.coords, dtype=float).copy()
            r[:, axis] -= c
            x, y, x2, y2 = r[:-1, 0], r[:-1, 1], r[1:, 0], r[1:, 1]
            q, q2 = (x, x2) if axis == 0 else (y, y2)
            I += float(np.sum((x * y2 - x2 * y) * (q * q + q * q2 + q2 * q2))) / 12.0
    u = unary_union(polys)
    lo, hi = u.bounds[axis], u.bounds[axis + 2]
    other = 1 - axis
    return dict(area_mm2=round(A, 1), centroid=round(c, 3), I_mm4=round(I, 1), extent_along_bending=[round(lo, 3), round(hi, 3)],
                extent_other=[round(u.bounds[other], 3), round(u.bounds[other + 2], 3)],
                S_min_mm3=round(I / max(c - lo, hi - c), 1), c_to_far_fibre=round(max(c - lo, hi - c), 3))


out = {}
# Hook neck (half A's own hook on its -X boss), plane Y = +4; bending varies along x.
out['neck_plane_y_plus4'] = props(section(a, [90, 0, 0], 4.0), (-(x0 + 40), -(x0 - 1), -40, 5), 0)
# Inboard wall of the +X pocket beside the cavity, plane Y = -12; window from the channel wall, and from X 40 (floor strip).
out['wall_plane_y_minus12_from_channel_wall'] = props(section(a, [90, 0, 0], -12.0), (P['channel_lower_width_mm'] / 2 - 1e-3, x0 + w + 0.01, -40, 5), 0)
out['wall_plane_y_minus12_from_x41p27_lip_edge'] = props(section(a, [90, 0, 0], -12.0), (P['channel_upper_width_mm'] / 2 - 1e-3, x0 + w + 0.01, -40, 5), 0)
out['wall_plane_y_minus12_from_x34p5_floor_strip'] = props(section(a, [90, 0, 0], -12.0), (34.5, x0 + w + 0.01, -40, 5), 0)
# Shoulder block root, plane X = x0 + w + 0.01; slice coordinates (-z, y); window Y -block_d..0; bending varies along y.
out['block_root_plane_x'] = props(section(a, [0, -90, 0], x0 + w + 0.01), (-40, 5, -(D['block_d'] + 0.01), 0.01), 1)
# Hook overhang root, plane X = x0 + u_n0 - 0.01 on half B's hook (in half A's +X pocket): use half B, Y -8..-16.
b = a.rotate([0, 0, 180])
out['overhang_root_plane_x'] = props(section(b, [0, -90, 0], x0 + D['u_n0'] - 0.01), (-40, 5, -(D['d1'] + 0.01), -(D['a'] - 0.01)), 1)
# Ridge root on that hook: plane Y = -(a - 0.01), window X x0+u_h0 .. x0+u_n0 (the free shoulder face), Z 6..13.
out['ridge_root_plane_y'] = props(section(b, [90, 0, 0], -(D['a'] - 0.05)), (x0 + D['u_h0'], x0 + D['u_n0'], -13, -6), 0)
# Click finger root, plane X = x0 + slot_u1 - 1.2 (just inboard of the slot's round end); window Y -(back_d+3)..-(back_d-0.1).
out['finger_plane_x'] = props(section(a, [0, -90, 0], x0 + D['slot_u1'] - 1.2), (-40, 5, -(D['back_d'] + 2.5), -(D['back_d'] - 0.01)), 1)
(HERE / 'check_sections.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
```

`check_ridge_root.py`:

```python
"""Ridge root area on half B's hook at plane Y = -7.95, split so the R 0.5 neck fillet sliver is not counted. One run.

[90,0,0] maps (x, y, z) to (x, -z, y): slicing at level L cuts old Y = L, slice coordinates (X, -Z).
"""
import sys, json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'cad'))
import build as B
from manifold3d import Manifold

D = B.seam_dims()
x0 = B.P['seam_boss_x_mm'][0]
b = Manifold(B.frame_halves(B.frame())[0].to_mesh()).rotate([0, 0, 180])
outers, holes = [], []
for ring in b.rotate([90, 0, 0]).slice(-(D['a'] - 0.05)).to_polygons():
    ring = np.asarray(ring, dtype=float)
    ar = 0.5 * float(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))
    (outers if ar > 0 else holes).append(Polygon(ring))
g = unary_union(outers)
g = g.difference(unary_union(holes)) if holes else g
xa, xn = x0 + D['u_h0'], x0 + D['u_n0']
out = {
    'window_X_52p7_58p7_Z_6_13_as_before': round(g.intersection(sbox(xa, -13, xn, -6)).area, 2),
    'window_X_52p7_58p7_Z_7_12_ridge_band': round(g.intersection(sbox(xa, -12, xn, -7)).area, 2),
    'window_X_52p7_58p3_Z_6_13_no_fillet': round(g.intersection(sbox(xa, -13, xn - 0.4, -6)).area, 2),
    'Z_extent_in_X_52p7_58p3': [round(-v, 3) for v in g.intersection(sbox(xa, -13, xn - 0.4, -6)).bounds[3:0:-2]],
}
(HERE / 'check_ridge_root.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
```

`check_print.py`:

```python
"""Print-mesh numbers for section 5 and 9, on the STL the build copy exported (print\\compact_frame_a.stl). One run."""
import json
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent
pm = trimesh.load(str(HERE / 'print' / 'compact_frame_a.stl'))
am = trimesh.load(str(HERE / 'assembly' / 'compact_frame_a.stl'))
out = {}
ext = pm.extents
out['extents_mm'] = np.round(ext, 3).tolist()
out['margin_each_side_mm'] = dict(x=round((256 - ext[0]) / 2, 3), y=round((256 - ext[1]) / 2, 3))
out['watertight'] = bool(pm.is_watertight)
out['components'] = len(pm.split(only_watertight=False))
out['volume_cm3'] = round(float(pm.volume) / 1000, 2)
out['mass_g_at_1p27_g_cm3_solid'] = round(float(pm.volume) / 1000 * 1.27, 1)
out['same_shape_as_half_b'] = None
bm = trimesh.load(str(HERE / 'print' / 'compact_frame_b.stl'))
out['same_shape_as_half_b'] = dict(volume_diff_mm3=round(abs(float(bm.volume) - float(pm.volume)), 4),
                                   extents_b=np.round(bm.extents, 3).tolist())
n = pm.face_normals
ar = pm.area_faces
zc = pm.triangles_center[:, 2]
down = n[:, 2] < -1e-6
ang = np.degrees(np.arcsin(np.clip(np.hypot(n[:, 0], n[:, 1]), 0, 1)))   # 0 = flat ceiling, 90 = wall
out['bed_contact_area_mm2'] = round(float(ar[down & (zc < 1e-3) & (ang < 1)].sum()), 1)
off = down & (zc > 0.21)
flat = off & (ang < 1.0)
out['flat_ceiling_area_off_bed_mm2'] = round(float(ar[flat].sum()), 1)
out['down_faces_shallower_than_44deg_off_bed_mm2'] = round(float(ar[off & ~flat & (ang < 44.0)].sum()), 1)
lv = {}
cx, cy = pm.bounds[:, 0].mean(), pm.bounds[:, 1].mean()
acx, acy = am.bounds[:, 0].mean(), am.bounds[:, 1].mean()
for c_, a_ in zip(pm.triangles_center[flat], ar[flat]):
    k = str(round(float(c_[2]), 2))
    d = lv.setdefault(k, dict(area_mm2=0.0, x=[1e9, -1e9], y=[1e9, -1e9]))
    d['area_mm2'] += float(a_)
    X, Y = float(c_[0] - cx + acx), float(c_[1] - cy + acy)                     # back to assembly coordinates
    d['x'] = [min(d['x'][0], X), max(d['x'][1], X)]
    d['y'] = [min(d['y'][0], Y), max(d['y'][1], Y)]
out['flat_ceilings_by_z_assembly_xy'] = {k: dict(area_mm2=round(v['area_mm2'], 1), x=np.round(v['x'], 1).tolist(), y=np.round(v['y'], 1).tolist()) for k, v in sorted(lv.items(), key=lambda kv: float(kv[0]))}
# thumb wall first-layer width (assembly mesh, section at Z 0.1, X 80, the wall's Y extent)
sec = am.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1])
if sec is not None:
    pts = [np.asarray(e) for e in sec.discrete]
    polys = [Polygon(p[:, :2]) for p in pts if len(p) > 3]
    u = unary_union([p.buffer(0) for p in polys])
    for x_probe in (80.0, -80.0):
        line = sbox(x_probe - 0.01, -133.5, x_probe + 0.01, -122.5)
        out['thumb_wall_first_layer_width_at_x%+.0f_mm' % x_probe] = round(u.intersection(line).area / 0.02, 3)
(HERE / 'check_print.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1))
```

## 10. Not checked

- Nothing printed or sliced (no Bambu Studio run). Fits as printed are calculated from the verified deviation band
  (wall growth 0.05 to 0.15 mm per face, first-layer foot up to 0.15 mm), not simulated or measured.
- Stresses: the section properties and contact areas are measured, but the loads, lever arms and formulas (beam
  theory, peak shear 1.5 x mean) are hand calculations. Not calculated: stress concentration at the R 0.5 and R 1.5
  fillets (peaks perhaps 1.5 to 2 times nominal at the block root, overhang root and neck root: an estimate), and
  shear lag in the inboard wall (14.4 MPa assumes the lip and floor beside it share the load; 30.6 if they did not).
- The load cases T 1000 N, C 1000 N and V 300 N are design values (T and C from K-07's verified range); V is an
  assumption, not a measured hand force.
- Click and finger: E 2000 MPa, friction 0.3, a plain cantilever; the click force and feel are not measured.
- Warp, shrink difference between the halves, and whether a bowed half springs flat when joined.
- Wear of the click, shoulders and ridges over many openings; PETG creep under a long hold.
- A vertical step at the seam as the sled crosses it (the halves can shift up to 0.61 mm vertically in tension when
  lifted off the table), and how the 0.5 mm plan lead-ins guide a moving sled: not modelled. On a table both halves
  stand on the same surface.
- Sled-limited vertical shear and hinge with the sled centred (v18: 0.90 mm, 0.70 degrees) were not re-measured;
  the channel's Z geometry is unchanged.
- Grips: only the seam-side grip on a sled parked in half B (four settings) was checked against the slide; the
  parking-side grip claim is calculated from the 2.0 mm win-to-park gap.
- The v18 checks outside the seam (grips, reach, cartridge paths) pass in the build copy; whether they measure what
  they claim is the docs_checks area and was not reviewed.
- The 2.0 mm backup clearance's effect on the win stop (palm wall and terminal grip carry it alone up to 2.0 mm).
- The pinch at the open bay beside each hook during the slide apart was not assessed against a finger.

## 11a. Changed approved features

| feature | old | new | why | cluster |
|---|---|---|---|---|
| low flat upright thumb faces | flat face Y 133, X 56.5 to 115.5, Z 1.5 to 12.5 (1.5 mm round on the bottom edge) | same place and width, flat from Z 0 to 12.5 (bottom edge square) | the rounded bottom edge overhangs the first layer by 0.36 mm and leaves the thumb tips 8.05 mm of bed contact where the print most needs it | K-09, K-05 |

## 11b. Needs the user's decision

None. (Both grips coming off to open the frame is a cost, not an approved feature: section 8.)

## 12. Risks and first-print tests

**Seam coupons** (print these first, with the halves' settings): pocket coupon = half A `^ box(40, 90, -30, 0.5, -1, 20)`;
hook coupon = half B `^ box(40, 90, -17, 30, -1, 20)` (cadlib `box(x0, x1, y0, y1, z0, z1)`, assembly coordinates).
Together they are one complete joint: half B's +X hook in half A's +X pocket, with the channel side, lip and floor
to X 40. The real half's floor continues inboard, so the coupon's inboard wall is no stronger than the real one.

| risk | what shows it | first-print test |
|---|---|---|
| slide stiff or jammed (more than about 0.3 mm growth per face, or stringing in the bay) | the hook does not drop into the bay at the 7 mm offset, or the slide needs force before the click | coupons: enter at the offset, slide to the stop, 50 cycles; expect a light drag, a click just before the stop, a hard stop |
| seam slack outside its range | land gap with the coupons pulled apart by hand outside 0.1 to 0.5 mm (CAD 0.7) | coupons: feeler gauge at the inboard land |
| vertical play larger than calculated | more than about 0.6 mm (pulled apart) or 1.1 mm (pushed together) of lift at the seam | coupons: hold one, lift the other at the seam, dial or feeler |
| click too weak (half drifts sideways with the sled parked) or too stiff, finger root whitening | no clear detent, or whitening at X 77 to 78 | coupons: slide back by hand 50 times; look at the finger root |
| skin or strings across the 2 mm finger slot or the 0.8 mm tip gap | finger does not move when pressed | clear the slot with a blade; press the finger: about 1 mm of travel with light force (13 N/mm calculated) |
| inboard wall beside the cavity, block root or neck root yields under a hand-held pull (the least certain stress: 14.4 MPa counting lip and floor, 30.6 as a bound) | whitening at X 52.5, Y -7 to -16, at the cavity corner or at the neck's inboard root; land gap with the halves pulled apart grown by more than 0.1 mm | full frame: two adults play 10 hard rounds holding the device off the table (the case that puts the seam in tension, K-07), then look and measure. If it whitens, raise seam_hook_wall_u_mm to 7.0 (boss to X 84.5, bed fit unchanged; wall 12.3 MPa with lip and floor, 22.2 alone, calculated) |
| seam corners lift (warp) | a 0.3 mm feeler slides under a seam-boss corner of a half lying on a flat surface | each printed half, before trimming the ears |
| step at the seam catches the sled | the sled catches when pushed across | full frame on a table: push the bare sled across 10 times each way, then with grips at each reach setting |
| fingers pinched in the open bay beside each hook as the halves slide apart (7.5 mm closes to 0.5 mm) | none needed | hold the halves by their palm blocks (take-apart step 3); hands_table to assess |
| click finger breaks | none needed | the seam still holds in Y and Z; only the sideways hold with the sled parked is lost (the centred sled still blocks the slide in play) |
