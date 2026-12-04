# Frame seam, print first (`frame_seam_print_first`)

Area `frame_seam`, clusters K-01 to K-09. Angle: start from how each half prints in PETG on a Bambu 0.4 mm nozzle printer, then show the joint works by hand and is strong enough. Written to `BRIEF.md`, `DESIGNER.md` and `ADDENDUM.md` (fix everything; the skeptics' verified numbers are used where they differ from the reviewers').

Conventions used below.

- `build.py:<n>` is line n of v18's `v18\cad\build.py` (read only). `copy:<n>` is line n of the edited copy, `v19\review\panel\work\frame_seam_print_first\cad\build.py` (its full diff against v18 is in section 9).
- X is across, Y is along the pull (half A negative, half B positive), Z is up. The seam plane is Y = 0. Coordinates are for the +X side; the -X side is its mirror.
- "Measured" means read off the meshes of the edited copy by the named script in the scratch folder `v19\review\panel\work\frame_seam_print_first\` (`measure.py`, `measure2.py`) or by the copy's own build (`checks.json`). "Calculated" means by hand.
- Print deviations (verified, `verify\SUMMARY.md` K-25 and `verify_C5.md`): wall growth g = 0.05 to 0.10 mm per face on a decent PETG print, 0.15 on a poor one; residual first-layer foot e after Bambu's compensation 0 to 0.15 mm per face, layer 1 only. "Typical / poor" below means g = 0.10 / 0.15. The as-printed section checks in section 9 used a larger foot (0.20 / 0.30 mm, the as-printed review's figure), so they are on the safe side.

## 1 Concept

1. Both halves print flat, table face on the bed, as in v18. Every new seam face is vertical or at 45 degrees; nothing at the seam needs support and nothing bridges.
2. Half A carries one square-shouldered hook per side; half B has a through socket for it. Gaps are typed per face for what the face does: 0.45 mm sideways, 0.70 mm at the pull-apart shoulder, 0.90 mm at the tip. They survive 0.15 mm of growth per face.
3. The halves touch on two boss pads only (9.0 x 17.2 mm each); every other seam face stands back 0.2 mm per half. Every bed-side seam edge has a 0.8 mm x 45 degree chamfer (after 0.15 mm of growth and the verified 0.15 mm foot, 0.40 mm of its set-back is left on layer 1); the socket tops have a 1.0 mm lead-in.
4. The outboard wall of each socket is a 2.0 mm snap arm that flexes in the layer plane; its 45 degree ridge sits in a V groove low on the hook. It holds the halves together vertically at every sled position and with no sled, with no preload at rest. Click and release: 22 to 26 N for the pair (calculated).
5. The boss inner face is derived from the channel wall (+0.631 mm, X 47.000), so a boss cannot be typed into the sled's path again.
6. The bare sled stops on the palm wall: it parks 1.787 mm clear of the seam, and the channel no longer depends on the win travel.
7. For bed adhesion every bottom edge of the thumb wings is square, thumb wall included (a changed approved feature, section 11), and each print STL carries four one-layer ears, two of them at the seam bosses.
8. Strength: on a table the seam is in compression (verified, K-07) and the pads carry it at 3.2 MPa. Off the table the hooks carry 1000 N of seam tension at 13.7 MPa or less, all in-plane; the extreme hand-held case misses the 17 MPa target by up to 1.8 MPa on a conservative section (section 7).

## 2 Parameters

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| `seam_boss_x_mm` | [46.0, 70.0], typed (`build.py:59`) | derived (`copy:78`): [`channel_lower_width_mm`/2 + `seam_boss_channel_clear_mm`, `seam_key_out_x_mm` + `seam_fit_x_mm` + `seam_arm_thickness_mm`] = [47.000, 73.4] | The inner face follows the channel and cannot be typed inside it. The outer face follows the snap arm. | K-02, K-06 |
| `seam_boss_channel_clear_mm` | none (the boss stood 0.369 inside the channel) | 0.631 | Puts the boss face 0.631 mm outboard of the channel wall, more than the 0.45 mm the halves can shift sideways. | K-02 |
| `seam_boss_half_y_mm` | 18.0 (both halves) | 18.0 (half A only) | Unchanged. | - |
| `seam_boss_half_y_b_mm` | none (18.0) | 28.0 | Half B's boss has to reach past the snap arm's root at Y 25. | K-03 |
| `seam_tooth_centres_x_mm`, `seam_tooth_neck_half_mm`, `seam_tooth_head_half_mm`, `seam_tooth_reach_mm`, `seam_fit_mm` | [58.0], 4.0, 8.0, 6.0, 0.2 (`build.py:62-63`) | deleted | The tapered tooth is replaced by a square-shouldered hook. | K-01 |
| `seam_key_out_x_mm` | none | 70.95 | The hook's straight outboard face. Puts the socket's inboard wall at X 53.5, which leaves 7.131 mm of guide wall beside the socket in half B. | K-01, K-06 |
| `seam_key_neck_w_mm` | none (tooth neck 10.0 at the seam) | 12.0 | Neck section for the hook load with its 8.975 mm offset. | K-06, K-07 |
| `seam_key_head_over_mm` | none | 5.0 | Head overhang toward the channel; gives 2.45 mm of flat-on-flat shoulder after the corner radii. | K-01, K-06 |
| `seam_key_neck_len_mm` | none | 7.0 | With the shoulder fit, leaves a 6.3 mm jaw in half B. | K-06 |
| `seam_key_head_len_mm` | none | 7.0 | Depth of the head ear. | K-06 |
| `seam_fit_x_mm` | 0.2 as `seam_fit_mm` (0.09 to 0.18 measured by the reviews) | 0.45 | Sideways faces: 0.25 / 0.15 as printed (typical / poor). A shrink difference of 0.38 / 0.23 percent between the halves would be needed to use it up across the 130 mm between the hooks. | K-01, K-05 |
| `seam_fit_shoulder_mm` | none (0.21 mm of slack came from the taper) | 0.70 | Shoulder gap plus butt gap (0); four faces grow, so it must exceed 4 x 0.15 = 0.60. Pull-apart slack as printed 0.50 / 0.30 / 0.10 at g = 0.05 / 0.10 / 0.15. | K-01, K-05 |
| `seam_fit_tip_mm` | 0.2 | 0.90 | The tip is never a contact face. | K-01 |
| `seam_face_relief_mm` | 0 (1036 mm2 coincident) | 0.2 per half | Every seam face except the two boss pads stands back, so the contact is where it was designed. | K-01 |
| `seam_bed_chamfer_mm` | 0 | 0.8 | Bed-edge relief on every seam edge: layer 1 is set back 0.7, layer 2 0.5, layer 3 0.3, layer 4 0.1. After 0.15 growth and the verified 0.15 foot, 0.40 of layer 1's set-back is left (section 5), so a first layer squashed by a low Z offset still clears. | K-01, K-25 |
| `seam_socket_lead_in_mm` | 0 | 1.0 | 45 degree lead-in on the top edges of the socket and of half B's pads. | K-01 |
| `seam_key_top_chamfer_mm` | 0 | 0.6 | Top edges of the hook and of half A's pads; lead-in when half B is the one lowered. | K-01, K-46 |
| `seam_mouth_relief_mm` | none | 0.6 | Eases the channel's own edges at the seam, so a step of up to 0.45 mm between the halves cannot catch the sled. | K-03, K-08 |
| `seam_arm_thickness_mm` | none | 2.0 | Snap arm thickness. Force goes with its cube. | K-03 |
| `seam_arm_root_y_mm` | none | 25.0 | Arm length: 21.4 mm from root to ridge centre. | K-03 |
| `seam_arm_tip_gap_mm` | none | 0.6 | The arm stops 0.6 mm short of the seam plane; never a contact. | K-03 |
| `seam_arm_slot_mm` | none | 1.4 | Frees the arm from the boss between the socket and the root. Wide enough to print as a clean slot (about 1.1 mm as printed). | K-03 |
| `seam_ridge_height_mm` | none | 1.2 | Ridge on the arm. The arm must move 1.2 - 0.45 = 0.75 mm in CAD (0.95 typical as printed) for the hook to pass. | K-03 |
| `seam_ridge_centre_z_mm` | none | 3.2 | Low, so half A drops freely until the last 2.7 mm. On a layer boundary, so the ridge slices symmetrically. | K-03 |
| `seam_ridge_tip_flat_mm` | none | 0.3 | Blunt tip, one and a half layers. | K-03 |
| `seam_ridge_y_mm` | none | [1.6, 5.6] | Ridge 4.0 mm long near the arm's tip. | K-03 |
| `seam_groove_vertical_gap_mm` | none | 0.45 | The groove is the ridge plus 0.45 mm vertically (0.318 square to the flank): 0.218 / 0.118 / 0.018 as printed at g = 0.05 / 0.10 / 0.15, so no preload at rest. | K-03, K-08 |
| `seam_groove_start_y_mm` | none | 1.0 | Groove and cams start 1.0 mm from the seam plane, so the neck root keeps its full section. | K-03 |
| `seam_cam_chamfer_mm` | none | 1.4 | Cam on the hook's bottom and top outboard edges. Larger than the largest arm deflection, 1.20 mm. | K-03 |
| `brim_ear_diameter_mm`, `brim_ear_height_mm` | none | 12.0, 0.2 | Hold-down ears, in the print STL only; positions typed at `copy:211` (section 3.3). | K-05 |
| `stop_inner_y_mm` | `sled_length_mm`/2 + `travel_each_mm` + `backup_stop_clearance_mm` = 110.287 (`build.py:83`) | = `palm_front_y_mm` = 111.787 (`copy:99`) | The bare sled stops on the palm wall. The channel is no longer tied to the win travel. | K-04 |
| `backup_stop_clearance_mm` | 0.5, typed (`build.py:17`) | derived (`copy:100`) = `stop_inner_y_mm` - `sled_length_mm`/2 - `travel_each_mm` = 2.000 | Follows from the line above. | K-04 |
| `sled_park_clearance_mm` | none (0.287, unnamed) | derived (`copy:101`) = `stop_inner_y_mm` - `sled_length_mm` = 1.787; the build asserts 1.5 or more (`copy:664`) | Names the margin and checks it. | K-04 |
| `channel_length_mm` | 220.574 | 223.574 (`build.py:84`, unchanged line) | Follows from `stop_inner_y_mm`. | K-04 |
| `stop_top_z_mm` | 10.0 | deleted | The backup stop block is gone. | K-04 |
| thumb wall, typed at `build.py:127` | `rounded_block(55,117,123,133,0,14,1.5,32)`: bottom edge rounded 1.5 | starts at Z -1.5 and is cut off at Z 0 (`copy:245`) | Square bottom edge: first layer 10.0 mm wide instead of 8.05 (measured); the flat thumb face runs down to the bed. Changed approved feature, section 11. | K-09, K-05 |
| brace and root block, typed at `build.py:129-131` | start at Z 0 with every edge rounded 2 mm | start at Z -2 and are cut off at Z 0 (`copy:247-249`) | Square bottom edges: the first layer has their full width. | K-09, K-05 |
| thumb face check, `build.py:300` and `build.py:312` | flat face checked from Z 1.5 to 12.5, height 11 | from Z 0 to 12.5, height 12.5 (`copy:428`, `copy:440`) | Follows the square bottom edge; the check passes on the copy. | K-09 |

Unchanged and relied on: `channel_lower_width_mm` 92.738, `channel_upper_width_mm` 82.545, `floor_thickness_mm` 5.0, `guide_lip_bottom_z_mm` 9.9, `guide_top_z_mm` 16.0, `seam_boss_top_z_mm` 19.0, `sled_length_mm` 110.0, `palm_front_y_mm` 111.787, `travel_each_mm` 54.787, `frame_main_width_mm` 114.0.

Numbers typed inside the new functions rather than named: the plan corner radii (`copy:125` for half A, `copy:131` for half B), half A's boss running 2.0 mm past the hook tip and half B's boss starting 1.0 mm behind the seam (`copy:169-170`), the ear positions (`copy:211`), and the 0.01 mm overlaps between chamfer slabs (`copy:145`).

## 3 New and changed features

### 3.1 Half A, `compact_frame_a`

- **Seam boss.** X 47.0 to 73.4, Y -18.0 to 0, Z 0 to 19, corner radius 2. (v18: X 46.0 to 70.0.)
- **Hook**, one per side, growing out of the boss across the seam, Z 0 to 19.
  - Neck: X 58.95 to 70.95 (12.0 wide), Y 0 to 7.0.
  - Head: X 53.95 to 70.95 (17.0 wide), Y 7.0 to 14.0. The 5.0 mm overhang points toward the channel.
  - Shoulder (the face that stops the halves being drawn apart): the plane Y = 7.0, facing the seam, flat from X 54.75 to 57.95.
  - Outboard face: one plane at X 70.95 from the seam to the tip.
  - Plan radii: neck root 1.5 at (58.95, 0) and 1.0 at (70.95, 0); inside corner under the head 1.0 at (58.95, 7.0); head corners 0.8 at (53.95, 7.0), 1.5 at (53.95, 14.0) and 1.5 at (70.95, 14.0).
- **Detent on the hook's outboard face**, from Y 1.0 to the tip.
  - V groove: apex at X 69.6, Z 3.2; opening on the face from Z 1.85 to Z 4.55; both flanks at 45 degrees.
  - Cam chamfers 1.4 mm x 45 degrees on the bottom edge (Z 0 to 1.4) and the top edge (Z 17.6 to 19).
- **Butt pad.** The plane Y = 0, X 47.0 to 57.45, Z 0.8 to 18.4.
- **Relieved seam faces.** For X under 47.0 (floor Z 0 to 5, the inner 0.631 mm of the guide wall, the lip) the seam face is at Y = -0.2.
- **Edges.** 0.8 mm x 45 degree chamfer on the bed edge of the whole seam outline (pads, neck, head, relieved faces); 0.6 mm x 45 degrees on its top edge.

### 3.2 Half B, `compact_frame_b`

- **Seam boss.** X 47.0 to 73.4, Y 0 to 28.0, Z 0 to 19, corner radius 2 at Y 28. (v18: X 46.0 to 70.0, Y 0 to 18.)
- **Socket**, one per side, cut right through, Z 0 to 19.
  - Neck slot: X 58.5 to 71.4, Y 0 to 6.3.
  - Pocket: X 53.5 to 71.4, Y 6.3 to 14.9.
  - Jaw (the part of half B the hook's shoulder bears on): X 53.5 to 58.5, Y 0 to 6.3; its bearing face is the plane Y = 6.3, flat from X 54.5 to 57.2.
  - Plan radii: 2.5 at (58.5, 0); 1.3 at (58.5, 6.3); 1.0 at (53.5, 6.3); 1.5 at (53.5, 14.9); 0.6 at (70.0, 14.9).
- **Snap arm**: the socket's outboard wall. X 71.4 to 73.4 (2.0 thick), Y 0.6 (tip) to 25.0 (root), Z 0 to 19. Freed from the boss by a slot X 70.0 to 71.4, Y 14.9 to 25.0, with a 0.69 radius end. Tip corner radius 0.5. Outboard of it is free air.
- **Ridge** on the arm's inner face: Y 1.6 to 5.6; base Z 1.85 to 4.55 at X 71.4; tip flat at X 70.2, Z 3.05 to 3.35; both flanks at 45 degrees. The tip stands 0.75 mm inside the plane of the hook's outboard face.
- **Butt pad.** The plane Y = 0, X 47.0 to 56.0, Z 0.8 to 18.0.
- **Relieved seam faces.** For X under 47.0 the seam face is at Y = +0.2.
- **Edges.** 0.8 mm x 45 degree chamfer on the bed edge of the whole seam outline (pads, jaw, socket, slot, arm inner face and tip, relieved faces); 1.0 mm x 45 degree lead-in on its top edge.

### 3.3 Both halves

- **Fits, seated** (measured, `measure.py`): sideways 0.45 mm on both sides of the neck and on the head's inboard side; shoulder 0.70; tip 0.90; pads 0; arm tip to half A 0.60; floors, walls and lips 0.40 apart (0.2 per half).
- **Channel mouth.** The floor's top edge, the guide wall faces and the lip's underside and inner face are eased 0.6 mm x 45 degrees over the 0.6 mm next to each relieved seam face (Y 0.2 to 0.8), in three 0.2 mm steps.
- **Backup stop block removed** (v18: X -46.369 to 46.369, Y 110.287 to 120.4, Z 4.8 to 10, `build.py:113-116`). The channel floor now runs flat to the palm block's inner wall at Y 111.787, which is the bare sled's stop. The grip face still meets that wall first at every setting (2.0 mm before the sled would, at reach 90).
- **Wing bottom edges.** The thumb wall, the diagonal brace and the root block are each built from one edge radius under the bed (Z -1.5, -2, -2) and cut off at Z 0: square bottom edges, full width on the first layer (thumb wall 10.0 mm at X 90, Y 123 to 133, at Z 0.1 and at Z 1.6, measured). Top and vertical edges keep their radii (1.5 mm on the wall, 2 mm on the brace and root). The flat thumb face keeps its place (Y 133, X 58 to 115.5) and now runs from Z 0 to 12.5.
- **Brim ears**, print STL only: discs 12 mm across and 0.2 mm high, four per half, mirrored in X (measured, `measure2.py`).
  - Half A: (115, -128) under each thumb wall tip, 71.6 mm2 of the disc on the wall; (76.4, -6.5) at each boss's seam corner, 3 mm over the boss's outer face, 22.1 mm2 on the part, 0.5 mm short of the seam plane.
  - Half B: (115, 128) under each thumb wall tip, 71.6 mm2 on the wall; (64.0, 32.0) on each boss's far end face (Y 28), 12.4 mm2 on the part. Not at the boss's outer corner: a disc there reaches the bed chamfer of the slot behind the snap arm and would bridge it (it also made the print mesh non-watertight on the first try, section 9).
  - No disc touches the seam plane, a socket, the slot, a snap arm's inner face or any mating face (0.0 mm2 in every keep-out zone, measured). The assembly STLs do not have them.

## 4 Clusters

| K-id | severity | resolved | how, in one line | depends on an in-doubt claim (which) |
|---|---|---|---|---|
| K-01 | critical | yes | Square-shouldered hook with gaps typed per face (0.45 / 0.70 / 0.90), contact on two relieved boss pads only, 0.8 mm bed chamfers and a 1.0 mm lead-in: no overlap seated, on the way down, or as printed at +0.15 per face with a 0.3 mm foot (measured). | K-25 (overstated, verified): the chamfer is sized above the verified foot, so a smaller foot needs no change. K-07 (confirmed): the 0.30 mm of typical pull-apart slack is accepted because the seam is in compression in play. |
| K-02 | critical | yes | Boss inner face derived at the channel wall + 0.631 = X 47.000; 0.001 mm3 of frame inside the lower channel and 0.5 mm of sled side travel (measured); the build now measures both instead of typing them. | none |
| K-03 | major | yes | Two snap ridges on half B's arms sit in grooves on half A's hooks: a vertical lock at every sled position and with no sled (4.455 mm3 blocking a 1.5 mm lift with no sled, measured); release 22 to 26 N (calculated) against 4.2 N hanging. After an accidental unclick the hooks still hold the halves along the pull until they are 19 mm apart vertically. | none. Needs the user's decision 1 (whether an integral snap counts as a fastener). |
| K-04 | major | yes | `stop_inner_y_mm` = `palm_front_y_mm`: the parked sled ends 1.787 mm inside its half (measured); as printed its end stays 1.34 / 1.19 mm inside the seam plane and 1.64 / 1.54 mm from the other half's nearest face (typical / poor, verified 0.15 mm foot; calculated as 1.787 - 3g - e, plus the 0.2 mm relief and 2g of pad stand-off less g), so the sled may sit about 1.2 mm short of its stop and the frame still opens and closes. Derived, named and asserted at 1.5 or more. | none |
| K-05 | major (in doubt; verified: lift credible, major for the seam end only) | yes, with a first-print test | Fixes built in: ears at the seam corners of half A and the boss ends of half B, square wing bottoms (first layer 18,552 / 17,957 mm2, measured), a 0.45 mm sideways fit that needs a 0.23 to 0.38 percent shrink mismatch to close, and a 0.70 mm pull-apart window that closes only from 0.17 to 0.29 mm of seam-end lift at typical growth, both seam ends lifted alike (calculated with verify_C5's warp model). Beyond that, pressing the seam flat closes it (about 30 N per further 0.1 mm for each lifted seam end, calculated). Only a print measures the lift. | K-05 itself: if the seam end stays flat the ears are merely cheap insurance; if it lifts more than about 0.3 mm on a poor print, assembly needs firm pressing (section 13, test 2). |
| K-06 | minor | yes | The outboard socket wall is no longer a load path (it is the snap arm, and the hook's outboard face is straight); the tension goes through the inboard jaw into 7.131 mm of guide wall, the lip and the floor at 13.7 MPa at 1000 N of seam tension (calculated). | K-07: it is loaded only off the table. |
| K-07 | minor (in doubt; verified: confirmed) | yes | Verified: with both palms loaded the seam is in compression equal to the smaller pull, carried by the pads at 3.2 MPa; the hooks are unloaded on a table. The hooks are still sized for the cases the skeptics name (a hand with no net weight on its half: at most 0.44 of the pull; hand-held: up to 1.38 of the pull for this geometry), section 7. The build's figure is renamed `bearing_at_1000N_MPa`. | K-07 (confirmed): the pads-only contact and the 0.30 mm slack rely on it. |
| K-08 | minor | partly | Vertical shear is held by the ridges at every sled position, with or without the sled: 0.45 mm each way in CAD, 0.17 each way at typical growth (0.31 / 0.03 at g = 0.05 / 0.15). The hinge is not reduced: with the sled across the seam it stays at v18's 0.9 degrees; with the sled parked it is 1.0 degree at typical growth (0.33 to 1.7 over the verified g band). Reducing it needs a tighter shoulder, which would close the print window that K-01 and K-05 need. | none |
| K-09 | minor | yes | Thumb walls, braces and root blocks all square at the bed: first layer at the thumb tip 10.0 mm instead of 8.05, and no down-facing face below Z 2 anywhere on the wings (measured; v18 had 1,190.8 mm2 there). The thumb face now starts at Z 0: changed approved feature, section 11. | none |

Clusters of other areas that this design touches: K-25 (the seam's share of bed-edge relief is done here, 0.8 mm), K-46 (seam edges and skin: the 0.4 mm slot across floors, walls and lips cannot close below 0.4 mm because the pads stop it, so it cannot nip; the boss tops have a 0.6 + 1.0 mm V at the seam; pull-apart slack 0.30 mm at typical growth, under the skeptics' 0.5 mm skin estimate), K-49 (hand steps rewritten; opening with one grip left on is measured clear on this design), K-39 (pad pockets must stay out of the seam zone), K-13 (lip not changed), K-35 (stop nose independent of this design).

## 5 Printing

**Orientation.** Each half flat, table face (Z = 0) on the bed, Z up, as `print_copy()` exports it. The 234 mm across the thumb walls lies along the bed's X. The pull stays in the layers. Both halves print the same way up, so their layers line up at the seam.

**Bed contact** (measured, `measure2.py`, section at Z 0.1). Half A 18,552 mm2, 18,816 mm2 with ears. Half B 17,957 mm2, 18,241 mm2 with ears. (v18: 17,768 and 17,446 mm2 by slice, P-08.)

**Supports.** None on any seam feature. If sled_grips keeps a support under the guide lip (K-13), block supports from X 46 to 75 on each side for Y -19 to 29, so none lands in a socket, a slot or under a ridge.

**Steepest overhang and longest bridge** (measured, `measure.py` within 32 mm of the seam; `measure2.py` elsewhere).

- No down-facing face within 32 mm of the seam lies between 1 and 44.9 degrees from horizontal. The shallowest sloping face is at 45.0 degrees: the hook's bottom cam and the groove's upper flank (97.4 mm2 on half A) and the underside of the ridges (13.6 mm2 on half B).
- The flat down-facing faces near the seam are layer steps, not overhangs over air: the bed chamfers are modelled as 0.2 mm slabs, each 0.2 mm wider than the one below (0.1 mm for the last), at Z 0.2, 0.4, 0.6 and 0.8. An overhang audit by face normal will count them (half A 38.3 mm2 per step, half B 51.6 mm2).
- The channel mouth relief puts three steps 0.2 mm long on the lip's underside at Z 10.0, 10.2 and 10.4 (2.04 mm2 each, per half).
- Away from the seam there is no down-facing face below Z 2 on either half (0.0 mm2): the rounded wing bottoms are gone.
- No bridge is added. The frame's worst overhang is still the flat lip underside at Z 9.9 (5.1 mm, from v18): that is K-13 and belongs to sled_grips.

**Bed-side mating edges and their relief.** "Left" is what remains of the first layer's set-back after 0.15 mm of growth and a 0.15 mm residual foot (poor case, verified band), and after F's 0.3 mm foot (the as-printed review's worst).

| edge on the bed | part | relief | first layer set back | left, verified foot 0.15 / F's foot 0.30 (calculated) |
|---|---|---|---|---|
| butt pads | A and B | 0.8 mm x 45 degrees | 0.7 mm (0.5 on layer 2) | 0.40 / 0.25 mm |
| hook neck, shoulder, head, tip | A | 0.8 mm x 45 degrees | 0.7 mm | 0.40 / 0.25 mm |
| hook outboard face | A | 1.4 mm x 45 degree cam | 1.3 mm | 1.00 / 0.85 mm |
| jaw, socket walls, slot | B | 0.8 mm x 45 degrees | 0.7 mm | 0.40 / 0.25 mm |
| snap arm inner face and tip | B | 0.8 mm x 45 degrees | 0.7 mm (the arm's first layer is 1.3 mm wide) | 0.40 / 0.25 mm |
| relieved floor faces | A and B | 0.8 mm x 45 degrees | 0.7 mm | 0.40 / 0.25 mm |

Not relieved, because nothing mates with them: boss outer faces, the arm's outer face, the frame sides, the wing bottoms. The fit works at any first-layer compensation from 0 to 0.15 mm and needs none. The as-printed section check (`measure.py`, sections at Z 0.1, 0.3, 3.2 and 10 grown 0.30 / 0.45, 0.30 / 0.45, 0.10 / 0.15 and 0.10 / 0.15) gives 0.0 mm2 of intersection once the halves stand off on their grown pads.

**Brim and ears.** No slicer brim: it would have to be cut off the pads and hooks. The print STLs carry four ears each (section 3.3), two holding the seam bosses down where verify_C5 puts the seam-end lift. Peel them off; any burr is on a boss's outer face or end face or under a thumb wall, none of which mates.

**Bed fit** (measured, `measure2.py`, print outline with ears, part centred).

| half | print outline with ears | without ears | margin to the bed edge, X | margin, Y | 18 x 28 mm front-left zone (P1S, X1C) |
|---|---|---|---|---|---|
| A | 242.0 x 148.0 x 33.8 | 234.0 x 147.0 x 33.8 | 7.0 mm | 54.0 mm | clear: the part starts at Y 54 |
| B | 242.0 x 134.0 x 33.8 | 234.0 x 133.0 x 33.8 | 7.0 mm | 61.0 mm | clear: the part starts at Y 61 |

Solid volume: half A 214.56 cm3 (272.5 g at 1.27 g/cm3), half B 204.15 cm3 (259.3 g).

**Slicer settings this design relies on.** 0.2 mm layers (the chamfer slabs are 0.2 mm). Seam bosses solid: a modifier box X 47 to 73.4 on each side, Y -18 to 28, Z 0 to 19, at 100 percent infill; the stresses in section 7 assume it. The 2.0 mm arm is all wall at any setting. Put the slicer's layer-start seam on the outboard faces, not on a pad, shoulder or socket wall. Print both halves from one spool in one session, on textured PEI at the profile's bed temperature, with no draught across an open A1 (K-05).

## 6 Hand steps

**Assemble.**

1. Take both grips off the sled. (With the grip at the parking end on, the sled cannot park: the grip face meets the palm wall 2.0 mm before the sled would, at reach 90.)
2. Lay half B on the table. Slide the bare sled into its channel from the seam end until it stops against B's palm wall. Its near end is then 1.787 mm inside half B.
3. Hold half A level above half B with its two hooks over the two sockets and lower it straight down. The hook bottoms (0.8 mm chamfer) find the socket tops (1.0 mm lead-in): about 2 mm of capture each way. It drops freely until 2.7 mm above seated (calculated; measured between 2.5 and 2.75).
4. Press down on half A's two seam bosses, one hand on each, until both sides click: 22 to 26 N in total, 11 to 13 N per hand (calculated). The pads meet; the floors stay 0.4 mm apart. If a seam end has warped up, press harder: the halves go together without extra force up to 0.17 to 0.29 mm of seam-end lift at typical growth, and about 30 N more per further 0.1 mm for each lifted seam end (calculated).
5. Slide the sled to the centre. Lower each grip into the open top between the sled end and its palm wall, slide it inward onto the rails to its setting and let its teeth drop (as in v18; the window is still 56.787 mm with the sled centred).

Half B can be the one lowered instead. Its ridges then ride down the hooks' outboard faces for about 14 mm (about 4 N of drag, calculated) before the click.

**Take apart.**

1. Take off the grip at one end (both may come off). Push the sled fully toward that end: it stops on that half's palm wall, 1.787 mm clear of the seam. The half it is in is "the half that holds the sled".
2. Pick the frame up, that end slightly low so the sled stays parked. At each side of the seam put the fingertips under the seam boss of the half that holds the sled and the thumb on top of the other half's boss (on half B behind the socket, Y 15 to 28; on half A anywhere on the boss top, Y -18 to 0). Squeeze both hands: each side unclicks at 11 to 13 N (calculated).
3. Move the half that holds the sled up, square to the frame (or, now that it is unclicked, set the frame down, hold the other half and lift): the ridges are clear after 2.75 mm (measured) and the hooks slide out over the next 16 mm. With the other grip still on, move this half, not the empty one: the grip reaches 0.21 mm (reach 90) to 15.21 mm (reach 75) past the seam over the other half and rises with the sled (0.0 mm3 over 80 lifts to 40 mm, settings 50 and 65, both ends, measured). Lifting the empty half with a grip on was blocked in v18 (K-49) and is not checked here. With both grips off, either half may move.
4. Slide the sled out.

**What holds the halves together.**

| situation | along the pull | vertically | sideways |
|---|---|---|---|
| in play on a table | the two butt pads, in compression equal to the smaller pull (K-07, verified); the hooks only if a hand puts no net weight on its half (at most 0.44 of the pull) | the table and both palms; the two ridges; the sled where it lies across the seam | the hooks' side faces, 0.25 mm each way at typical growth |
| carried by one end | hook shoulders at the top and pad edges at the bottom carry the moment (0.21 to 0.34 N.m, 12 to 20 N on the shoulders, calculated) | the two ridges: 4.2 N of hanging weight (half, sled and grips) against 22 to 26 N to release (calculated) | hooks |
| at a win stop (reach 90: 0.213 mm of sled left in the losing half) | pads | the two ridges and the hooks; the sled is not needed | hooks |
| with a grip off (the sled can slide to its park) | pads | the two ridges and the hooks | hooks |
| after a jerk that shears the seam by more than 22 to 26 N | pads and hooks: the hooks still interlock until the halves are 19 mm apart vertically | nothing until pressed back down (click) | hooks |

Carried by one end with the sled parked, the hanging half droops before the shoulders bear: 1.0 degree at typical growth (0.30 mm of slack over 17.2 mm), 1.7 at g = 0.05, 0.33 at g = 0.15, 2.3 on a print exactly to CAD size (calculated). With the sled across the seam the sled limits it to about 0.9 degrees, as in v18.

## 7 Stresses

Load cases (verified, K-07, `verify\SUMMARY.md`). (a) In play on a table with both palms loaded the seam is in compression equal to the smaller pull and the hooks carry nothing. (b) On a table, a hand that puts no net weight on its half lets the bottom of the seam open and the hooks pick up at most 0.44 of the pull. (c) Off the table, hand-held: the compression C acts above the pads and folds the frame about the pads' top edge (Z 18.0, where half B's lead-in starts); the hooks then carry T = C (Z_load - 18.0) / (18.0 - Z_T), with Z_T the height of the hook force, between Z 0.8 (all contact at the bottom) and Z 6.53 (a linear distribution). For the load at Z 24 to 28: T = 0.35 to 0.87 C; with the palm on the crest (Z 33.8): T = 0.92 to 1.38 C (calculated; the skeptics' 0.39 to 0.71 and 1.17 are the same formula with v18's hinge at Z 19).

Rows 2 to 8 are at 1000 N of seam tension, 500 N per hook: they cover case (b) with margin and case (c) up to the load at Z 28. Rows 3c, 6c and 1c are case (c) with the palm on the crest at a 1000 N pull: 1380 N of tension, 690 N per hook. Heights: the hook's working height is 17.6 mm (Z 0.8 to 18.4); the height both parts share is 17.2 mm (Z 0.8 to 18.0). All figures are calculated; lengths come from `measure.py` sections at Z 10. No stress concentration factor is applied at the radii.

| section | load case | stress at 1000 N, MPa | in-plane or across layers | target (17 or 9) | miss |
|---|---|---|---|---|---|
| 1. Butt pads, both bosses | (a) table play, seam in compression | 3.2 average (6.4 peak if the force is linear in Z) | in-plane | 17 | none |
| 1c. Butt pads, both bosses | (c) palm on the crest, hand-held: C + T = 2380 N, linear in Z, peak at Z 18.0 | 15.4 | in-plane | 17 | none |
| 2. Hook shoulder on the jaw, bearing | 1000 N of seam tension | 11.9 | in-plane | 17 | none |
| 3. Hook neck at its root, half A | 1000 N of seam tension | 13.0 (2.4 direct + 10.6 bending) | in-plane | 17 | none |
| 3c. Hook neck at its root, half A | (c) palm on the crest, 1380 N of tension | 18.0 | in-plane | 17 | 1.0 (6 percent) |
| 4. Hook head ear, half A | 1000 N of seam tension | 10.3 bending; 4.1 shear | in-plane | 17 | none (14.2 in case c, crest) |
| 5. Jaw, half B | 1000 N of seam tension | 10.9 bending; 4.6 shear | in-plane | 17 | none (15.0 in case c, crest) |
| 6. Guide wall beside the socket, half B | 1000 N of seam tension | 13.7 (3.0 direct + 10.6 bending); 10.5 with 15 mm of floor counted | in-plane | 17 | none |
| 6c. Guide wall beside the socket, half B | (c) palm on the crest, 1380 N of tension | 18.8 on the section without floor; 14.5 with 15 mm of floor | in-plane | 17 | 1.8 (11 percent) on the conservative section; none with the floor |
| 7. Half A boss behind the hook | 1000 N of seam tension | 2.0 | in-plane | 17 | none |
| 8. Boss top above the guide wall shedding its share into the wall, half B | 1000 N of seam tension | 1.8 shear between layers | across layers | 9 | none |
| 9. Snap arm root, half B | not the pull: pressing together or pulling apart by hand; tip moved 0.95 mm (typical), 1.20 mm (largest) | 12.4 typical; 15.7 largest | in-plane | 17 | none |
| 10. Ridge on the arm | not the pull: 13 N of vertical force per side at release (18 N largest) | 1.2 shear between layers (1.7 largest) | across layers | 9 | none |

Formulas and section dimensions.

1. 1000 / (2 x 9.0 x 17.2) = 1000 / 309.6. Pad overlap 9.0 mm (X 47.0 to 56.0), height 17.2 mm. 1c: 2 x 2380 / 309.6.
2. 500 / (2.45 x 17.2) = 500 / 42.1. Flat-on-flat overlap of shoulder (X 54.75 to 57.95) and jaw (X 54.5 to 57.2) = 2.45 mm. The build's own check counts the rounded corners too: 150.8 mm2 of projected interlock for both hooks, 6.63 MPa (measured area, `checks.json`). In case (c), crest: 690 / 42.1 = 16.4.
3. P/A + M/Z. A = 208.9 mm2 (12.0 x 17.6 less the groove, 1.82, and the cam corners, 0.50). M = P x 8.975, the distance from the middle of the shoulder contact (X 55.975) to the neck's centre (X 64.95). Z = 17.6 x 12.0^2 / 6 = 422.4 mm3. Tension side: the neck's inboard face at the 1.5 mm root radius. 3c: 690 / 208.9 + 690 x 8.975 / 422.4 = 3.3 + 14.7.
4. M/Z with M = P x 2.975 (contact centre X 55.975 to the neck's inboard face X 58.95) and Z = 17.6 x 7.0^2 / 6 = 143.7 mm3. Shear P / (7.0 x 17.6).
5. M/Z with M = P x 2.475 (contact centre to the jaw's root at X 53.5) and Z = 17.2 x 6.3^2 / 6 = 113.8 mm3. Shear P / (6.3 x 17.2).
6. P/A + M c / I on what is left of half B beside the pocket, bending in plan. Pieces: guide wall with the floor under it, X 46.369 to 53.5, Z 0 to 16 (114.1 mm2); boss top, X 47.0 to 53.5, Z 16 to 19 (19.5 mm2); lip, X 41.2725 to 46.369, Z 9.9 to 16 (31.1 mm2). A = 164.7 mm2, centroid X 48.82, I = 1578 mm4, load line X 55.975 (e = 7.157), c = 4.682. No floor beyond the wall's own footprint is counted; with 15 mm of floor counted the figure is 10.5 MPa. The two hooks load half B symmetrically, so the whole section across the frame at the pocket (floor, both walls, both lips, both bosses) carries the pair with no net bending; this row is the local bending beside one pocket. 6c: 690 / 164.7 + 690 x 7.157 x 4.682 / 1578 = 4.2 + 14.7.
7. P/A + M c / I on the boss alone, 26.4 x 19 mm (X 47.0 to 73.4): A = 501.6 mm2, I = 29,133 mm4, load 4.225 mm off its centre, c = 13.2.
8. The jaw contact above the guide wall top is Z 16 to 18: 2.0 / 17.2 x 500 = 58 N, over the jaw's footprint 5.0 x 6.3 = 31.5 mm2.
9. Strain = 1.5 t d / L^2 with t = 2.0, L = 21.4 (root at Y 25.0 to ridge centre at Y 3.6): 0.62 percent at d = 0.95, 0.79 percent at d = 1.20. Stress = strain x E with E = 2000 MPa (assumed). d = 0.75 in CAD (ridge height 1.2 less the 0.45 fit), 0.85 / 0.95 / 1.05 as printed at g = 0.05 / 0.10 / 0.15, 1.20 with half A hard over toward that arm. The load is applied low on the arm (Z 3.2 on a wall 19 high), which concentrates the strain toward the bottom of the root; not calculated.
10. 13 / (4.0 x 2.7): the ridge's base on the arm is 4.0 mm long and 2.7 mm high.

Snap force (calculated). Arm as a cantilever: I = 18.2 x 2.0^3 / 12 = 12.13 mm4; k = 3 E I / L^3 = 7.4 N/mm in bending alone, 6.2 N/mm with the twist from the low load point (offset 6.3 mm, J = 45.2 mm4, G = 725 MPa). Force per arm at 0.95 mm: 5.9 to 7.1 N. Force along the direction of travel on a 45 degree flank: P (0.3 + 1) / (1 - 0.3) = 1.857 P at a friction coefficient of 0.3. Both arms: 22 to 26 N. Across friction 0.2 to 0.4 and deflection 0.75 to 1.05 mm the range is 14 to 36 N. The 3 mm web that joins the arm root to the boss (Y 25 to 28) adds some give that is not calculated, so expect the low end.

Where the design misses. Only in case (c) with the palm on the crest, the device held in the air at a 1000 N pull: the hook neck root by 1.0 MPa (6 percent) and the conservative guide-wall section by 1.8 MPa (11 percent; none once the floor beside it is counted). Both stay at 53 to 55 percent of the 34 MPa in-plane strength. On a table (cases a and b) the hook sections are at or under 6.0 MPa and the pads at or under 9.3 MPa (peak in case b: C + T = 1440 N, linear in Z, 2 x 1440 / 309.6).

## 8 Interfaces

| interface | what this design needs from the other area | what it changes for the other area |
|---|---|---|
| Sled length, channel length and park clearance | `sled_length_mm` no longer than `palm_front_y_mm` - 1.5 = 110.287 (the build asserts `sled_park_clearance_mm` >= 1.5). Nothing from the win travel. | Channel half-length 110.287 to 111.787. Backup stop block deleted; the bare sled stops on the palm wall. `backup_stop_clearance_mm` becomes a result, 2.0: a sled with no grip can overrun the longest win position by 2.0 mm instead of 0.5. Park clearance 0.287 to 1.787. The sled left in the losing half at the reach 90 win is still 0.213 mm, but it no longer holds the halves. A stop nose that shortens the travel (K-35) does not change the frame. If the palm wall moves (a longer reach), the channel and the park clearance move with it. With a grip left on at the far end of a parked sled, that grip reaches 0.21 to 15.21 mm past the seam (was 1.71 to 16.71). |
| Guide lip and sled flange | Nothing: the vertical lock no longer uses the flange, so any lip and flange shape works. If the lip section changes, give `seam_mouth()` the new channel section (the polygon at `copy:196`). | At each seam end the floor, walls and lips stand back 0.2 mm and are eased 0.6 mm x 45 degrees over 0.6 mm. The flat lip underside (K-13) is not changed. |
| Seam boss and channel width against the sled | `channel_lower_width_mm` stays the name of the channel width. | Boss inner face X 46.0 to 47.000, derived. Boss outer face X 70.0 to 73.4. Half B's boss runs to Y 28 (was 18). The build measures the sled's side travel (0.5 mm) and the frame volume inside the lower channel (0.001 mm3) instead of typing `guide_each_side` and `clear_of_the_channel`. A crimp bar widened to 88 or 90 mm clears the bosses by 3.0 or 2.0 mm. |
| Grip height against palm height | Nothing. | Nothing: crimp top, palm crest and the 5 mm difference are untouched, and the build's checks on them pass. The bosses stay at Z 19. |
| Grip drop-in window | The grips go in after the frame is closed, as in v18. | The window is unchanged: `palm_front_y_mm` - `sled_length_mm`/2 = 56.787 mm with the sled centred. The assembly text in the copy says frame first, grips last. |
| Win travel and reach settings | Nothing. | Unchanged: 54.787 / 49.787 / 44.787 / 39.787 mm. The palm wall is not moved. |
| Seam boss outer face and top: clamp tab, chamfers, pointer wedge | Keep everything off half B's snap arm (X 71.4 to 73.4, Y 0.6 to 25) and its slot, out of the sockets, and off the seam plane. | Free faces for a tab: half A's boss outer face at X 73.4 for Y -18 to -3 (the ear sits there only in the print STL); on half B the frame side at X 57 beyond Y 28. The boss tops already have a 1.0 mm (B) or 0.6 mm (A) chamfer round the socket and hook; a chamfer on the other top edges is compatible. A pointer wedge at X 41.8 to 46.0 stands back 0.2 mm at the seam face. Boss ends are at Y -18 (A) and Y 28 (B). |
| Seam edges and skin (K-46) | Nothing; up to 0.8 mm more rounding on the seam's top edges is compatible (pad height then falls from 17.2 to about 16.4 mm). | The seam shows a permanent 0.4 mm slot across the floors, wall tops and lips, with 0.6 mm eased edges on the channel side; the pads stop it closing, so it cannot nip. At the pads it opens 0.30 mm at typical growth (0.70 at most, on a print exactly to CAD size), only when a half is unloaded. |
| Table face and pad pockets (K-39) | Keep pockets out of X 47 to 73.4 for Y -18 to 28 on each side (bosses, hooks, sockets, arms). | First-layer areas in section 5. Nothing else. |
| Thumb wings (K-09, K-05, K-36, K-48) | Whatever thumb wall, brace or root hands_table builds keeps a square bottom edge: build it from Z = -radius and cut it at Z 0 (as `copy:245-249`). | The flat thumb face now runs from Z 0 to 12.5 (12.5 mm high, was 11.0 from Z 1.5); its place is unchanged. The thumb face check is updated (`copy:428`, `copy:440`) and passes. Ears sit under both thumb wall tips in the print STL. |
| Slicer settings shared by all parts | 0.2 mm layers for the frame halves; seam bosses solid; no slicer brim on the frames; layer-start seam off the pads and hooks. Any first-layer compensation. | None for the sled and grips. |
| Checks and text (docs_checks) | `DESIGN_DECISIONS.md` lines 49 and 55 to 58 still describe the tapered teeth and the 6.6 MPa tension rating: to be rewritten there, not edited here. | New rows in `checks.json`: `seam_free_play_measured`, `frame_clear_of_the_lower_channel_at_the_seam`, `seam_snap_blocks_vertical_separation_without_sled`. `clearances_mm` gains measured `seam_pull_apart_play`, `seam_sideways_play_each_way`, `seam_vertical_play_each_way`, `sled_park_clearance`, and loses the typed `frame_half_play_upper_bound` 0.21 and `total_seam_opening_upper_bound` 0.42. `seam_teeth` becomes `seam_hooks`; `seam_teeth_per_side` becomes `seam_hooks_per_side`. The thumb face rows report Z 0 to 12.5. `flange_under_lip` 0.5 is still typed (sled_grips). |

## 9 Checked

Everything below was run on the edited copy in the scratch folder, never on v18. Scripts and their output are in `v19\review\panel\work\frame_seam_print_first\`.

**The copy builds and passes.** `cad\build.py`, run once after the last edit: exit 0, every assert of v18 passes with the new seam (log `build_main.log`, results `checks.json` and `model.json`, STLs in `assembly\` and `print\`). `show_checks.py`: no row with `pass_check` false; all five parts watertight and one component in both the assembly and the print STL; the four thumb face rows flat from Z 0.0 to 12.5, 57.5 x 12.5 mm.

**Measured by `measure.py`, first pass** (results in `measure.json`; it imports the copy and does not run its `main()`). The second round of edits changed only the wing bottoms, the ear positions and text, none of which this pass measures except the bed fit, which `measure2.py` supersedes; the seam rows of the copy's `checks.json` are identical before and after.

| what | result |
|---|---|
| Overlap of the seated halves | 0.0 mm3; smallest gap 0.0 (the pads touch) |
| Neck at Z 10, Y 3.5 | half A X 58.95 to 70.95; half B jaw ends at 58.5, arm 71.4 to 73.4: 0.45 and 0.45 |
| Head at Z 10, Y 10.5 | half A X 53.95 to 70.95; half B pocket wall at 53.5: 0.45 |
| Shoulder and tip at Z 10 | head from Y 7.0, jaw to Y 6.3: 0.70. Tip at Y 14.0, pocket end at 14.9: 0.90 |
| Pads, arm tip, floors | pads meet at Y 0.0; arm tip at Y 0.6; floors at -0.2 and +0.2 |
| Slot and arm at Z 10, Y 20 | slot X 70.0 to 71.4, arm 71.4 to 73.4 |
| Detent at Z 3.2, Y 3.6 | groove apex X 69.6; ridge tip X 70.2, 0.75 inside the hook's face plane |
| First layers at Y 3.5 | Z 0.1: neck X 59.65 to 69.65, jaw to 57.8, arm from 72.1. Z 0.3: 59.45 to 69.85, 58.0, 71.9. Nominal from Z 0.9 |
| Pads on the first layers | set back 0.7 / 0.5 / 0.3 / 0.1 at Z 0.1 / 0.3 / 0.5 / 0.7 on both halves |
| Top edges | half B's lead-in runs from Z 18.0, half A's chamfer from Z 18.4 |
| Flat contact lengths at Z 10 | shoulder X 54.75 to 57.95 against jaw X 54.5 to 57.2: 2.45 mm. Pads X 47.0 to 57.45 against 47.0 to 56.0: 9.0 mm |
| Free play of half A in half B (bisection) | sideways 0.45 each way; pull apart 0.70; push together 0.0; up 0.45; down 0.45 |
| Lowering half A onto half B from 24 mm in 0.5 mm steps, ridges left off | 0.0 mm3 at all 49 positions, centred and with half A offset 0.40 in X and -0.60 in Y |
| The same with the ridges on, every 0.25 mm | overlap only for lifts of 0.5 to 2.5 mm (4.455 mm3 at 1.5); 0.0 at 0.25 and from 2.75 up. Downward: 5.175 mm3 at -1.5 |
| Parked sled | ends 1.787 mm inside its half; 0.0 mm3 against that half at the stop, 46.9 mm3 at 0.1 mm past it; smallest distance to the other half 2.181 mm; 0.0 mm3 as the other half is lowered over it |
| Sled at the seam | frame inside the nominal lower channel 0.001 mm3; wall at X 46.369 either side of the seam, flange edge 45.869: 0.5; boss face at 47.0; smallest gap of the centred sled to the frame 0.4 (the floor) |
| As-printed sections at Z 10, 3.2, 0.1, 0.3 | 0.0 mm2 of intersection, nominal and worst, with the halves stood off 0.2 / 0.3 on their grown pads. At the CAD spacing only the pads overlap (3.88 / 5.95 mm2) |
| Down-facing faces within 32 mm of the seam | none between 1 and 44.9 degrees; shallowest sloping face 45.0 degrees; flat faces only at the layer steps listed in section 5 |

**Measured by `measure2.py`, second pass** (results in `measure2.json`), after the wing bottoms and the ears were changed.

| what | result |
|---|---|
| Thumb wall at X 90, both halves | Y 123.0 to 133.0 at Z 0.1 and at Z 1.6: 10.0 mm on the first layer (v18 8.05) |
| Down-facing faces below Z 2, more than 32 mm from the seam | 0.0 mm2 on each half (v18: 1,190.8 mm2, the rounded wing bottoms) |
| First layer (section at Z 0.1) | half A 18,551.7 mm2, 18,816.2 with ears; half B 17,956.5 mm2, 18,240.5 with ears |
| Print outline with ears; margins | A 242.0 x 148.0 x 33.8, B 242.0 x 134.0 x 33.8; 7.0 mm in X, 54.0 / 61.0 mm in Y; both clear of the 18 x 28 mm zone |
| Volume, mass | A 214.56 cm3, 272.5 g; B 204.15 cm3, 259.3 g |
| Ears, +X side | A (115, -128): 71.55 mm2 on the part; A (76.4, -6.5): 22.11 mm2, 0.5 mm short of the seam plane. B (115, 128): 71.55 mm2; B (64.0, 32.0): 12.39 mm2, 26 mm from the seam. 0.0 mm2 in any keep-out zone (seam plane and arm tip; socket, slot and their bed chamfers) |
| Opening with one grip left on, the half that holds the sled lifted 0.5 to 40 mm in 0.5 mm steps (80 samples), settings 50 and 65, sled parked in B with grip A on and parked in A with grip B on | 0.0 mm3 in all four runs; the parked sled and grip against both seated halves 0.0 mm3; the grip reaches 0.2132 / 15.2132 mm past the seam; its smallest gap to the other half 2.133 / 1.2725 mm (settings 50 / 65) |

**Measured by the copy's own build** (`checks.json`): halves cannot be drawn apart beyond 0.70 mm (0.0 mm3 at 0.6, 36.3 mm3 at 1.0, 196.1 mm3 at 2.0); projected interlock area 150.8 mm2; vertical overlap at a 1.5 mm lift 4.455 mm3 and at a 1.5 mm drop 5.175 mm3 with no sled; free play 0.449 / 0.699 / 0.0 / 0.45 / 0.45 (sideways, apart, together, up, down); sled side travel 0.5 mm; backup check 0.0 mm3 at the stop and 46.9 mm3 beyond it with a park clearance of 1.787 mm; both lowering paths and the grip drop-in path 0.0 mm3; all 16 reach configurations and the motion sweeps 0.0 mm3.

**Other scripts.** `components.py`: each half is one component. `centroid.py`: half B's centre of mass is at Y 83.93, half A's at Y -79.25; sled 100.5 g and grip 34.0 g solid (first pass, before the wing bottoms were squared, which add 0.1 cm3 per half). `diag_print_mesh.py`: both print copies (half plus ears) watertight, one component, no degenerate faces, after the last ear move.

**Four things broke on the way and were fixed and retested.**

1. The chamfer slabs shared faces with their neighbours and the halves came out in 17 and 16 pieces. Each slab now reaches 0.01 mm into its larger neighbour (`copy:145`).
2. The cutter's top face lay in the plane of the boss top and left 11 zero-volume pieces in half B. The cutter now starts 0.5 mm under the bed and its last slab runs 1 mm past the boss top (`copy:164`).
3. Half A's print STL (half plus ears, moved 60 mm to centre it) was not watertight: the offset outlines carried point pairs 1e-8 mm apart that merged in single precision. Each offset outline is now simplified at 1e-5 mm (`copy:146`). `diag_close_vertices.py`: 0 close pairs in either half, where there had been 132 and 358.
4. Half B's ear first placed at its boss's outer far corner, (75.4, 30.0), reached the bed chamfer of the slot behind the snap arm: half B's print STL came out not watertight, in 5 pieces, and the build stopped at its print-geometry assert. The ear moved to the boss's end face, (64.0, 32.0); `diag_print_mesh.py` then gave both print copies watertight and in one piece, and the rebuild passed.

**Exact edits to `build.py`.** By v18 line:

1. `build.py:11-12`: import `CrossSection`, `JoinType`, `OpType` and `poly`.
2. `build.py:17`: delete `stop_top_z_mm` and `backup_stop_clearance_mm`.
3. `build.py:58-63`: replace the seam tooth parameters by the hook, fit, arm, detent and ear parameters.
4. After `build.py:64`: derive `seam_boss_x_mm`.
5. `build.py:83`: `stop_inner_y_mm` = `palm_front_y_mm`; derive `backup_stop_clearance_mm` and `sled_park_clearance_mm`.
6. `build.py:90-103`: replace `seam_teeth()` by `seam_plan()`, `layered()`, `seam_keep()`, `seam_boss()`, `seam_detent()`, `seam_mouth()`, `brim_ears()` and `frame_halves()`.
7. `build.py:113-116`: delete the backup stop block.
8. `build.py:127`: the thumb wall starts at Z -1.5 and is cut at Z 0.
9. `build.py:129-131`: brace and root block start at Z -2 and are cut at Z 0.
10. `build.py:136-139`: the bosses leave `frame()`; `seam_boss()` adds them per half.
11. After `build.py:242`: add `free_travel()`.
12. `build.py:298-300` and `312`: the thumb face check starts at Z 0 and expects 12.5 mm of height.
13. `build.py:348-352`, `355`, `359`: `main()` takes the halves from `frame_halves()`; the print STL of a frame half is the half plus its ears.
14. `build.py:454-455`: the lowering paths use half B without its ridges (the ridges pass by flexing the arms).
15. `build.py:461-476`: seam checks rewritten and added to.
16. `build.py:512`: the backup check asserts the park clearance instead of a typed 0.5.
17. `build.py:572`, `582-586`, `596`: measured clearances and the `seam_hooks` record.
18. `build.py:378-379`, `549-551`, `556`, `559`, `589`: the notes, the assembly order, the opening instruction and the print notes describe the new seam and the square wing bottoms.

`cadlib.py` and `threads.py` are not changed. The same edits as a unified diff, complete (also in the scratch folder as `build_py.diff`, made by `make_diff.py`):

```diff
--- v18/cad/build.py
+++ copy/cad/build.py
@@ -11,2 +11,2 @@
-from manifold3d import Manifold, Mesh
-from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl
+from manifold3d import Manifold, Mesh, CrossSection, JoinType, OpType
+from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl, poly
@@ -17 +17 @@
-       stop_top_z_mm=10.0,backup_stop_clearance_mm=0.5,guide_end_y_mm=120.4,
+       guide_end_y_mm=120.4,
@@ -58,6 +58,19 @@
-       # Seam teeth: narrow where they leave their own half, wide where they reach into the other.
-       seam_boss_x_mm=[46.0,70.0],seam_boss_half_y_mm=18.0,seam_boss_top_z_mm=19.0,
-       # One tooth per side, in the seam boss. They stay clear of the channel: anything either half
-       # puts in the sled's path would stop the two halves ever being lifted apart.
-       seam_tooth_centres_x_mm=[58.0],seam_tooth_neck_half_mm=4.0,seam_tooth_head_half_mm=8.0,
-       seam_tooth_reach_mm=6.0,seam_fit_mm=0.2,
+       # Seam bosses. The inner face is set back from the channel wall by seam_boss_channel_clear_mm,
+       # so neither half can put a boss in the sled's path whatever the sideways play of the halves.
+       # seam_boss_x_mm is derived below; it is no longer typed.
+       seam_boss_channel_clear_mm=0.631,seam_boss_half_y_mm=18.0,seam_boss_half_y_b_mm=28.0,seam_boss_top_z_mm=19.0,
+       # Seam key: one square-shouldered hook per side on half A, its head toward the channel.
+       # seam_key_out_x_mm is the hook's straight outboard face. It puts the socket's inboard wall at
+       # X 53.5, which leaves 7.1 mm of guide wall beside the socket in half B.
+       seam_key_out_x_mm=70.95,seam_key_neck_w_mm=12.0,seam_key_head_over_mm=5.0,
+       seam_key_neck_len_mm=7.0,seam_key_head_len_mm=7.0,
+       # Fits by what the face does: sideways faces, the pull-apart shoulder, the key tip. The butt
+       # pads on the bosses meet at 0; every other seam face stands back seam_face_relief_mm per half.
+       seam_fit_x_mm=0.45,seam_fit_shoulder_mm=0.70,seam_fit_tip_mm=0.90,seam_face_relief_mm=0.2,
+       seam_bed_chamfer_mm=0.8,seam_socket_lead_in_mm=1.0,seam_key_top_chamfer_mm=0.6,seam_mouth_relief_mm=0.6,
+       # Snap arm: the outboard wall of each socket in half B, a cantilever that flexes in the layer
+       # plane. Its ridge sits in a V groove low on the hook's outboard face.
+       seam_arm_thickness_mm=2.0,seam_arm_root_y_mm=25.0,seam_arm_tip_gap_mm=0.6,seam_arm_slot_mm=1.4,
+       seam_ridge_height_mm=1.2,seam_ridge_centre_z_mm=3.2,seam_ridge_tip_flat_mm=0.3,seam_ridge_y_mm=[1.6,5.6],
+       seam_groove_vertical_gap_mm=0.45,seam_groove_start_y_mm=1.0,seam_cam_chamfer_mm=1.4,
+       brim_ear_diameter_mm=12.0,brim_ear_height_mm=0.2,
@@ -64,0 +78,2 @@
+P['seam_boss_x_mm']=[P['channel_lower_width_mm']/2+P['seam_boss_channel_clear_mm'],
+                     P['seam_key_out_x_mm']+P['seam_fit_x_mm']+P['seam_arm_thickness_mm']]
@@ -83 +98,4 @@
-P['stop_inner_y_mm']=P['sled_length_mm']/2+P['travel_each_mm']+P['backup_stop_clearance_mm']
+# The bare sled's stop is the palm wall itself, so the channel no longer depends on the win travel.
+P['stop_inner_y_mm']=P['palm_front_y_mm']
+P['backup_stop_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']/2-P['travel_each_mm']
+P['sled_park_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']
@@ -90,6 +108,11 @@
-def seam_teeth(clear=0.0):
-    """The teeth that belong to the half at negative Y, reaching across the seam into the other.
-
-    Each is a trapezoid in plan: narrow at the seam, wide at its tip. The gaps between them are
-    therefore the other half's teeth, wide at the seam and narrow at their tips, so the two sets
-    interlock. Every wall is vertical, so they mesh by lowering one half onto the other.
+def seam_plan(half):
+    """Plan outline (X, Y) of what one half may keep at its seam end, as a CrossSection.
+
+    Half A ('a', negative Y): everything behind the seam, plus on each side one hook that crosses it:
+    a neck seam_key_neck_w_mm wide and seam_key_neck_len_mm long, then a head that overhangs the neck
+    by seam_key_head_over_mm toward the channel. The hook's outboard face is one straight line.
+    Half B ('b'): everything behind the seam, less the socket for that hook. The socket's outboard
+    wall is the snap arm: seam_arm_thickness_mm thick, freed from the boss by a slot that runs on to
+    seam_arm_root_y_mm, and stopped seam_arm_tip_gap_mm short of the seam.
+    Between the bosses (|X| under the boss inner face) each half stands back seam_face_relief_mm, so the
+    halves butt on the boss pads only. Every gap is typed per face, so flanks stay parallel.
@@ -97,7 +120,101 @@
-    n=P['seam_tooth_neck_half_mm'];w=P['seam_tooth_head_half_mm'];L=P['seam_tooth_reach_mm']
-    out=[]
-    for c in P['seam_tooth_centres_x_mm']:
-        for cx in (-c,c):
-            out.append(prism_z([(cx-n-clear,-2.0),(cx+n+clear,-2.0),(cx+w+clear,L+clear),(cx-w-clear,L+clear)],
-                               -1.0,P['seam_boss_top_z_mm']+1))
-    return union_all(out)
+    xi=P['seam_boss_x_mm'][0];rel=P['seam_face_relief_mm'];xo=P['seam_key_out_x_mm'];nw=P['seam_key_neck_w_mm']
+    ov=P['seam_key_head_over_mm'];ln=P['seam_key_neck_len_mm'];lh=P['seam_key_head_len_mm']
+    cx=P['seam_fit_x_mm'];cs=P['seam_fit_shoulder_mm'];ct=P['seam_fit_tip_mm'];far=160.0;wide=130.0
+    if half=='a':
+        side=fillet_pts([(xi,-far),(xi,0),(xo-nw,0),(xo-nw,ln),(xo-nw-ov,ln),(xo-nw-ov,ln+lh),(xo,ln+lh),(xo,0),
+                         (wide,0),(wide,-far)],[0,0,1.5,1.0,0.8,1.5,1.5,1.0,0,0],n=8)
+        centre=[(-xi-0.01,-far),(xi+0.01,-far),(xi+0.01,-rel),(-xi-0.01,-rel)]
+    else:
+        xa=xo+cx;sx=xa-P['seam_arm_slot_mm'];ry=P['seam_arm_root_y_mm'];tip=P['seam_arm_tip_gap_mm']
+        side=fillet_pts([(xi,far),(xi,0),(xo-nw-cx,0),(xo-nw-cx,ln-cs),(xo-nw-ov-cx,ln-cs),(xo-nw-ov-cx,ln+lh+ct),
+                         (sx,ln+lh+ct),(sx,ry),(xa,ry),(xa,tip),(wide,tip),(wide,far)],
+                        [0,0,2.5,1.3,1.0,1.5,0.6,0.69,0.69,0.5,0,0],n=8)
+        centre=[(-xi-0.01,far),(xi+0.01,far),(xi+0.01,rel),(-xi-0.01,rel)]
+    return CrossSection.batch_boolean([poly(side),poly([(-x,y) for x,y in side]),poly(centre)],OpType.Add)
+
+def layered(cs,z0,z1,bottom=0.0,top=0.0,layer=0.2,foot=0.0,cap=0.0):
+    """cs extruded from z0 to z1 with 45 degree chamfers on its bottom and top edges.
+
+    Each chamfer is built one slab per printed layer, the slab being cs set back by the chamfer's
+    width at the slab's mid-height: the outline a 0.2 mm slice of a true chamfer gives. Every slab
+    reaches 0.01 mm into its larger neighbour, so the union has no coincident faces. foot and cap
+    carry the lowest and the highest slab on past z0 and z1, for a solid that is used as a cutter.
+    Each set-back outline is simplified: the offset leaves pairs of points 1e-8 mm apart, which
+    collapse into zero-area facets once the print copy is moved and stored in single precision.
+    """
+    nb=int(round(bottom/layer));nt=int(round(top/layer));bits=[];lap=0.01
+    def inset(d):return cs.offset(-d,JoinType.Round,2.0,32).simplify(1e-5)
+    for i in range(nb):
+        low=foot if i==0 else 0.0
+        bits.append(inset(bottom-(i+0.5)*layer).extrude(layer+lap+low).translate([0,0,z0+i*layer-low]))
+    za=z0+nb*layer;zb=z1-nt*layer
+    low=foot if nb==0 else 0.0;high=cap if nt==0 else 0.0
+    bits.append(cs.extrude(zb-za+low+high).translate([0,0,za-low]))
+    for i in range(nt):
+        high=cap if i==nt-1 else 0.0
+        bits.append(inset((i+0.5)*layer).extrude(layer+lap+high).translate([0,0,zb+i*layer-lap]))
+    return union_all(bits)
+
+def seam_keep(half):
+    """The solid a half is intersected with: its seam plan, relieved at the bed and at the boss top.
+    It starts under the bed plane and its most set-back slab runs on 1 mm above the boss top, so no
+    face of it lies in the plane of a face of the frame."""
+    cs=seam_plan(half);top=P['seam_boss_top_z_mm']
+    lead=P['seam_key_top_chamfer_mm'] if half=='a' else P['seam_socket_lead_in_mm']
+    return layered(cs,0,top,P['seam_bed_chamfer_mm'],lead,foot=0.5,cap=1.01)+cs.extrude(24).translate([0,0,top+1.0])
+
+def seam_boss(half):
+    """Both seam bosses of one half. Half A's reach across the seam so the hooks grow out of them."""
+    x0,x1=P['seam_boss_x_mm']
+    if half=='a':y0,y1=-P['seam_boss_half_y_mm'],P['seam_key_neck_len_mm']+P['seam_key_head_len_mm']+2.0
+    else:y0,y1=-1.0,P['seam_boss_half_y_b_mm']
+    boss=rr(x1-x0,y1-y0,2,0,P['seam_boss_top_z_mm'],x=(x0+x1)/2,y=(y0+y1)/2)
+    return boss+boss.mirror([1,0,0])
+
+def seam_detent(half):
+    """Half A: the cutters for the V groove and the two cam chamfers on each hook's outboard face
+    (bottom edge for half A lowered onto B, top edge for half B lowered onto A).
+    Half B: the ridge on each snap arm. All faces are 45 degrees, so nothing needs support."""
+    xo=P['seam_key_out_x_mm'];xa=xo+P['seam_fit_x_mm'];h=P['seam_ridge_height_mm'];zc=P['seam_ridge_centre_z_mm']
+    hb=h+P['seam_ridge_tip_flat_mm']/2
+    if half=='a':
+        y0=P['seam_groove_start_y_mm'];y1=P['seam_key_neck_len_mm']+P['seam_key_head_len_mm']+1.0
+        d=hb+P['seam_groove_vertical_gap_mm']-P['seam_fit_x_mm']  # half opening on the face = depth, at 45 degrees
+        c=P['seam_cam_chamfer_mm'];top=P['seam_boss_top_z_mm']
+        one=union_all([prism_y([(xo+0.1,zc-d-0.1),(xo+0.1,zc+d+0.1),(xo-d,zc)],y0,y1),
+                       prism_y([(xo-c-0.1,-0.1),(xo+0.1,-0.1),(xo+0.1,c+0.1)],y0,y1),
+                       prism_y([(xo-c-0.1,top+0.1),(xo+0.1,top+0.1),(xo+0.1,top-c-0.1)],y0,y1)])
+    else:
+        y0,y1=P['seam_ridge_y_mm']
+        one=prism_y([(xa+0.3,zc-hb),(xa,zc-hb),(xa-h,zc-hb+h),(xa-h,zc+hb-h),(xa,zc+hb),(xa+0.3,zc+hb)],y0,y1)
+    return one+one.mirror([1,0,0])
+
+def seam_mouth(half):
+    """Cutter that eases the channel's own edges at the seam: the channel section grown by
+    seam_mouth_relief_mm at the relieved seam face and tapering to nothing, 45 degrees, one slab per 0.2 mm."""
+    lower=P['channel_lower_width_mm']/2;upper=P['channel_upper_width_mm']/2;lip=P['guide_lip_bottom_z_mm']
+    section=poly([(-lower,P['floor_thickness_mm']),(lower,P['floor_thickness_mm']),(lower,lip),(upper,lip),(upper,30),(-upper,30),(-upper,lip),(-lower,lip)])
+    r=P['seam_mouth_relief_mm'];rel=P['seam_face_relief_mm'];n=int(round(r/0.2));bits=[]
+    for i in range(n):
+        grown=section.offset(r-(i+0.5)*0.2,JoinType.Miter,2.0,0).to_polygons()[0]
+        y0=rel+i*0.2-(0.3 if i==0 else 0.0)
+        bits.append(prism_y([(float(x),float(z)) for x,z in grown],y0,rel+(i+1)*0.2))
+    m=union_all(bits)
+    return m if half=='b' else m.mirror([0,1,0])
+
+def brim_ears(half):
+    """One-layer hold-down discs for the print STL only: one on each thumb wall tip and one on each seam
+    boss. Half A: at the boss's seam corner, 3 mm over the boss's outer face and 0.5 mm short of the seam
+    plane. Half B: on the boss's far end face, 2 mm over it, clear of the slot behind the snap arm and its
+    bed chamfer (an ear there would bridge the slot). None sits on a mating face."""
+    d=P['brim_ear_diameter_mm'];h=P['brim_ear_height_mm'];xo=P['seam_boss_x_mm'][1]
+    spots=[(115.0,128.0),(xo-9.4,P['seam_boss_half_y_b_mm']+d/2-2.0)] if half=='b' else [(115.0,-128.0),(xo+3.0,-(d/2+0.5))]
+    return union_all([cyl(d,h,0,sx*x,y) for x,y in spots for sx in (-1,1)])
+
+def frame_halves():
+    """Half A, half B without its snap ridges, and half B. The ridge-free half B is for path checks:
+    the ridge passes the hook by flexing the arm, which a rigid sweep cannot show."""
+    body=frame()
+    a=((body+seam_boss('a'))^seam_keep('a'))-seam_detent('a')-seam_mouth('a')
+    b_plain=((body+seam_boss('b'))^seam_keep('b'))-seam_mouth('b')
+    return a,b_plain,b_plain+seam_detent('b')
@@ -113,4 +230,2 @@
-    # The centre carriage has backup stops at the largest permitted excursion.
-    # The broad terminal grip face meets the palm wall before the backup stop.
-    for sign in (-1,1):
-        bits.append(end(box(-lower,lower,P['stop_inner_y_mm'],guide_end,4.8,P['stop_top_z_mm']),sign))
+    # No separate backup stop block: the bare sled stops on the palm block's inner wall
+    # (stop_inner_y_mm = palm_front_y_mm). The broad terminal grip face still meets that wall first.
@@ -127 +242,4 @@
-        wall=rounded_block(55,117,123,133,0,14,1.5,32)
+        # Thumb wall, brace and root block start one edge radius under the bed plane and are cut off
+        # at it, so their bottom edges are square and the first layer has their full width. The flat
+        # thumb face keeps its place (Y 133) and now runs down to the bed.
+        wall=rounded_block(55,117,123,133,-1.5,14,1.5,32)^box(54,118,122,134,0,20)
@@ -129,3 +247,3 @@
-        brace=rounded_block(-5,5,-length/2-5,length/2+5,0,14,2,32).rotate([0,0,-45]).translate([83,103,0])
-        brace=brace^box(46,117,60,133,-1,20)
-        root=rounded_block(48,63,66,86,0,14,2,32)
+        brace=rounded_block(-5,5,-length/2-5,length/2+5,-2,14,2,32).rotate([0,0,-45]).translate([83,103,0])
+        brace=brace^box(46,117,60,133,0,20)
+        root=rounded_block(48,63,66,86,-2,14,2,32)^box(46,65,64,88,0,20)
@@ -136,4 +254 @@
-    for sign in (-1,1):
-        x0,x1=P['seam_boss_x_mm']
-        boss=rr(x1-x0,2*P['seam_boss_half_y_mm'],2,0,P['seam_boss_top_z_mm'],x=(x0+x1)/2)
-        bits.append(boss if sign>0 else boss.mirror([1,0,0]))
+    # The seam bosses differ between the halves, so frame_halves() adds them (seam_boss).
@@ -242,0 +358,12 @@
+
+def free_travel(part,other,direction,limit,tol=0.001):
+    """Measured free play: how far part moves along direction before it overlaps other (bisection up to limit)."""
+    d=np.asarray(direction,float)
+    def clear(t):return overlap(part.translate([float(v) for v in d*t]),other)<1e-4
+    if clear(limit):return float(limit)
+    lo,hi=0.0,float(limit)
+    while hi-lo>tol:
+        mid=(lo+hi)/2
+        if clear(mid):lo=mid
+        else:hi=mid
+    return round(lo,3)
@@ -298,0 +426 @@
+            # The bottom edge is square, so the flat face starts at the bed (Z 0) and is 12.5 mm high.
@@ -300 +428 @@
-            z0=P['thumb_wall_edge_radius_mm'];z1=P['thumb_wall_height_mm']-z0
+            z0=0.0;z1=P['thumb_wall_height_mm']-P['thumb_wall_edge_radius_mm']
@@ -312 +440 @@
-                pass_check=bool(missing<.0001 and deviation<.00002 and abs(width-57.5)<.0001 and abs(height-11)<.0001)))
+                pass_check=bool(missing<.0001 and deviation<.00002 and abs(width-57.5)<.0001 and abs(height-(z1-z0))<.0001)))
@@ -348,5 +476,2 @@
-    whole=frame();clip_x=P['frame_overall_width_mm']/2+5;clip_y=P['frame_length_mm']/2+5
-    # Half A keeps its own teeth, which reach across the seam; half B gets the matching sockets.
-    teeth=seam_teeth();sockets=seam_teeth(P['seam_fit_mm'])
-    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,35))+(whole^teeth)
-    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,35))-sockets
+    # Half A carries the two hooks, which reach across the seam; half B the sockets and the snap arms.
+    a,b_plain,b=frame_halves()
@@ -355 +480,2 @@
-    a,b,sl,hc=[Manifold(m.to_mesh()) for m in (a,b,sl,hc)]
+    a,b_plain,b,sl,hc=[Manifold(m.to_mesh()) for m in (a,b_plain,b,sl,hc)]
+    ears={'compact_frame_a':brim_ears('a'),'compact_frame_b':brim_ears('b')}
@@ -359 +485,2 @@
-        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'));tp=export_stl(print_copy(m,kind),str(ROOT/'print'/f'{name}.stl'))
+        # The print STL of a frame half carries its one-layer brim ears; the assembly STL does not.
+        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'));tp=export_stl(print_copy(m+ears[name] if name in ears else m,kind),str(ROOT/'print'/f'{name}.stl'))
@@ -378,2 +505,2 @@
-    add('compact_frame_a',a,'frame','#3d6e71',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. Its seam teeth widen as they cross into half B, so the two halves cannot be drawn apart along the pull. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
-    add('compact_frame_b',b,'frame','#3d6e71',notes='Carries the matching sockets. Park the sled fully inside one half, lower this half straight down until the teeth mesh, then slide the sled back to centre and it locks the seam.')
+    add('compact_frame_a',a,'frame','#3d6e71',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. Carries the two seam hooks, one per side: each crosses the seam and has a square shoulder facing the pull, so the two halves cannot be drawn apart along it. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
+    add('compact_frame_b',b,'frame','#3d6e71',notes='Carries the matching sockets; the outboard wall of each socket is a snap arm. With both grips off, park the bare sled fully inside one half, lower the other half straight down and press on the seam bosses until both sides click.')
@@ -454,2 +581,4 @@
-        path('frame_a_lowers_onto_parked_sled',a.translate([0,0,float(distance)]),sl.translate([0,sled_park_y,0])+b,lift_mm=float(distance))
-        path('frame_b_lowers_onto_parked_sled',b.translate([0,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
+        # Half B is taken without its snap ridges here: they pass the hooks by flexing the arms,
+        # which a rigid sweep would report as an interference. The ridges are checked under retention.
+        path('frame_a_lowers_onto_parked_sled',a.translate([0,0,float(distance)]),sl.translate([0,sled_park_y,0])+b_plain,lift_mm=float(distance))
+        path('frame_b_lowers_onto_parked_sled',b_plain.translate([0,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
@@ -461 +590,2 @@
-    retention=[];fit=P['seam_fit_mm']
+    retention=[]
+    # Seated: nothing overlaps. The butt pads touch and every other seam face has its typed gap.
@@ -463,6 +593,5 @@
-    retention.append(dict(kind='seam_teeth_mesh_without_interference',free_overlap_mm3=seated,fit_per_face_mm=fit,
-                          pass_check=seated<0.01))
-    # The taper has to take up the fit before it bites, so bite_mm is where blocking must start.
-    slope=(P['seam_tooth_head_half_mm']-P['seam_tooth_neck_half_mm'])/P['seam_tooth_reach_mm']
-    bite=round(fit/slope,3)
-    for d in (0.1,1.0,2.0):
+    retention.append(dict(kind='seam_hooks_mesh_without_interference',free_overlap_mm3=seated,
+                          fit_sideways_mm=P['seam_fit_x_mm'],fit_shoulder_mm=P['seam_fit_shoulder_mm'],pass_check=seated<0.01))
+    # Square shoulders: the halves can be drawn apart by the shoulder fit and no further.
+    bite=P['seam_fit_shoulder_mm']
+    for d in (bite-0.1,bite+0.3,2.0):
@@ -470,2 +599,2 @@
-        retention.append(dict(kind='seam_teeth_block_horizontal_separation',displacement_mm=d,overlap_mm3=v,
-                              taper_bite_mm=bite,pass_check=(v>0.1) if d>bite+0.2 else True))
+        retention.append(dict(kind='seam_hooks_block_horizontal_separation',displacement_mm=round(d,3),overlap_mm3=v,
+                              shoulder_fit_mm=bite,pass_check=(v>0.1) if d>bite else v<0.01))
@@ -475,2 +604,24 @@
-                          at_1000N_MPa=round(1000/interlock,2) if interlock>0 else None,pass_check=interlock>150))
-    # With the sled centred it lies in both halves, so it blocks the one direction the seam opens.
+                          bearing_at_1000N_MPa=round(1000/interlock,2) if interlock>0 else None,pass_check=interlock>100))
+    # The snap ridges hold the halves together vertically with no sled in the frame at all, both ways.
+    for dz in (1.5,-1.5):
+        v=overlap(a.translate([0,0,dz]),b)
+        retention.append(dict(kind='seam_snap_blocks_vertical_separation_without_sled',lift_mm=dz,overlap_mm3=v,pass_check=v>0.1))
+    # Free play of half A in half B, measured, against the typed fits. The vertical search stops at
+    # 1.5 mm because the ridge is a hump: lifted 2.75 mm, the hook is clear of it again.
+    play=dict(sideways_each_way_mm=free_travel(a,b,[1,0,0],2.0),pull_apart_mm=free_travel(a,b,[0,-1,0],3.0),
+              push_together_mm=free_travel(a,b,[0,1,0],3.0),
+              vertical_up_mm=free_travel(a,b,[0,0,1],1.5),vertical_down_mm=free_travel(a,b,[0,0,-1],1.5))
+    near=lambda got,want:abs(got-want)<0.01
+    retention.append(dict(kind='seam_free_play_measured',**play,
+        pass_check=near(play['sideways_each_way_mm'],P['seam_fit_x_mm']) and near(play['pull_apart_mm'],P['seam_fit_shoulder_mm'])
+                   and play['push_together_mm']<0.01 and near(play['vertical_up_mm'],P['seam_groove_vertical_gap_mm'])
+                   and near(play['vertical_down_mm'],P['seam_groove_vertical_gap_mm'])))
+    # Neither half may stand inside the nominal lower channel beside the seam, and the centred sled
+    # must have its designed sideways room there: both measured, where v18 typed them.
+    half_channel=P['channel_lower_width_mm']/2
+    intrusion=float((fixed^box(-half_channel,half_channel,-60,60,P['floor_thickness_mm'],P['guide_lip_bottom_z_mm'])).volume())
+    sled_side=free_travel(sl,fixed,[1,0,0],2.0)
+    retention.append(dict(kind='frame_clear_of_the_lower_channel_at_the_seam',frame_inside_channel_mm3=intrusion,
+        sled_sideways_free_travel_mm=sled_side,boss_clear_of_channel_wall_mm=P['seam_boss_channel_clear_mm'],
+        pass_check=intrusion<0.01 and sled_side>=0.49))
+    # With the sled centred it lies in both halves as well.
@@ -512 +663,2 @@
-            pass_check=at<0.01 and beyond>0.1 and abs(backup_limit-P['travel_each_mm']-0.5)<0.00001))
+            sled_park_clearance_mm=P['sled_park_clearance_mm'],
+            pass_check=at<0.01 and beyond>0.1 and P['sled_park_clearance_mm']>=1.5))
@@ -549,3 +701,4 @@
-            'To open the frame, push the sled fully into one half again and lift the other half straight up. Nothing has to be unscrewed or released. Then slide a cartridge off the outer end of its rails.'],
-        assembly_order=['Hook each grip tail under the sled rails from the outer end, slide it to the chosen setting and let the teeth drop into the rib.',
-            'Push the sled fully into one half so it clears the seam, lower the other half straight down until the teeth mesh, then slide the sled back to the centre. The sled then lies in both halves and the seam cannot open.',
+            'To open the frame, take off the grip at one end and push the sled fully toward that end; it stops on that half\'s palm wall, clear of the seam. Pick the frame up, and at each side of the seam put the fingertips under the boss of the half that holds the sled and the thumb on top of the other half\'s boss. Squeeze until both sides unclick, then move the half that holds the sled straight up off the hooks. With both grips off either half may be lifted. Nothing has to be unscrewed.'],
+        assembly_order=['With both grips off, push the bare sled fully into one half until it stops against the palm wall. It then ends inside that half, short of the seam.',
+            'Lower the other half straight down over the two hooks and press on the seam bosses until both sides click. The snap ridges then hold the halves together at every sled position.',
+            'Slide the sled to the centre. Lower each grip into the open top between the sled end and its palm wall, slide it inward onto the rails to the chosen setting and let the teeth drop into the rib.',
@@ -556 +709 @@
-            'The seam teeth are vertical walled trapezoids at 14 mm pitch, 6 mm wide where they leave their own half and 10 mm where they reach into the other, 0.25 mm clearance per face. They print as part of the frame halves. Keep them, the rib notches, the grip teeth and the sliding surfaces free of supports.',
+            f'Each side of the seam has one square-shouldered hook on half A in a through socket in half B, whose outboard wall is a {P["seam_arm_thickness_mm"]:g} mm snap arm. Gaps are typed per face: {P["seam_fit_x_mm"]:g} mm sideways, {P["seam_fit_shoulder_mm"]:g} mm at the pull-apart shoulder, {P["seam_fit_tip_mm"]:g} mm at the hook tip; the halves butt on two boss pads only and every other seam face stands back {P["seam_face_relief_mm"]:g} mm. Every bed-side seam edge is relieved {P["seam_bed_chamfer_mm"]:g} mm at 45 degrees. Print at 0.2 mm layers with the seam bosses solid. Keep the hooks, sockets, snap arms, rib notches, grip teeth and sliding surfaces free of supports. The print STL of each frame half carries four one-layer brim ears: peel them off.',
@@ -559 +712 @@
-            'Each thumb contact is an uninterrupted flat upright wrist-facing wall, with 1.5 mm edge rounds. The planar contact starts 1.5 mm above the base. Open diagonal braces are 45 degrees in plan view. Thumb projections remain 60 mm.',
+            'Each thumb contact is an uninterrupted flat upright wrist-facing wall, with 1.5 mm rounds on its top and vertical edges. Its bottom edge is square, as are those of the braces and root blocks, so the planar contact starts at the base and the first layer has the full wall width. Open diagonal braces are 45 degrees in plan view. Thumb projections remain 60 mm.',
@@ -572 +725,3 @@
-        clearances_mm=dict(guide_each_side=0.5,flange_under_lip=0.5,frame_half_play_upper_bound=0.21,total_seam_opening_upper_bound=0.42,
+        clearances_mm=dict(guide_each_side=sled_side,flange_under_lip=0.5,
+            seam_pull_apart_play=play['pull_apart_mm'],seam_sideways_play_each_way=play['sideways_each_way_mm'],
+            seam_vertical_play_each_way=max(play['vertical_up_mm'],play['vertical_down_mm']),sled_park_clearance=P['sled_park_clearance_mm'],
@@ -582,5 +737,6 @@
-        seam_teeth=dict(centres_x_mm=P['seam_tooth_centres_x_mm'],neck_width_mm=2*P['seam_tooth_neck_half_mm'],
-            head_width_mm=2*P['seam_tooth_head_half_mm'],reach_mm=P['seam_tooth_reach_mm'],fit_per_face_mm=P['seam_fit_mm'],
-            clear_of_the_channel=True,
-            assembly='Park the sled fully inside one half, lower the other half on until the teeth mesh, then centre the sled',
-            locked_by='The centred sled, which lies in both halves and blocks the only direction the seam opens'),
+        seam_hooks=dict(outboard_face_x_mm=P['seam_key_out_x_mm'],neck_width_mm=P['seam_key_neck_w_mm'],
+            head_width_mm=P['seam_key_neck_w_mm']+P['seam_key_head_over_mm'],reach_mm=P['seam_key_neck_len_mm']+P['seam_key_head_len_mm'],
+            fit_sideways_mm=P['seam_fit_x_mm'],fit_shoulder_mm=P['seam_fit_shoulder_mm'],fit_tip_mm=P['seam_fit_tip_mm'],
+            boss_inner_face_x_mm=P['seam_boss_x_mm'][0],boss_clear_of_channel_wall_mm=P['seam_boss_channel_clear_mm'],
+            assembly='Both grips off. Park the bare sled fully inside one half, lower the other half on and press the bosses until both sides click, then centre the sled',
+            locked_by='Two snap ridges in half B that sit in grooves on half A\'s hooks, at every sled position; and the sled whenever it lies across the seam'),
@@ -589 +745 @@
-                    'Seam tooth fit, whether the mesh is snug or sloppy on a real printer, and wear after repeated opening',
+                    'Seam hook fit on a real printer, snap arm force, whether both sides click, and wear after repeated opening',
@@ -596 +752 @@
-        seam_teeth_per_side=len(P['seam_tooth_centres_x_mm']),
+        seam_hooks_per_side=1,
```

The two measurement scripts, so the builder can rerun them beside a copy of the edited `build.py` (`python measure.py`, `python measure2.py`), are `measure.py` and `measure2.py` in the scratch folder; their results are quoted in full above.

## 10 Not checked

- No slicer run and no print. Overhang, bridge and first-layer statements come from mesh normals and plan sections, not from a slice.
- Warp, corner lift and shrink are not modelled (K-05). The seam-end lift at which the pull-apart window closes (0.17 to 0.29 mm at typical growth) is calculated with verify_C5's straight-line model, and the extra pressing force (about 30 N per 0.1 mm per seam end) with its 90 N per 0.3 mm flattening estimate.
- The snap arm's stiffness, the click force, friction and wear are calculated only; no finite element run. The squeeze grip of section 6 is not tried on a hand.
- The stresses in section 7 are hand formulas on simplified sections, with no stress concentration factor. The hinge height in case (c) is taken at the pads' top edge; local crushing there is not modelled.
- The as-printed check grows plan sections evenly. The ridge and groove fit as printed is calculated, not simulated; so is the parked sled's as-printed clearance.
- The load the seam really sees in play (K-07) is not measured; the verified statics are used.
- Opening with one grip on was swept at settings 50 and 65 only (55 and 60 lie between them); lifts were straight, not tilted.
- `measure.py` was not rerun after the second round of edits (wing bottoms, ear positions, text), which do not touch the seam; `checks.json`'s seam rows are unchanged.
- The fallback without snap arms (Needs the user's decision 1) is not built.
- The other areas' proposals were not read, so the interfaces in section 8 are stated from this side only.
- `DESIGN_DECISIONS.md` and the seven reviews are not edited. The guide lip (K-13) is not addressed.

## 11 Changed approved features

| feature | old | new | why | cluster |
|---|---|---|---|---|
| Low flat upright thumb faces | Flat face at Y 133, X 58 to 115.5, Z 1.5 to 12.5 (11.0 mm high) above a 1.5 mm bottom radius; first layer of the wall 8.05 mm wide, second layer overhanging it by 0.36 mm | The same face in the same place, flat from Z 0 to 12.5 (12.5 mm high); square bottom edge; first layer 10.0 mm wide (measured). Top and vertical edges keep their 1.5 mm radius | A rounded bottom edge prints its second layer over air (ragged edge) and leaves the thumb tips, the least anchored points of each half, with 80 percent of their contact. Only the bottom edge changes; the face is extended downward, not moved or reshaped. P-09's 0.6 mm chamfer would change the face less (flat from Z 0.6) but leaves 9.0 mm of first layer at the tips where K-05 wants the most; the square edge gives the full 10 mm and is built the same way as the braces | K-09, K-05 |

No other approved feature changes: the palm shape, the 10 mm crimp ledge, the 5 mm crimp-to-palm difference, the four reach settings and the place of the thumb faces are untouched (the build's checks on them pass).

## 12 Needs the user's decision

1. **Does an integral snap arm count as a fastener?** The binding decision is "no metal hardware and no fasteners". The arms are printed in one piece with half B; there is no separate part and the part count stays five (the reading the consolidator gives under K-03; `DESIGN_DECISIONS.md` lines 3 to 6 name fasteners as separate parts, and an earlier fastener-free draft held the halves by integral snap latches). The geometry cannot settle what he meant.
   - **Default built: keep the arms.**
   - If they are ruled out: remove `seam_detent()` from both halves in `frame_halves()`, replace the slot points in `seam_plan('b')` by a plain 2 mm wall, and set `seam_boss_half_y_b_mm` to 18.0. The hooks, fits, pads, chamfers, boss position and park clearance all stay, so K-01, K-02, K-04, K-06 are unaffected. K-03 then rests on the sled lying across the seam, as in v18 (0.213 mm at the reach 90 win, nothing with a grip off); a 25 mm stop nose from hands_table (K-35) would raise the win-stop margin to 25.2 mm. K-08's shear returns to the sled's 0.90 mm. Not built.

## 13 Risks and first-print tests

**Risks.**

1. The click is too stiff or too soft. The force rests on an assumed modulus, an assumed friction and a beam formula. Knobs: `seam_ridge_height_mm` (1.2 to 1.0 cuts the typical deflection from 0.95 to 0.75 mm, about 21 percent less force); `seam_arm_thickness_mm` (force goes with its cube: 1.8 gives 27 percent less, 2.2 gives 33 percent more).
2. A seam end lifts more than the window takes (K-05). At typical growth the halves close freely up to 0.17 to 0.29 mm of seam-end lift; a poor print (g = 0.15) closes freely only to 0.06 to 0.10 mm and needs pressing beyond. The ears at the seam corners and one-spool printing reduce the risk; nothing here measures it. Knob: `seam_fit_shoulder_mm` (each 0.1 mm more adds about 0.06 to 0.10 mm of lift tolerance and 0.1 mm of slack and 0.33 degrees of droop).
3. The slicer's layer-start scar lands on a pad or a shoulder and holds the halves off or tight. Place it on an outboard face.
4. PETG strings or blobs in the 1.4 mm slot or the 0.45 mm gaps. Dry filament; check that the arm is free before the first assembly.
5. A first layer squashed more than the verified foot. The chamfer covers a foot of up to 0.55 mm on layer 1 at poor growth (calculated).
6. The snap arm is on the outside of half B. Prised outward it reaches 4 percent strain at about 6 mm of tip movement (calculated), so a knock will not break it, but a deliberate pry will.
7. Carried by one end with the sled parked the frame hinges about 1 degree (K-08). A print close to CAD size (g = 0.05) gives 1.7 degrees.
8. Held in the air with the palm on the crest at a full 1000 N pull, the hook neck and the guide wall beside the socket run 6 and 11 percent over the 17 MPa target (section 7), still under 55 percent of strength. On a table they carry at most 0.44 of the pull.

**First-print tests**, cheapest first.

1. **Seam coupon**, one side of the seam, before any full half. Clip half A with a box X 44 to 76, Y -20 to 16 and half B with X 44 to 76, Y -1 to 31, full height; print both flat as they lie, from the spool the halves will use. Check:
   - half A's coupon drops into half B's under its own weight to within 2.7 mm of seated, then clicks home under 11 to 13 N on a kitchen scale (one side, so half the pair's figure);
   - pull-apart slack at the pad with a feeler gauge: 0.2 to 0.4 mm expected (0.30 at typical growth). If none, raise `seam_fit_shoulder_mm`;
   - sideways play 0.15 to 0.25 mm each way; vertical play under 0.3 mm;
   - the coupon's length over the pads against CAD: about +0.2 mm expected, which is the stand-off the fits allow for;
   - 50 clicks in and out: force by feel, whitening at the arm root, wear on the ridge.
2. **Full halves, before the ears are peeled.** Slide a feeler under a straightedge at each boss and each thumb tip. At the bosses: up to 0.15 mm, assemble as is; 0.15 to 0.3 mm, expect to press the seam flat while closing; over 0.3 mm, reprint with the bed hotter or the draught removed, or raise `seam_fit_shoulder_mm` by 0.1. At the thumb tips any lift is cosmetic.
3. On a flat table: step between the floors at the seam 0.2 mm or less; the bare sled crosses the seam freely, parks at either end, and the halves then come apart and go together by hand with the steps of section 6.
4. Assembled, with the sled parked and then centred: pick the frame up by one palm end and note the droop and whether either side unclicks. Then open it with the far grip left on (section 6, take apart, step 3).
