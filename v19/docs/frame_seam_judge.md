# frame_seam: judge's final design (`frame_seam_judge`)

Area `frame_seam`, clusters K-01 to K-09. This file stands alone: the builder does not need the three proposals.

Conventions.

- `build.py:<n>` is line n of v18's `v18\cad\build.py` (read only, 645 lines, SHA-256 3d4f3db3...9764).
- X across, Y along the pull (half A negative, half B positive), Z up, millimetres. Seam plane Y = 0. Features are
  given for the +X side; the -X side is the mirror image.
- Half A is `compact_frame_a`, half B is `compact_frame_b`.
- The three proposals: LC = `frame_seam_least_change.md`, RP = `frame_seam_robust_prototype.md`,
  PF = `frame_seam_print_first.md`.
- "Measured (judge)" = read on the judge's build copy by the named script in
  `v19\review\panel\work\frame_seam_judge\`. "Measured (PF)" = read by the print-first designer's scripts
  (`measure.py`, `measure2.py`) on that designer's build copy. The default build of this design is the same solid as
  PF's: all five part volumes agree to 0.001 mm3 and the seam rows of `checks.json` are the same (section 7), so
  those numbers carry over. "Calculated" = by hand.
- Print deviations used throughout (verified, ADDENDUM section 2): wall growth g = 0.05 to 0.15 mm per face
  ("typical" = 0.10, "poor" = 0.15); residual first-layer foot e up to 0.15 mm per face, layer 1 only.

## 1. Scores

| criterion | LC (least change) | RP (robust prototype) | PF (print first) |
|---|---|---|---|
| 1. Resolves every confirmed critical and major cluster | 3. K-01, K-02, K-04 yes; K-03 by a spring catch; K-05 only partly: the thumb-wall bottoms stay rounded (written before the addendum). Pays for K-01 with 0.58 mm of seam slack on a typical print, 1.23 mm in CAD | 5. All five. K-03 by a positive lock along the pull and vertically; K-05 fixes built in | 4. All five. K-03 by a spring catch that a 22 to 26 N shear undoes (harmless, but the lock is a spring) |
| 2. Support-free functional faces, overhangs and bridges | 3. 45 degree chamfers, no supports; a 1.2 mm slot beside a 30 mm free rail; the thumb-wall bottom overhang of K-09 stays; nothing sliced | 4. No sloped face shallower than 44 degrees (measured), every bottom edge square; a 0.8 mm tip gap and a 0.25 mm notch fit are small for PETG; nothing sliced | 5. Vertical or 45 degrees everywhere (measured); sections grown to the worst print stay clear (measured); relief left over tabulated against the verified foot; ears checked against keep-out zones; nothing sliced |
| 3. Strength against 17 / 9 MPa | 3. At most 12.1 MPa at 1000 N of seam tension, 6.6 across layers; arm root 16.2 typical and 18.4 to 20.5 while snapping (misses by 1.4 to 3.5); the free prong reaches 34 MPa under 10 N sideways | 4. At most 14.4 on measured sections (14.8 at 1170 N); ridge 8.9 of 9 at an assumed 300 N; ridge bearing 17.9 (misses by 0.9); inboard wall 30.6 if lip and floor do not share | 4. At most 13.7 at 1000 N of seam tension, all in-plane; misses only hand-held with the palm on the crest: 18.0 and 18.8 (by 1.0 and 1.8); hand formulas |
| 4. Assembly and disassembly by hand | 3. Lower and click, lift apart; but about 1.9 degrees of hinge on a typical print, and two prongs that stand 12.5 mm proud of a loose half A | 2. Needs a 7 mm offset and a sideways slide; both grips must come off (measured: blocked at settings 55 to 65) where v18 needs one; a closing bay beside each hook; the way to undo it is not obvious | 4. Lower, free until the last 2.7 mm, click; only the parking-side grip comes off (measured clear); undone by a two-finger squeeze at each side |
| 5. Binding decisions kept, approved features changed only as far as needed | 3. Five parts, two pieces; integral snap flagged, with a switch; leaves the K-09 fix off the thumb wall, which the addendum now makes the default | 3. Five parts, two pieces; thumb face changed only at its bottom edge; has an integral spring finger but lists no decision; makes taking apart harder | 4. Five parts, two pieces; thumb face changed only at its bottom edge, listed; integral snap flagged with default and fallback |
| 6. Simplicity and first-print risk | 3. Fewest edits, but the copy stops on three v18 checks left unrepaired, and the one fit number turns into 2.24 times its size in seam slack | 2. About 35 new parameters and eight interacting features per joint; a join motion new to the project; the build passes | 4. Hook, socket, arm, ridge; a fit typed per face; the build passes every check; four mesh faults already found and fixed; click force only calculated |
| 7. Conflicts with the other areas | 3. Keep-out outboard of half A's boss (X 74 to 78.6, Y -19 to 13.5); sled, lip and travel untouched | 3. Boss grows to X 83 and to 24 mm each side of the seam at all four corners; halves must stay congruent (marks); both grips off changes the sled_grips steps | 4. Boss to X 73.4; the only keep-out is half B's arm; lip, flange, sled and travel untouched; a wider crimp bar clears by 2 to 3 mm |
| **total** | **21** | **23** | **29** |

Criterion 7 was read again against sections 1 to 4 of `hands_table_design.md` (all that existed, section 5): the
scores stay. All three proposals need the same adjustments for that design.

### Choice: PF (print first) is the base

- It keeps the join the user already knows from v18: one half lowered straight onto the other. Only the grip on the
  parking side has to come off, as in v18 (measured (PF)). RP's sideways slide needs both grips off and a 7 mm
  offset, so RP makes taking the device apart harder.
- Its fits are typed per face (0.45 sideways, 0.70 shoulder, 0.90 tip), so a wide print window does not become seam
  slack. LC's tapered tooth turns 0.55 mm of fit into 1.23 mm of slack.
- The direction it leaves to a spring is vertical, which table play loads least (both palms press down). RP leaves
  the sideways direction to a spring whenever the sled is not across the seam, and with the sled across, a sideways
  push on one half lands on the sled's flanges.
- Its edited build runs to the end with every check passing, and it carries the most print evidence.
- "No fasteners" does not separate the three: each holds the halves with an integral printed spring (LC a detent
  arm, RP a click finger, PF a snap arm). Whether that counts as a fastener goes to the user (section 6), with a
  fallback that is one parameter and was built once.

## 2. Final design

### 2.1 Concept

1. The halves join as in v18: one is lowered straight onto the other. Both print flat, table face on the bed. Every
   new seam face is vertical or at 45 degrees: no supports and no bridges at the seam.
2. Half A carries one square-shouldered hook per side; half B has a through socket for it. Gaps are typed per face:
   0.45 mm sideways, 0.70 mm at the pull-apart shoulder, 0.90 mm at the tip.
3. The halves touch on two boss pads only. Every other seam face stands back 0.2 mm per half. Every bed-side seam
   edge has a 0.8 mm x 45 degree chamfer.
4. Vertical lock: the outboard wall of each socket is a 2.0 mm snap arm; its ridge sits in a V groove low on the
   hook. It holds the halves together at every sled position and with no sled. One parameter, `seam_snap_enabled`,
   removes it (section 6).
5. The boss inner face is derived from the channel wall (X 47.000), so a boss cannot be typed into the sled's path
   again.
6. The bare sled stops on the palm wall and parks 1.787 mm clear of the seam. The build stops if that margin falls
   under `sled_park_clearance_min_mm` (1.5).
7. For bed adhesion every wing bottom edge is square (thumb wall included: a changed approved feature, section 6)
   and each print STL carries four one-layer ears.
8. Strength: on a table the seam is in compression and the pads carry 1000 N at 3.2 MPa. Off the table the hooks
   carry 1000 N of seam tension at 13.9 MPa or less, all in the layer plane (section 2.7).

### 2.2 Parameters

Every changed `build.py` parameter and typed number. "judge" marks the two additions made on top of PF's build.

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| `seam_boss_x_mm` | [46.0, 70.0], typed (`build.py:59`) | derived: [`channel_lower_width_mm`/2 + `seam_boss_channel_clear_mm`, `seam_key_out_x_mm` + `seam_fit_x_mm` + `seam_arm_thickness_mm`] = [47.000, 73.4] | The inner face follows the channel and cannot be typed inside it. The outer face follows the snap arm. | K-02, K-06 |
| `seam_boss_channel_clear_mm` (new) | none (the boss stood 0.369 inside the channel) | 0.631 | Boss face 0.631 mm outboard of the channel wall: more than the 0.45 mm the halves can shift sideways. | K-02 |
| `seam_boss_half_y_mm` | 18.0, both halves (`build.py:59`) | 18.0, half A (and half B when the catch is off) | Unchanged. | - |
| `seam_boss_half_y_b_mm` (new) | none | 28.0 | Half B's boss reaches past the snap arm's root at Y 25. | K-03 |
| `seam_boss_end_y_b_mm` (new, derived; judge) | none | `seam_boss_half_y_b_mm` if `seam_snap_enabled`, else `seam_boss_half_y_mm` | The boss length follows the switch. | K-03 |
| `seam_tooth_centres_x_mm`, `seam_tooth_neck_half_mm`, `seam_tooth_head_half_mm`, `seam_tooth_reach_mm`, `seam_fit_mm` | [58.0], 4.0, 8.0, 6.0, 0.2 (`build.py:62-63`) | deleted | The tapered tooth is replaced by a square-shouldered hook. | K-01 |
| `seam_key_out_x_mm` (new) | none | 70.95 | The hook's straight outboard face. Puts the socket's inboard wall at X 53.5, which leaves 7.131 mm of guide wall beside the socket in half B. | K-01, K-06 |
| `seam_key_neck_w_mm` (new) | none (the tooth was 10.0 wide at the seam) | 12.0 | Neck section for the hook load, which acts 8.9 mm off the neck's centre. | K-06, K-07 |
| `seam_key_head_over_mm` (new) | none | 5.0 | Head overhang toward the channel: 2.45 mm of flat shoulder contact after the corner radii. | K-01, K-06 |
| `seam_key_neck_len_mm` (new) | none | 7.0 | With the shoulder fit, leaves a 6.3 mm jaw in half B. | K-06 |
| `seam_key_head_len_mm` (new) | none | 7.0 | Depth of the head ear. | K-06 |
| `seam_fit_x_mm` (new) | 0.2 as `seam_fit_mm` (0.09 to 0.10 flank clearance in the mesh) | 0.45 | Sideways faces: 0.25 / 0.15 mm as printed (typical / poor). | K-01, K-05 |
| `seam_fit_shoulder_mm` (new) | none (0.21 mm of slack came from the taper) | 0.70 | Four faces grow, so it must exceed 4 x 0.15 = 0.60. Pull-apart slack as printed 0.50 / 0.30 / 0.10 at g = 0.05 / 0.10 / 0.15. | K-01, K-05 |
| `seam_fit_tip_mm` (new) | 0.2 | 0.90 | The tip is never a contact face. | K-01 |
| `seam_face_relief_mm` (new) | 0 (butt faces coincident) | 0.2 per half | Every seam face except the two boss pads stands back, so the contact is where it was designed. | K-01 |
| `seam_bed_chamfer_mm` (new) | 0 | 0.8 | Bed-edge relief on every seam edge: layer 1 set back 0.7, layer 2 0.5, layer 3 0.3, layer 4 0.1. After 0.15 growth and a 0.15 foot, 0.40 of layer 1's set-back is left. | K-01 (and K-25) |
| `seam_socket_lead_in_mm` (new) | 0 | 1.0 | 45 degree lead-in on the top edges of the socket and of half B's pads. | K-01 |
| `seam_key_top_chamfer_mm` (new) | 0 | 0.6 | Top edges of the hook and of half A's pads; lead-in when half B is the one lowered. | K-01 (and K-46) |
| `seam_mouth_relief_mm` (new) | none | 0.6 | Eases the channel's own edges at the seam, so a step of up to 0.45 mm between the halves cannot catch the sled. | K-03, K-08 |
| `seam_snap_enabled` (new; judge, from LC's `detent_enabled`) | none | True | One switch for the whole catch. False builds the same seam with no slot, ridge, groove or cams, and half B's boss ending at Y 18. | K-03 |
| `seam_arm_thickness_mm` (new) | none | 2.0 | Snap arm thickness. Force goes with its cube. | K-03 |
| `seam_arm_root_y_mm` (new) | none | 25.0 | Arm length: 21.4 mm from root to ridge centre. | K-03 |
| `seam_arm_tip_gap_mm` (new) | none | 0.6 | The arm stops 0.6 mm short of the seam plane; never a contact. | K-03 |
| `seam_arm_slot_mm` (new) | none | 1.4 | Frees the arm from the boss between the socket and the root; about 1.1 mm as printed. | K-03 |
| `seam_ridge_height_mm` (new) | none | 1.2 | Ridge on the arm. The arm must move 1.2 - 0.45 = 0.75 mm in CAD (0.95 typical as printed) for the hook to pass. | K-03 |
| `seam_ridge_centre_z_mm` (new) | none | 3.2 | Low, so half A drops freely until the last 2.7 mm. On a layer boundary, so the ridge slices symmetrically. | K-03 |
| `seam_ridge_tip_flat_mm` (new) | none | 0.3 | Blunt tip, one and a half layers. | K-03 |
| `seam_ridge_y_mm` (new) | none | [1.6, 5.6] | Ridge 4.0 mm long near the arm's tip. | K-03 |
| `seam_groove_vertical_gap_mm` (new) | none | 0.45 | The groove is the ridge plus 0.45 mm vertically (0.318 square to the flank): 0.218 / 0.118 / 0.018 as printed at g = 0.05 / 0.10 / 0.15, so no preload at rest. | K-03, K-08 |
| `seam_groove_start_y_mm` (new) | none | 1.0 | Groove and cams start 1.0 mm from the seam plane, so the neck root keeps its full section. | K-03 |
| `seam_cam_chamfer_mm` (new) | none | 1.4 | Cam on the hook's bottom and top outboard edges. Larger than the largest arm deflection, 1.20 mm. | K-03 |
| `brim_ear_diameter_mm`, `brim_ear_height_mm` (new) | none | 12.0, 0.2 | Hold-down ears, in the print STL only; positions typed in `brim_ears()`. | K-05 |
| `stop_inner_y_mm` | `sled_length_mm`/2 + `travel_each_mm` + `backup_stop_clearance_mm` = 110.287 (`build.py:83`) | = `palm_front_y_mm` = 111.787 | The bare sled stops on the palm wall. The channel is no longer tied to the win travel. | K-04 |
| `backup_stop_clearance_mm` | 0.5, typed (`build.py:17`) | derived: `stop_inner_y_mm` - `sled_length_mm`/2 - `travel_each_mm` = 2.000 | Follows from the line above. | K-04 |
| `sled_park_clearance_mm` (new, derived) | none (0.287, unnamed) | `stop_inner_y_mm` - `sled_length_mm` = 1.787 | Names the margin. | K-04 |
| `sled_park_clearance_min_mm` (new; judge, from RP's `sled_park_margin_min_mm`) | none | 1.5 | Named minimum. Asserted as soon as the margin is derived, before any geometry is built, and used by the backup stop check. | K-04 |
| `channel_length_mm` | 220.574 | 223.574 (`build.py:84`, line unchanged) | Follows from `stop_inner_y_mm`. | K-04 |
| `stop_top_z_mm` | 10.0 (`build.py:17`) | deleted | The backup stop block is gone. | K-04 |
| thumb wall, typed at `build.py:127` | `rounded_block(55,117,123,133,0,14,1.5,32)`: bottom edge rounded 1.5 | `rounded_block(55,117,123,133,-1.5,14,1.5,32)^box(54,118,122,134,0,20)` | Square bottom edge: first layer 10.0 mm wide instead of 8.05 (measured (PF)); the flat thumb face runs down to the bed. Changed approved feature, section 6. | K-09, K-05 |
| brace and root block, typed at `build.py:129-131` | start at Z 0 with every edge rounded 2 mm; brace clipped by `box(46,117,60,133,-1,20)` | start at Z -2 and are cut off at Z 0 (`box(46,117,60,133,0,20)` and `^box(46,65,64,88,0,20)`) | Square bottom edges: the first layer has their full width. | K-09, K-05 |
| thumb face check, `build.py:300` and `build.py:312` | flat face checked from Z 1.5 to 12.5, height typed 11 | from Z 0 to 12.5, height `z1-z0` = 12.5 | Follows the square bottom edge; the check passes. | K-09 |

Unchanged and relied on: `channel_lower_width_mm` 92.738, `channel_upper_width_mm` 82.545, `floor_thickness_mm` 5.0,
`guide_lip_bottom_z_mm` 9.9, `guide_top_z_mm` 16.0, `seam_boss_top_z_mm` 19.0, `sled_length_mm` 110.0,
`palm_front_y_mm` 111.787, `travel_each_mm` 54.787, `frame_main_width_mm` 114.0.

Typed inside the new functions rather than named: the plan corner radii (in `seam_plan()`); half A's boss running
2.0 mm past the hook tip and half B's boss starting 1.0 mm behind the seam (in `seam_boss()`; the seam plan cuts
both back); the ear positions (in `brim_ears()`); the 0.01 mm overlap between chamfer slabs (in `layered()`).

### 2.3 New and changed features

#### Half A, `compact_frame_a`

- **Seam boss.** X 47.0 to 73.4, Y -18.0 to 0, Z 0 to 19, corner radius 2. (v18: X 46.0 to 70.0.)
- **Hook**, one per side, growing out of the boss across the seam, Z 0 to 19.
  - Neck: X 58.95 to 70.95 (12.0 wide), Y 0 to 7.0.
  - Head: X 53.95 to 70.95 (17.0 wide), Y 7.0 to 14.0. The 5.0 mm overhang points toward the channel.
  - Shoulder (the face that stops the halves being drawn apart): the plane Y = 7.0, facing the seam, flat from
    X 54.75 to 57.95.
  - Outboard face: one plane at X 70.95 from the seam to the tip.
  - Plan radii: neck root 1.5 at (58.95, 0) and 1.0 at (70.95, 0); inside corner under the head 1.0 at (58.95, 7.0);
    head corners 0.8 at (53.95, 7.0), 1.5 at (53.95, 14.0) and 1.5 at (70.95, 14.0).
- **Detent on the hook's outboard face**, from Y 1.0 to the tip.
  - V groove: apex at X 69.6, Z 3.2; opening on the face from Z 1.85 to Z 4.55; both flanks at 45 degrees.
  - Cam chamfers 1.4 mm x 45 degrees on the bottom edge (Z 0 to 1.4) and the top edge (Z 17.6 to 19).
- **Butt pad.** The plane Y = 0, X 47.0 to 57.45, Z 0.8 to 18.4.
- **Relieved seam faces.** For X under 47.0 (floor Z 0 to 5, the inner 0.631 mm of the guide wall, the lip) the seam
  face is at Y = -0.2.
- **Edges.** 0.8 mm x 45 degree chamfer on the bed edge of the whole seam outline (pads, neck, head, relieved
  faces); 0.6 mm x 45 degrees on its top edge. Each chamfer is modelled as one 0.2 mm slab per printed layer.

#### Half B, `compact_frame_b`

- **Seam boss.** X 47.0 to 73.4, Y 0 to 28.0, Z 0 to 19, corner radius 2 at Y 28. (v18: X 46.0 to 70.0, Y 0 to 18.)
- **Socket**, one per side, cut right through, Z 0 to 19.
  - Neck slot: X 58.5 to 71.4, Y 0 to 6.3.
  - Pocket: X 53.5 to 71.4, Y 6.3 to 14.9.
  - Jaw (the part of half B the hook's shoulder bears on): X 53.5 to 58.5, Y 0 to 6.3; its bearing face is the plane
    Y = 6.3, flat from X 54.5 to 57.2.
  - Plan radii: 2.5 at (58.5, 0); 1.3 at (58.5, 6.3); 1.0 at (53.5, 6.3); 1.5 at (53.5, 14.9); 0.6 at (70.0, 14.9).
- **Snap arm**: the socket's outboard wall. X 71.4 to 73.4 (2.0 thick), Y 0.6 (tip) to 25.0 (root), Z 0 to 19. Freed
  from the boss by a slot X 70.0 to 71.4, Y 14.9 to 25.0, with a 0.69 radius end. Tip corner radius 0.5. Outboard of
  it is free air.
- **Ridge** on the arm's inner face: Y 1.6 to 5.6; base Z 1.85 to 4.55 at X 71.4; tip flat at X 70.2, Z 3.05 to
  3.35; both flanks at 45 degrees. The tip stands 0.75 mm inside the plane of the hook's outboard face.
- **Butt pad.** The plane Y = 0, X 47.0 to 56.0, Z 0.8 to 18.0.
- **Relieved seam faces.** For X under 47.0 the seam face is at Y = +0.2.
- **Edges.** 0.8 mm x 45 degree chamfer on the bed edge of the whole seam outline (pads, jaw, socket, slot, arm
  inner face and tip, relieved faces); 1.0 mm x 45 degree lead-in on its top edge. The arm's outer face and the
  boss's outer faces have no chamfer.

#### Both halves

- **Fits, seated** (measured (PF); the build's own rows agree: sideways 0.449, pull apart 0.699, up and down 0.45):
  sideways 0.45 mm on both sides of the neck and on the head's inboard side; shoulder 0.70; tip 0.90; pads 0; arm
  tip to half A 0.60; floors, walls and lips 0.40 apart (0.2 per half).
- **Channel mouth.** The floor's top edge, the guide wall faces and the lip's underside and inner face are eased
  0.6 mm x 45 degrees over the 0.6 mm next to each relieved seam face (Y 0.2 to 0.8), in three 0.2 mm steps
  (`seam_mouth()`).
- **Backup stop block removed** (v18: X -46.369 to 46.369, Y 110.287 to 120.4, Z 4.8 to 10, `build.py:113-116`). The
  channel floor now runs flat to the palm block's inner wall at Y 111.787, which is the bare sled's stop. With v18's
  grips the grip face still meets that wall first at every setting (2.0 mm before the sled would, at reach 90).
- **Wing bottom edges.** The thumb wall, the diagonal brace and the root block are each built from one edge radius
  under the bed (Z -1.5, -2, -2) and cut off at Z 0: square bottom edges, full width on the first layer. Top and
  vertical edges keep their radii (1.5 mm on the wall, 2 mm on the brace and root). The flat thumb face keeps its
  place (Y 133, X 58 to 115.5) and now runs from Z 0 to 12.5. The hands and table design reshapes the same wall
  further (section 5); this area needs only the square bottom edge.
- **Brim ears**, print STL only: discs 12 mm across and 0.2 mm high, four per half, mirrored in X (measured (PF)).
  - Half A: (115, -128) under each thumb wall tip, 71.6 mm2 of the disc on the wall; (76.4, -6.5) at each boss's
    seam corner, 3 mm over the boss's outer face, 22.1 mm2 on the part, 0.5 mm short of the seam plane.
  - Half B: (115, 128) under each thumb wall tip; (64.0, 32.0) on each boss's far end face (Y 28), 12.4 mm2 on the
    part. Not at the boss's outer corner: a disc there would bridge the slot behind the snap arm.
  - No disc touches the seam plane, a socket, the slot, a snap arm's inner face or any mating face. The assembly
    STLs do not have them.

#### Fallback, `seam_snap_enabled=False` (built once, section 7)

- Half A: no groove and no cams; the hook's outboard face carries the same 0.8 and 0.6 mm edge chamfers as the rest
  of the seam outline.
- Half B: the socket's outboard wall is a plain 2.0 mm wall joined to the boss (no slot, no ridge); the pocket's
  outboard end corner has a 1.0 radius at (71.4, 14.9); the boss ends at Y 18.0; the boss ear moves to (64.0, 22.0).
- Everything else is the same: hooks, fits, pads, chamfers, boss position, park clearance.

### 2.4 Exact edits to `build.py`

The whole change, as a unified diff from v18's `build.py` (SHA-256 3d4f3db3...9764, 645 lines) to the judge's build
copy (824 lines, SHA-256 95b1bd9a...4023): 19 hunks, 253 lines added, 74 removed. It is PF's edit plus the judge's
two additions (`seam_snap_enabled` with its branches, and `sled_park_clearance_min_mm` with its assert). `cadlib.py`
and `threads.py` are unchanged. This is the file that was built for section 7: its hash is the one recorded in that
build's `checks.json`. The diff was made with Python's `difflib.unified_diff` (2 lines of context) on the two files
read as lines; applied to v18's file it gives the built file line for line (checked once, section 7). Changes from
the other areas land on other lines, except those listed in section 5.

~~~diff
--- v18/cad/build.py
+++ v19/cad/build.py
@@ -9,11 +9,11 @@
 import numpy as np
 import trimesh
-from manifold3d import Manifold, Mesh
-from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl
+from manifold3d import Manifold, Mesh, CrossSection, JoinType, OpType
+from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl, poly
 ROOT=Path(__file__).resolve().parents[1]
 P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
        frame_length_mm=266.0,frame_main_width_mm=114.0,frame_overall_width_mm=234.0,frame_max_height_mm=33.8,
        floor_thickness_mm=5.0,channel_lower_width_mm=92.738,channel_upper_width_mm=82.545,
-       stop_top_z_mm=10.0,backup_stop_clearance_mm=0.5,guide_end_y_mm=120.4,
+       guide_end_y_mm=120.4,
        sled_length_mm=110.0,sled_base_width_mm=91.738,sled_body_width_mm=81.545,sled_deck_width_mm=81.545,
        sled_bottom_z_mm=5.4,sled_base_top_z_mm=9.4,sled_deck_top_z_mm=11.0,guide_lip_bottom_z_mm=9.9,guide_top_z_mm=16.0,
@@ -56,11 +56,33 @@
        fastener_free_grip='Tail hook on the dovetail rails plus two drop-in teeth in a notched central rib; no bolt, key, cover or spring',
        dovetail_roof_thickness_mm=3.2,sled_central_bridge_top_z_mm=18.8,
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
+       # seam_snap_enabled=False builds the same seam without the catch (no slot, ridge, groove or cams;
+       # half B's boss ends at seam_boss_half_y_mm): for the case that an integral snap is ruled out.
+       seam_snap_enabled=True,
+       seam_arm_thickness_mm=2.0,seam_arm_root_y_mm=25.0,seam_arm_tip_gap_mm=0.6,seam_arm_slot_mm=1.4,
+       seam_ridge_height_mm=1.2,seam_ridge_centre_z_mm=3.2,seam_ridge_tip_flat_mm=0.3,seam_ridge_y_mm=[1.6,5.6],
+       seam_groove_vertical_gap_mm=0.45,seam_groove_start_y_mm=1.0,seam_cam_chamfer_mm=1.4,
+       brim_ear_diameter_mm=12.0,brim_ear_height_mm=0.2,
+       # Least distance the parked bare sled must keep from the seam plane (asserted below).
+       sled_park_clearance_min_mm=1.5,
        palm_actual_max_z_mm=33.8,crimp_to_palm_height_difference_mm=5.0)
+P['seam_boss_x_mm']=[P['channel_lower_width_mm']/2+P['seam_boss_channel_clear_mm'],
+                     P['seam_key_out_x_mm']+P['seam_fit_x_mm']+P['seam_arm_thickness_mm']]
+# Half B's boss is longer only to carry the snap arm's root.
+P['seam_boss_end_y_b_mm']=P['seam_boss_half_y_b_mm'] if P['seam_snap_enabled'] else P['seam_boss_half_y_mm']
 angle=math.radians(P['palm_pitch_deg'])
 P['palm_horizontal_run_mm']=P['palm_nominal_slope_length_mm']*math.cos(angle)
@@ -81,5 +103,9 @@
 P['default_travel_total_mm']=sum(win_travel(hp) for hp in P['hold_defaults'].values())
 P['minimum_configured_travel_mm']=2*min(win_travel(hp) for hp in P['hold_positions_mm'])
-P['stop_inner_y_mm']=P['sled_length_mm']/2+P['travel_each_mm']+P['backup_stop_clearance_mm']
+# The bare sled's stop is the palm wall itself, so the channel no longer depends on the win travel.
+P['stop_inner_y_mm']=P['palm_front_y_mm']
+P['backup_stop_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']/2-P['travel_each_mm']
+P['sled_park_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']
+assert P['sled_park_clearance_mm']>=P['sled_park_clearance_min_mm'],'The parked sled does not clear the seam plane by enough: shorten the sled or move the palm wall'
 P['channel_length_mm']=2*P['stop_inner_y_mm']
 
@@ -88,18 +114,125 @@
 def end(m,sign): return m if sign>0 else m.rotate([0,0,180])
 def at_hold(m,sign,hp): return end(m.translate([0,hp,0]),sign)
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
     """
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
+        if P['seam_snap_enabled']:
+            side=fillet_pts([(xi,far),(xi,0),(xo-nw-cx,0),(xo-nw-cx,ln-cs),(xo-nw-ov-cx,ln-cs),(xo-nw-ov-cx,ln+lh+ct),
+                             (sx,ln+lh+ct),(sx,ry),(xa,ry),(xa,tip),(wide,tip),(wide,far)],
+                            [0,0,2.5,1.3,1.0,1.5,0.6,0.69,0.69,0.5,0,0],n=8)
+        else:
+            # No catch: the socket's outboard wall is a plain wall joined to the boss, with no slot behind it.
+            side=fillet_pts([(xi,far),(xi,0),(xo-nw-cx,0),(xo-nw-cx,ln-cs),(xo-nw-ov-cx,ln-cs),(xo-nw-ov-cx,ln+lh+ct),
+                             (xa,ln+lh+ct),(xa,tip),(wide,tip),(wide,far)],
+                            [0,0,2.5,1.3,1.0,1.5,1.0,0.5,0,0],n=8)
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
+    else:y0,y1=-1.0,P['seam_boss_end_y_b_mm']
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
+    spots=[(115.0,128.0),(xo-9.4,P['seam_boss_end_y_b_mm']+d/2-2.0)] if half=='b' else [(115.0,-128.0),(xo+3.0,-(d/2+0.5))]
+    return union_all([cyl(d,h,0,sx*x,y) for x,y in spots for sx in (-1,1)])
+
+def frame_halves():
+    """Half A, half B without its snap ridges, and half B. The ridge-free half B is for path checks:
+    the ridge passes the hook by flexing the arm, which a rigid sweep cannot show.
+    With seam_snap_enabled=False the detent (groove, cams, ridge) is left out of both halves."""
+    body=frame()
+    a=(body+seam_boss('a'))^seam_keep('a')
+    b_plain=((body+seam_boss('b'))^seam_keep('b'))-seam_mouth('b')
+    if not P['seam_snap_enabled']:return a-seam_mouth('a'),b_plain,b_plain
+    return a-seam_detent('a')-seam_mouth('a'),b_plain,b_plain+seam_detent('b')
 
 def frame():
@@ -111,8 +244,6 @@
         lip=box(upper,outer,-guide_end,guide_end,P['guide_lip_bottom_z_mm'],P['guide_top_z_mm'])
         bits += [side if s>0 else side.mirror([1,0,0]),lip if s>0 else lip.mirror([1,0,0])]
-    # The centre carriage has backup stops at the largest permitted excursion.
-    # The broad terminal grip face meets the palm wall before the backup stop.
-    for sign in (-1,1):
-        bits.append(end(box(-lower,lower,P['stop_inner_y_mm'],guide_end,4.8,P['stop_top_z_mm']),sign))
+    # No separate backup stop block: the bare sled stops on the palm block's inner wall
+    # (stop_inner_y_mm = palm_front_y_mm). The broad terminal grip face still meets that wall first.
     palm_profile=fillet_pts([(P['palm_front_y_mm'],0),(P['palm_rear_y_mm'],0),
                              (P['palm_rear_y_mm'],P['palm_rear_top_z_mm']),
@@ -125,17 +256,17 @@
     # Diagonal ribs are 45 degrees in plan; all material grows from bed.
     for xs in (-1,1):
-        wall=rounded_block(55,117,123,133,0,14,1.5,32)
+        # Thumb wall, brace and root block start one edge radius under the bed plane and are cut off
+        # at it, so their bottom edges are square and the first layer has their full width. The flat
+        # thumb face keeps its place (Y 133) and now runs down to the bed.
+        wall=rounded_block(55,117,123,133,-1.5,14,1.5,32)^box(54,118,122,134,0,20)
         length=math.sqrt(60**2+60**2)
-        brace=rounded_block(-5,5,-length/2-5,length/2+5,0,14,2,32).rotate([0,0,-45]).translate([83,103,0])
-        brace=brace^box(46,117,60,133,-1,20)
-        root=rounded_block(48,63,66,86,0,14,2,32)
+        brace=rounded_block(-5,5,-length/2-5,length/2+5,-2,14,2,32).rotate([0,0,-45]).translate([83,103,0])
+        brace=brace^box(46,117,60,133,0,20)
+        root=rounded_block(48,63,66,86,-2,14,2,32)^box(46,65,64,88,0,20)
         wing=wall+brace+root
         palm+=wing if xs>0 else wing.mirror([1,0,0])
     for sign in (-1,1):
         bits.append(end(palm,sign))
-    for sign in (-1,1):
-        x0,x1=P['seam_boss_x_mm']
-        boss=rr(x1-x0,2*P['seam_boss_half_y_mm'],2,0,P['seam_boss_top_z_mm'],x=(x0+x1)/2)
-        bits.append(boss if sign>0 else boss.mirror([1,0,0]))
+    # The seam bosses differ between the halves, so frame_halves() adds them (seam_boss).
     return union_all(bits)
 
@@ -241,4 +372,16 @@
     assert a.volume()>0 and b.volume()>0,'Empty operand in fit check'
     return max(0.,float((a^b).volume()))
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
 
 def exported_contact_and_ramp_measurements(exported):
@@ -297,6 +440,7 @@
             # This rectangle includes the entire former concave opening; its
             # full planar coverage fails if any of that recess remains.
+            # The bottom edge is square, so the flat face starts at the bed (Z 0) and is 12.5 mm high.
             x0=58.0;x1=P['thumb_outer_x_mm']-P['thumb_wall_edge_radius_mm']
-            z0=P['thumb_wall_edge_radius_mm'];z1=P['thumb_wall_height_mm']-z0
+            z0=0.0;z1=P['thumb_wall_height_mm']-P['thumb_wall_edge_radius_mm']
             target=polygon_box(x0,z0,x1,z1);patch=face.intersection(target)
             missing=target.difference(face).area
@@ -310,5 +454,5 @@
                 verified_flat_contact_area_mm2=float(patch.area),missing_flat_contact_area_mm2=float(missing),
                 maximum_contact_plane_deviation_mm=deviation,recess_depth_mm=P['thumb_recess_depth_mm'],
-                pass_check=bool(missing<.0001 and deviation<.00002 and abs(width-57.5)<.0001 and abs(height-11)<.0001)))
+                pass_check=bool(missing<.0001 and deviation<.00002 and abs(width-57.5)<.0001 and abs(height-(z1-z0))<.0001)))
             # Root/tip rounding is excluded: inspect straight long side faces.
             a=sx*tri[:,:,0].mean(axis=1);b=sy*tri[:,:,1].mean(axis=1)
@@ -346,16 +490,16 @@
 def main():
     for folder in ('assembly','print'): (ROOT/folder).mkdir(exist_ok=True)
-    whole=frame();clip_x=P['frame_overall_width_mm']/2+5;clip_y=P['frame_length_mm']/2+5
-    # Half A keeps its own teeth, which reach across the seam; half B gets the matching sockets.
-    teeth=seam_teeth();sockets=seam_teeth(P['seam_fit_mm'])
-    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,35))+(whole^teeth)
-    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,35))-sockets
+    # Half A carries the two hooks, which reach across the seam; half B the sockets and the snap arms.
+    a,b_plain,b=frame_halves()
+    snap=P['seam_snap_enabled']
     sled_park_y=P['stop_inner_y_mm']-P['sled_length_mm']/2
     sl=sled();hc=cartridge()
-    a,b,sl,hc=[Manifold(m.to_mesh()) for m in (a,b,sl,hc)]
+    a,b_plain,b,sl,hc=[Manifold(m.to_mesh()) for m in (a,b_plain,b,sl,hc)]
+    ears={'compact_frame_a':brim_ears('a'),'compact_frame_b':brim_ears('b')}
     parts=[];solids={};records=[];positions=P['hold_positions_mm'];hmin=min(positions);hmax=max(positions)
     def add(name,m,role,color,motion='fixed',kind=None,notes=None):
         assert str(m.status())=='Error.NoError' and m.volume()>0,(name,m.status())
-        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'));tp=export_stl(print_copy(m,kind),str(ROOT/'print'/f'{name}.stl'))
+        # The print STL of a frame half carries its one-layer brim ears; the assembly STL does not.
+        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'));tp=export_stl(print_copy(m+ears[name] if name in ears else m,kind),str(ROOT/'print'/f'{name}.stl'))
         cleanup=[]
         if kind=='grip_bolt':
@@ -376,6 +520,7 @@
                             volume_mm3=round(float(t.volume),3),bounds_mm=np.round(t.bounds,4).tolist(),
                             print_dimensions_mm=np.round(tp.extents,4).tolist(),print_min_z_mm=float(tp.bounds[0,2]),fits_provisional_256mm_cube=bool(np.all(tp.extents<=256.001))))
-    add('compact_frame_a',a,'frame','#3d6e71',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. Its seam teeth widen as they cross into half B, so the two halves cannot be drawn apart along the pull. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
-    add('compact_frame_b',b,'frame','#3d6e71',notes='Carries the matching sockets. Park the sled fully inside one half, lower this half straight down until the teeth mesh, then slide the sled back to centre and it locks the seam.')
+    add('compact_frame_a',a,'frame','#3d6e71',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. Carries the two seam hooks, one per side: each crosses the seam and has a square shoulder facing the pull, so the two halves cannot be drawn apart along it. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
+    add('compact_frame_b',b,'frame','#3d6e71',notes=('Carries the matching sockets; the outboard wall of each socket is a snap arm. With both grips off, park the bare sled fully inside one half, lower the other half straight down and press on the seam bosses until both sides click.' if snap else
+        'Carries the matching sockets. With both grips off, park the bare sled fully inside one half, lower the other half straight down over the hooks, then centre the sled. There is no catch: only the sled, where it lies across the seam, holds the halves together vertically.'))
     add('low_captured_sled',sl,'sled','#759092',motion='sled',notes='The raised line at Y=0 aligns with the fixed frame seam for every reach setting.')
     for sign,letter,col in ((-1,'a','#dfaa50'),(1,'b','#65a6d0')):
@@ -452,6 +597,8 @@
     for distance in np.linspace(0,frame_open_distance,int(math.ceil(frame_open_distance/2))+1):
         # Vertical assembly, with the sled parked clear of the seam inside the other half.
-        path('frame_a_lowers_onto_parked_sled',a.translate([0,0,float(distance)]),sl.translate([0,sled_park_y,0])+b,lift_mm=float(distance))
-        path('frame_b_lowers_onto_parked_sled',b.translate([0,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
+        # Half B is taken without its snap ridges here: they pass the hooks by flexing the arms,
+        # which a rigid sweep would report as an interference. The ridges are checked under retention.
+        path('frame_a_lowers_onto_parked_sled',a.translate([0,0,float(distance)]),sl.translate([0,sled_park_y,0])+b_plain,lift_mm=float(distance))
+        path('frame_b_lowers_onto_parked_sled',b_plain.translate([0,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
         # The grips cannot be on the sled while the frame closes: loaded, the assembly is longer than
         # one half of the channel. They drop in through the open top at the palm end afterwards.
@@ -459,20 +606,45 @@
             path('grip_lowers_into_the_closed_frame',at_hold(hc,sign,swap_end).translate([0,0,float(distance)]),
                  a+b+sl,player=letter,lift_mm=float(distance))
-    retention=[];fit=P['seam_fit_mm']
+    retention=[]
+    # Seated: nothing overlaps. The butt pads touch and every other seam face has its typed gap.
     seated=overlap(a,b)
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
         v=overlap(a.translate([0,-d,0]),b)
-        retention.append(dict(kind='seam_teeth_block_horizontal_separation',displacement_mm=d,overlap_mm3=v,
-                              taper_bite_mm=bite,pass_check=(v>0.1) if d>bite+0.2 else True))
+        retention.append(dict(kind='seam_hooks_block_horizontal_separation',displacement_mm=round(d,3),overlap_mm3=v,
+                              shoulder_fit_mm=bite,pass_check=(v>0.1) if d>bite else v<0.01))
     # Projected interlock area read off the geometry rather than assumed.
     d=2.0;interlock=overlap(a.translate([0,-d,0]),b)/(d-bite)
     retention.append(dict(kind='seam_interlock_projected_area',measured_area_mm2=round(interlock,1),
-                          at_1000N_MPa=round(1000/interlock,2) if interlock>0 else None,pass_check=interlock>150))
-    # With the sled centred it lies in both halves, so it blocks the one direction the seam opens.
+                          bearing_at_1000N_MPa=round(1000/interlock,2) if interlock>0 else None,pass_check=interlock>100))
+    # The snap ridges hold the halves together vertically with no sled in the frame at all, both ways.
+    # Without the catch (seam_snap_enabled=False) nothing but the sled does, and the rows say so.
+    for dz in (1.5,-1.5):
+        v=overlap(a.translate([0,0,dz]),b)
+        retention.append(dict(kind='seam_snap_blocks_vertical_separation_without_sled',lift_mm=dz,overlap_mm3=v,
+                              snap_enabled=snap,pass_check=(v>0.1) if snap else v<0.01))
+    # Free play of half A in half B, measured, against the typed fits. The vertical search stops at
+    # 1.5 mm because the ridge is a hump: lifted 2.75 mm, the hook is clear of it again.
+    play=dict(sideways_each_way_mm=free_travel(a,b,[1,0,0],2.0),pull_apart_mm=free_travel(a,b,[0,-1,0],3.0),
+              push_together_mm=free_travel(a,b,[0,1,0],3.0),
+              vertical_up_mm=free_travel(a,b,[0,0,1],1.5),vertical_down_mm=free_travel(a,b,[0,0,-1],1.5))
+    near=lambda got,want:abs(got-want)<0.01
+    vertical_want=P['seam_groove_vertical_gap_mm'] if snap else 1.5   # 1.5 = free to the end of the search
+    retention.append(dict(kind='seam_free_play_measured',**play,
+        pass_check=near(play['sideways_each_way_mm'],P['seam_fit_x_mm']) and near(play['pull_apart_mm'],P['seam_fit_shoulder_mm'])
+                   and play['push_together_mm']<0.01 and near(play['vertical_up_mm'],vertical_want)
+                   and near(play['vertical_down_mm'],vertical_want)))
+    # Neither half may stand inside the nominal lower channel beside the seam, and the centred sled
+    # must have its designed sideways room there: both measured, where v18 typed them.
+    half_channel=P['channel_lower_width_mm']/2
+    intrusion=float((fixed^box(-half_channel,half_channel,-60,60,P['floor_thickness_mm'],P['guide_lip_bottom_z_mm'])).volume())
+    sled_side=free_travel(sl,fixed,[1,0,0],2.0)
+    retention.append(dict(kind='frame_clear_of_the_lower_channel_at_the_seam',frame_inside_channel_mm3=intrusion,
+        sled_sideways_free_travel_mm=sled_side,boss_clear_of_channel_wall_mm=P['seam_boss_channel_clear_mm'],
+        pass_check=intrusion<0.01 and sled_side>=0.49))
+    # With the sled centred it lies in both halves as well.
     lift=overlap(a.translate([0,0,2.0]),sl)
     retention.append(dict(kind='centred_sled_blocks_vertical_separation',lift_mm=2.0,overlap_mm3=lift,pass_check=lift>1.0))
@@ -510,5 +682,6 @@
             clearance_after_maximum_primary_travel_mm=backup_limit-P['travel_each_mm'],
             at_limit_overlap_mm3=at,beyond_by_mm=0.1,beyond_limit_overlap_mm3=beyond,
-            pass_check=at<0.01 and beyond>0.1 and abs(backup_limit-P['travel_each_mm']-0.5)<0.00001))
+            sled_park_clearance_mm=P['sled_park_clearance_mm'],
+            pass_check=at<0.01 and beyond>0.1 and P['sled_park_clearance_mm']>=P['sled_park_clearance_min_mm']))
     projection_checks=[dict(part='adjustable_crimp_'+letter,exported_width_mm=float(exported['adjustable_crimp_'+letter].extents[0]),
         pass_check=float(exported['adjustable_crimp_'+letter].extents[0])<=P['hold_base_width_mm']+0.0001) for letter in ('a','b')]
@@ -540,5 +713,5 @@
                                         moving_min_y_mm=minimum,moving_max_y_mm=maximum,terminal_min_y_mm=lower,terminal_max_y_mm=upper,
                                         pass_check=minimum>=lower-0.0001 and maximum<=upper+0.0001))
-    model.update(status='No fasteners anywhere. Each grip is held by a hooked tail and two teeth in a notched rib; the frame halves are held by integral snap latches at the seam. Five printed parts. Geometry checked; physical fit, latch force, wear and strength untested.',
+    model.update(status='No fasteners anywhere. Each grip is held by a hooked tail and two teeth in a notched rib; the frame halves are held along the pull by two square-shouldered hooks and vertically by '+('two integral snap arms at the seam' if snap else 'the sled where it lies across the seam')+'. Five printed parts. Geometry checked; physical fit, snap force, wear and strength untested.',
         geometric_contact_measurements=contact_measurements,palm_surface_measurements=ramp_measurements,
         thumb_surface_measurements=thumb_measurements,thumb_brace_measurements=brace_measurements,
@@ -547,15 +720,16 @@
             'The 90/85/80/75 mm reaches correspond to hold centres 50/55/60/65 mm. Each 5 mm smaller reach reduces that player\'s win travel by 5 mm.',
             'Player settings remain independent around the same fixed start centre.',
-            'To open the frame, push the sled fully into one half again and lift the other half straight up. Nothing has to be unscrewed or released. Then slide a cartridge off the outer end of its rails.'],
-        assembly_order=['Hook each grip tail under the sled rails from the outer end, slide it to the chosen setting and let the teeth drop into the rib.',
-            'Push the sled fully into one half so it clears the seam, lower the other half straight down until the teeth mesh, then slide the sled back to the centre. The sled then lies in both halves and the seam cannot open.',
+            'To open the frame, take off the grip at one end and push the sled fully toward that end; it stops on that half\'s palm wall, clear of the seam. '+('Pick the frame up, and at each side of the seam put the fingertips under the boss of the half that holds the sled and the thumb on top of the other half\'s boss. Squeeze until both sides unclick, then move the half that holds the sled straight up off the hooks.' if snap else 'Then lift the half that holds the sled straight up off the hooks.')+' With both grips off either half may be lifted. Nothing has to be unscrewed.'],
+        assembly_order=['With both grips off, push the bare sled fully into one half until it stops against the palm wall. It then ends inside that half, short of the seam.',
+            ('Lower the other half straight down over the two hooks and press on the seam bosses until both sides click. The snap ridges then hold the halves together at every sled position.' if snap else 'Lower the other half straight down over the two hooks until both floors lie flat.'),
+            'Slide the sled to the centre. Lower each grip into the open top between the sled end and its palm wall, slide it inward onto the rails to the chosen setting and let the teeth drop into the rib.'+('' if snap else ' Without the catch the frame is locked vertically only while the sled lies across the seam: do not lift it by one half with a grip off.'),
             'Centre the sled using its raised middle line and the fixed seam before every round.',
             'The broad grip face stops against the palm wall; a 5 mm height difference is not a pinch guard.'],
         print_notes=['Five entirely printed components. No metal hardware, no fasteners of any kind and no electronics.',
             'Frame halves, sled, cartridges and broad keys print flat in their assembled Z orientation. Primary pulling direction lies in printed XY planes.',
-            'The seam teeth are vertical walled trapezoids at 14 mm pitch, 6 mm wide where they leave their own half and 10 mm where they reach into the other, 0.25 mm clearance per face. They print as part of the frame halves. Keep them, the rib notches, the grip teeth and the sliding surfaces free of supports.',
+            f'Each side of the seam has one square-shouldered hook on half A in a through socket in half B'+(f', whose outboard wall is a {P["seam_arm_thickness_mm"]:g} mm snap arm' if snap else '')+f'. Gaps are typed per face: {P["seam_fit_x_mm"]:g} mm sideways, {P["seam_fit_shoulder_mm"]:g} mm at the pull-apart shoulder, {P["seam_fit_tip_mm"]:g} mm at the hook tip; the halves butt on two boss pads only and every other seam face stands back {P["seam_face_relief_mm"]:g} mm. Every bed-side seam edge is relieved {P["seam_bed_chamfer_mm"]:g} mm at 45 degrees. Print at 0.2 mm layers with the seam bosses solid. Keep the hooks, sockets'+(', snap arms' if snap else '')+', rib notches, grip teeth and sliding surfaces free of supports. The print STL of each frame half carries four one-layer brim ears: peel them off.',
             'The grip teeth stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers. The rib notches are 2.5 mm slots in a 30 mm wide rib and nothing is bored through the deck, so the sled keeps its full section at every setting. Tooth root shear, notch wall bearing, hook lip strength and wear are all untested.',
             'Both palm transitions have 2 mm radii. The virtual 30 mm 45 degree slope is raised so its rounded maximum is33.8 mm. Crimps reach28.8 mm overall:10 mm above the18.8 mm deck and5 mm below the palm. A full-width ramp down to the old14 mm deck level would intersect the dovetail rails.',
-            'Each thumb contact is an uninterrupted flat upright wrist-facing wall, with 1.5 mm edge rounds. The planar contact starts 1.5 mm above the base. Open diagonal braces are 45 degrees in plan view. Thumb projections remain 60 mm.',
+            'Each thumb contact is an uninterrupted flat upright wrist-facing wall, with 1.5 mm rounds on its top and vertical edges. Its bottom edge is square, as are those of the braces and root blocks, so the planar contact starts at the base and the first layer has the full wall width. Open diagonal braces are 45 degrees in plan view. Thumb projections remain 60 mm.',
             'The exact Bambu model is unconfirmed; print bounds fit the provisional 256 mm cube. Review supports and material settings before slicing.'],
         printed_fastener_bill=[],hardware_bill=[])
@@ -570,5 +744,7 @@
         backup_stop_checks=backup_checks,no_lateral_cartridge_stop_projections=projection_checks,
         exported_mesh_terminal_grip_checks=terminal_checks,dovetail_engagement_checks=engagement,reach_checks=reach_map,
-        clearances_mm=dict(guide_each_side=0.5,flange_under_lip=0.5,frame_half_play_upper_bound=0.21,total_seam_opening_upper_bound=0.42,
+        clearances_mm=dict(guide_each_side=sled_side,flange_under_lip=0.5,
+            seam_pull_apart_play=play['pull_apart_mm'],seam_sideways_play_each_way=play['sideways_each_way_mm'],
+            seam_vertical_play_each_way=max(play['vertical_up_mm'],play['vertical_down_mm']) if snap else None,sled_park_clearance=P['sled_park_clearance_mm'],
             cartridge_uplift_upper_bound=0.61,backup_stop_after_primary_contact=P['backup_stop_clearance_mm'],
             terminal_grip_to_palm_at_win=palm_clearance,minimum_dovetail_engagement=min(r['engagement_mm'] for r in engagement),
@@ -580,12 +756,15 @@
             tooth_root_shear_area_mm2=round(2*P['index_tooth_half_x_mm']*P['index_tooth_width_mm']*len(P['index_teeth_local_y_mm']),2),
             notch_wall_width_mm=round(P['hold_pitch_mm']-P['index_tooth_width_mm']-2*P['index_tooth_fit_mm'],2)),
-        seam_teeth=dict(centres_x_mm=P['seam_tooth_centres_x_mm'],neck_width_mm=2*P['seam_tooth_neck_half_mm'],
-            head_width_mm=2*P['seam_tooth_head_half_mm'],reach_mm=P['seam_tooth_reach_mm'],fit_per_face_mm=P['seam_fit_mm'],
-            clear_of_the_channel=True,
-            assembly='Park the sled fully inside one half, lower the other half on until the teeth mesh, then centre the sled',
-            locked_by='The centred sled, which lies in both halves and blocks the only direction the seam opens'),
+        seam_hooks=dict(outboard_face_x_mm=P['seam_key_out_x_mm'],neck_width_mm=P['seam_key_neck_w_mm'],
+            head_width_mm=P['seam_key_neck_w_mm']+P['seam_key_head_over_mm'],reach_mm=P['seam_key_neck_len_mm']+P['seam_key_head_len_mm'],
+            fit_sideways_mm=P['seam_fit_x_mm'],fit_shoulder_mm=P['seam_fit_shoulder_mm'],fit_tip_mm=P['seam_fit_tip_mm'],
+            boss_inner_face_x_mm=P['seam_boss_x_mm'][0],boss_clear_of_channel_wall_mm=P['seam_boss_channel_clear_mm'],
+            snap_enabled=snap,
+            assembly='Both grips off. Park the bare sled fully inside one half, lower the other half on'+(' and press the bosses until both sides click' if snap else '')+', then centre the sled',
+            locked_by=('Two snap ridges in half B that sit in grooves on half A\'s hooks, at every sled position; and the sled whenever it lies across the seam' if snap else
+                       'Along the pull by the hooks; vertically only by the sled while it lies across the seam (no catch)')),
         unverified=['Printed terminal face, palm wall and frame strength','Grip tooth root shear, notch wall bearing and tail hook lip strength',
                     'Whether an unloaded grip can be knocked out of its notch',
-                    'Seam tooth fit, whether the mesh is snug or sloppy on a real printer, and wear after repeated opening',
+                    'Seam hook fit on a real printer'+(', snap arm force, whether both sides click' if snap else '')+', and wear after repeated opening',
                     'Physical cartridge retention strength',
                     'Layer adhesion, wear and fatigue','Hand and skin clearance throughout asymmetric travel','Printer fit and support removal'],
@@ -594,5 +773,5 @@
         fasteners=0,grip_fasteners=0,seam_fasteners=0,
         no_separate_fasteners_remain=len(bolt_print_measurements)==0,
-        seam_teeth_per_side=len(P['seam_tooth_centres_x_mm']),
+        seam_hooks_per_side=1,
         seam_interlock_area_mm2=next((r['measured_area_mm2'] for r in retention if r['kind']=='seam_interlock_projected_area'),None),
         release_tilt_deg=release_deg,hook_lift_needed_mm=hook_lift_needed,
~~~

### 2.5 Printing

**Orientation.** Each half flat, table face (Z = 0) on the bed, Z up, as `print_copy()` exports it. The 234 mm
across the thumb walls lies along the bed's X. The pull stays in the layers. Both halves print the same way up, so
their layers line up at the seam.

**Bed contact** (measured (PF), section at Z 0.1). Half A 18,552 mm2, 18,816 mm2 with ears. Half B 17,957 mm2,
18,241 mm2 with ears. (v18: 17,768 and 17,446 mm2.)

**Supports.** None on any seam feature. If sled_grips keeps a support under the guide lip (K-13), block supports
from X 46 to 75 on each side for Y -19 to 29, so none lands in a socket, a slot or under a ridge.

**Steepest overhang** (measured (PF)). 45.0 degrees. No down-facing face within 32 mm of the seam lies between 1 and
44.9 degrees from horizontal. The 45 degree faces are the hook's bottom cam and the groove's upper flank (97.4 mm2
on half A) and the underside of the ridges (13.6 mm2 on half B). The flat down-facing faces near the seam are the
layer steps of the modelled chamfers, not overhangs over air: 0.2 mm wide at Z 0.2, 0.4, 0.6 and 0.8, and three
0.2 mm steps on the lip's underside at Z 10.0, 10.2 and 10.4 from the mouth relief. An overhang audit by face normal
will count them. Away from the seam there is no down-facing face below Z 2 on either half (v18: 1,190.8 mm2 under
the rounded wing bottoms).

**Longest bridge.** None added. The frame's worst overhang is still the flat lip underside at Z 9.9 (5.1 mm, from
v18): that is K-13 and belongs to sled_grips.

**Bed-side relief.** "Left" is what remains of the first layer's set-back after 0.15 mm of growth and a 0.15 mm foot
(the verified worst), and after a 0.30 mm foot (the as-printed review's worst). Calculated.

| edge on the bed | part | relief | first layer set back | left, foot 0.15 / foot 0.30 |
|---|---|---|---|---|
| butt pads | A and B | 0.8 mm x 45 degrees | 0.7 mm (0.5 on layer 2) | 0.40 / 0.25 mm |
| hook neck, shoulder, head, tip | A | 0.8 mm x 45 degrees | 0.7 mm | 0.40 / 0.25 mm |
| hook outboard face | A | 1.4 mm x 45 degree cam | 1.3 mm | 1.00 / 0.85 mm |
| jaw, socket walls, slot | B | 0.8 mm x 45 degrees | 0.7 mm | 0.40 / 0.25 mm |
| snap arm inner face and tip | B | 0.8 mm x 45 degrees | 0.7 mm (the arm's first layer is 1.3 mm wide) | 0.40 / 0.25 mm |
| relieved floor faces | A and B | 0.8 mm x 45 degrees | 0.7 mm | 0.40 / 0.25 mm |

Not relieved, because nothing mates with them: boss outer faces, the arm's outer face, the frame sides, the wing
bottoms. The fit works at any first-layer compensation from 0 to 0.15 mm and needs none. As-printed check
(measured (PF)): plan sections at Z 0.1, 0.3, 3.2 and 10, grown by 0.30 / 0.45 mm on the first two and 0.10 / 0.15
on the others, give 0.0 mm2 of intersection once the halves stand off on their grown pads.

**Brim and ears.** No slicer brim: it would have to be cut off the pads and hooks. The print STLs carry four ears
each (section 2.3), two of them holding the seam bosses down where the seam-end lift acts. Peel them off; any burr
is on a boss's outer face or end face or under a thumb wall tip. At a thumb tip the disc reaches 1 mm past the thumb
face (Y 133) on the first layer: scrape that edge flush.

**Bed fit** (print outline with ears, part centred on a 256 x 256 bed; outlines measured on the judge's build,
margins calculated).

| half | print outline with ears | without ears | margin to the bed edge, X | margin, Y | 18 x 28 mm front-left zone (P1S, X1C) |
|---|---|---|---|---|---|
| A | 242.0 x 148.0 x 33.8 | 234.0 x 147.0 x 33.8 | 7.0 mm | 54.0 mm | clear: the part starts at Y 54 |
| B | 242.0 x 134.0 x 33.8 | 234.0 x 133.0 x 33.8 | 7.0 mm | 61.0 mm | clear: the part starts at Y 61 |

Solid volume (measured, judge's build): half A 214.56 cm3 (272.5 g at 1.27 g/cm3), half B 204.15 cm3 (259.3 g).

**Slicer settings this design relies on.**

- 0.2 mm layers (the chamfer slabs are 0.2 mm).
- Seam bosses solid: a modifier box X 47 to 73.4 on each side, Y -18 to 28, Z 0 to 19 (assembly coordinates; the
  print STL is re-centred), at 100 percent infill. The stresses in section 2.7 assume it. The 2.0 mm arm is all wall
  at any setting.
- Layer-start seam on the outboard faces, not on a pad, shoulder or socket wall.
- Both halves from one spool in one session, on textured PEI at the profile's bed temperature, with no draught
  across an open A1 (K-05).
- No slicer brim on the frame halves. Any first-layer compensation from 0 to 0.15 mm.

### 2.6 Hand steps

**Assemble.**

1. Take both grips off the sled. (With the grip at the parking end on, the sled cannot park: the grip meets the palm
   wall first.)
2. Lay half B on the table. Slide the bare sled into its channel from the seam end until it stops against B's palm
   wall. Its near end is then 1.787 mm inside half B.
3. Hold half A level above half B with its two hooks over the two sockets and lower it straight down. The hook
   bottoms (0.8 mm chamfer) find the socket tops (1.0 mm lead-in): about 2 mm of capture each way. It drops freely
   until 2.7 mm above seated (calculated; measured (PF) between 2.5 and 2.75).
4. Press down on half A's two seam bosses, one hand on each, until both sides click: 22 to 26 N in total, 11 to 13 N
   per hand (calculated). The pads meet; the floors stay 0.4 mm apart. If a seam end has warped up, press harder
   (section 8, test 3).
5. Slide the sled to the centre and fit the grips as the sled and grips instructions say. With v18's grips: lower
   each into the open top between the sled end and its palm wall (56.787 mm with the sled centred) and slide it
   inward to its setting. A grip with the hands and table stop nose is 77 mm long: push the sled toward the other
   end first (the window is 56.787 mm plus the distance the sled was pushed).

Half B can be the one lowered instead. Its ridges then ride down the hooks' outboard faces for about 14 mm (about 4 N
of drag, calculated) before the click.

**Take apart.**

1. Take off the grip at one end (both may come off). Push the sled fully toward that end: it stops on that half's
   palm wall, 1.787 mm clear of the seam. The half it is now in is "the half that holds the sled".
2. Pick the frame up, that end slightly low so the sled stays parked. At each side of the seam put the fingertips
   under the seam boss of the half that holds the sled and the thumb on top of the other half's boss (on half B
   press behind the socket, Y 15 to 28; on half A anywhere on the boss top, Y -18 to 0). Squeeze both hands: each
   side unclicks at 11 to 13 N (calculated).
3. Move the half that holds the sled up, square to the frame, until the hooks are out (19 mm). If that half is A,
   the ridges are clear after 2.75 mm (measured (PF)). If it is B, its ridges rub along the hooks for about 14 mm
   (about 4 N, calculated). With the other grip still on, move this half and not the empty one: with v18's grips the
   grip reaches 0.21 mm (reach 90) to 15.21 mm (reach 75) past the seam over the other half and rises with the sled
   (0.0 mm3 over 80 lifts to 40 mm, settings 50 and 65, both ends; measured (PF)). With both grips off, either half
   may move.
4. Slide the sled out.

Only the grip on the parking side has to come off, as in v18 (verified there, K-49). Nothing has to be unscrewed,
and the device comes apart into the two frame halves, with the sled and the grips as loose drop-in parts.

**What holds the halves together.**

| situation | along the pull | vertically | sideways |
|---|---|---|---|
| in play on a table | the two butt pads, in compression equal to the smaller pull (K-07, verified); the hooks only if a hand puts no net weight on its half (at most 0.44 of the pull, the skeptic's calculated figure) | the table and both palms; the two ridges; the sled where it lies across the seam. The sled also stops a lift at 0.9 mm, before a ridge can cam out of its groove, which takes 1.1 to 1.2 mm (calculated) | the hooks' side faces, 0.25 mm each way at typical growth |
| carried by one end | hook shoulders at the top and pad edges at the bottom carry the moment (0.21 to 0.34 N.m, 12 to 20 N on the shoulders; calculated (PF)) | the two ridges: 4.2 N of hanging weight (half, sled and grips) against 22 to 26 N to release (calculated) | hooks |
| at a win stop | pads | the two ridges and the hooks; the sled is not needed. Sled left in the losing half with v18's grips: 0.213 / 5.213 / 10.213 / 15.213 mm at reach 90 / 85 / 80 / 75; with the hands and table stop nose 25.213 mm or more | hooks |
| with a grip off (the sled can slide to its park) | pads | the two ridges and the hooks | hooks |
| after a jerk that shears the seam by more than 22 to 26 N with the sled parked | pads and hooks: the hooks still interlock until the halves are 19 mm apart vertically | nothing until pressed back down (click) | hooks |

Carried by one end, the hanging half droops until the hook shoulders bear: 1.0 degree at typical growth (0.30 mm of
slack over the 17.2 mm pad height, about 2.3 mm at the far end of a half), 1.7 at g = 0.05, 0.33 at g = 0.15
(calculated). The sled across the seam does not reduce that on a typical print: by hand calculation it binds only at
about 1.9 degrees (0.9 mm of vertical play over 55 mm of sled in each half). v18 measured 0.70 degrees (K-08).

### 2.7 Stresses

Load cases (K-07, verified, `verify\SUMMARY.md`).

- (a) In play on a table with both palms loaded, the seam is in compression equal to the smaller pull and the hooks
  carry nothing.
- (b) On a table, a hand that puts no net weight on its half lets the bottom of the seam open, and the hooks pick up
  at most 0.44 of the pull (the skeptic's calculated figure for v18's geometry, 440 N at 1000 N; not rechecked for
  this one).
- (c) Off the table, hand-held: the compression C acts above the pads and folds the frame about the pads' top edge
  (Z 18.0). The hooks then carry T = C (Z_load - 18.0) / (18.0 - Z_T), with Z_T the height of the hook force,
  between Z 0.8 and Z 6.53. For the load at Z 24 to 28, T = 0.35 to 0.87 C. With the palm on the crest (Z 33.8),
  T = 0.92 to 1.38 C (calculated; the skeptics' 0.39 to 0.71 and 1.17 are the same formula with v18's hinge at Z 19).

The plain rows are at 1000 N of seam tension, 500 N per hook: they cover case (b) with margin and case (c) up to the
load at Z 28. Rows marked "crest" are case (c) with the palm on the crest at a 1000 N pull: 1380 N of tension, 690 N
per hook.

Section properties are measured (judge) on plane sections of the build (`sections.py`, results in `sections.json`);
the stress is the hand formula on that section. PF's figure, from hand-simplified sections, follows in square
brackets. No stress concentration factor is applied at the radii. The bosses are taken as solid.

| section | load case | stress at 1000 N, MPa | layer direction | target | miss |
|---|---|---|---|---|---|
| 1. Butt pads, both bosses (contact 312.0 mm2) | (a) table play, 1000 N of compression | 3.2 average; 6.4 peak if the force is linear in Z [3.2] | in-plane | 17 | none |
| 1 crest. Butt pads | (c) palm on the crest: C + T = 2380 N, linear in Z, peak at Z 18.0 | 15.3 [15.4] | in-plane | 17 | none |
| 2. Hook shoulder on the jaw, bearing (contact 91.1 mm2 for the pair) | 1000 N of seam tension | 11.0 [11.9] | in-plane | 17 | none (15.1 at the crest) |
| 3. Hook neck, half A (plane Y 3.5: 223.7 mm2, I 2601 mm4, load 8.88 mm off the centroid) | 1000 N of seam tension | 12.3 (2.2 direct + 10.1 bending) [13.0] | in-plane | 17 | none |
| 3 crest. Hook neck | (c) palm on the crest, 1380 N | 17.0 [18.0] | in-plane | 17 | 0.0 (17.02: at the target) |
| 4. Hook head ear at the neck's inboard face, half A (132.4 mm2) | 1000 N of seam tension | 9.6 bending; 3.8 shear [10.3; 4.1] | in-plane | 17 | none (13.3 at the crest) |
| 5. Jaw root, half B (118.6 mm2) | 1000 N of seam tension | 10.1 bending; 4.2 shear [10.9; 4.6] | in-plane | 17 | none (14.0 at the crest) |
| 6. Half B beside the pocket: guide wall with the floor under it, boss top and lip (plane Y 10.6: 163.9 mm2, I 1562 mm4) | 1000 N of seam tension | 13.9 (3.1 direct + 10.8 bending) [13.7]; 7.1 with 15 mm of floor counted [10.5, not reproduced] | in-plane | 17 | none |
| 6 crest. Half B beside the pocket | (c) palm on the crest, 1380 N | 19.2 on the section without floor [18.8]; 9.8 with 15 mm of floor | in-plane | 17 | 2.2 (13 percent) on the section without floor; none with the floor |
| 7. Half A boss behind the hook | 1000 N of seam tension | 2.0 (calculated (PF); not re-measured) | in-plane | 17 | none |
| 8. Boss top above the guide wall shedding its share into the wall, half B | 1000 N of seam tension | 1.8 shear between layers (calculated (PF); not re-measured) | across layers | 9 | none |
| 9. Snap arm root, half B (37.2 mm2, 2.0 thick, 21.4 long) | not the pull: pressing together or pulling apart by hand; tip moved 0.95 mm (typical), 1.20 mm (largest) | 12.4 typical; 15.7 largest | in-plane | 17 | none |
| 10. Ridge on the arm (base 4.0 x 2.7 mm) | not the pull: 13 N of vertical force per side at release (18 N largest) | 1.2 shear between layers (1.7 largest) | across layers | 9 | none |

Formulas.

- Rows 1 and 2: force over the measured contact area (overlap volume of the halves pushed 0.02 mm together, or
  drawn 0.02 mm past the shoulder fit, divided by 0.02).
- Row 3: P/A + P e / S, with e the distance from the middle of the shoulder contact (X 55.99) to the section's
  centroid (X 64.87) and S = 439.5 mm3 on the inboard face, which is the tension side.
- Rows 4 and 5: M/S and P/A, with M = P x 2.96 mm (ear: contact centre to the neck's inboard face, S 153.7 mm3)
  and M = P x 2.49 mm (jaw: contact centre to the jaw's root at X 53.5, S 123.2 mm3).
- Row 6: P/A + P e c / I on what is left of half B beside the pocket, bending in plan: centroid X 48.80, e = 7.20,
  c = 4.70. No floor beyond the wall's own footprint is counted; with 15 mm of floor the section is 238.9 mm2 and
  I is 8038 mm4. The guide wall and boss alone, with no lip, would be at 23.3 MPa: a bound that holds only if the
  lip sheds no load. The two hooks load half B symmetrically, so the frame as a whole sees no net bending; this row
  is the local bending beside one pocket.
- Row 9: stress = 1.5 t d / L^2 x E, with E = 2000 MPa (assumed). d = 0.75 mm in CAD, 0.85 / 0.95 / 1.05 as printed
  at g = 0.05 / 0.10 / 0.15, 1.20 with half A hard over toward that arm. Strain 0.62 percent at 0.95 mm.
- Row 10: 13 / (4.0 x 2.7).

Snap force (calculated). Arm as a cantilever from the root (Y 25.0) to the ridge centre (Y 3.6): I = 12.2 mm4
(measured section), k = 3 E I / L^3 = 7.5 N/mm in bending alone; PF adds the twist from the low load point and gets
6.2 N/mm. Force per arm at 0.95 mm: 5.9 to 7.1 N. Along the direction of travel on a 45 degree flank at friction
0.3: 1.857 times that. Both arms: 22 to 26 N. Across friction 0.2 to 0.4 and deflection 0.75 to 1.05 mm the range
is 14 to 36 N.

Where the design misses. Only in case (c) with the palm on the crest, the device held in the air at a 1000 N pull:
the section beside the pocket by 2.2 MPa (13 percent) if no floor is counted, none with 15 mm of floor; the hook
neck sits at the target. On a table (cases a and b) the hook sections are at or under 6.1 MPa and the pads at or
under 9.2 MPa.

## 3. Clusters

| K-id | severity after verification | resolved | how, in one line |
|---|---|---|---|
| K-01 | critical (corroborated by five reviews; not in doubt) | yes | Square-shouldered hook with gaps typed per face (0.45 / 0.70 / 0.90), contact on two relieved boss pads only, 0.8 mm bed chamfers and a 1.0 mm lead-in: 0.0 mm3 seated and on the way down (measured, judge's build); 0.0 mm2 as printed at +0.15 per face with a 0.3 mm foot (measured (PF)). |
| K-02 | critical (corroborated by five reviews; not in doubt) | yes | Boss inner face derived at the channel wall + 0.631 = X 47.000; 0.001 mm3 of frame inside the lower channel and 0.5 mm of sled side travel (measured, judge's build); the build now measures both instead of typing them. |
| K-03 | major (corroborated; not in doubt) | yes (partly if the user rules the catch out, section 6) | Two snap ridges on half B's arms sit in grooves on half A's hooks: a vertical lock at every sled position and with no sled (4.455 mm3 blocks a 1.5 mm lift with no sled, measured); 22 to 26 N to release (calculated) against 4.2 N hanging. |
| K-04 | major (corroborated by five reviews; not in doubt) | yes | `stop_inner_y_mm` = `palm_front_y_mm`: the parked sled ends 1.787 mm inside its half (measured), 1.19 mm at typical growth with a foot on both sled ends (calculated); the margin is named, has a named minimum of 1.5 and is asserted. |
| K-05 | major (in doubt; verified: overstated, severity supported as major: a seam-end lift of up to 0.3 mm is credible, a shrink mismatch on one spool is not) | yes; the lift itself can only be read on a print (section 8, test 3) | Ears at the seam bosses and thumb tips, square wing bottoms, contact on pads only; the 0.70 mm shoulder window takes 0.17 to 0.29 mm of seam-end lift freely at typical growth, then about 30 N of pressing per further 0.1 mm per lifted seam end (calculated (PF)). |
| K-06 | minor | yes | The outboard socket wall is no longer a load path (it is the snap arm); the tension goes through the inboard jaw into 7.131 mm of guide wall, the lip and the floor at 13.9 MPa at 1000 N of seam tension. |
| K-07 | minor (in doubt; verified: confirmed, minor) | yes | On a table the pads carry the compression at 3.2 MPa and the hooks nothing; the hooks are still sized for 1000 N of seam tension (12.3 to 13.9 MPa); the build's figure is renamed `bearing_at_1000N_MPa`. |
| K-08 | minor (corroborated) | partly | Vertical shear is held by the ridges at every sled position: 0.45 mm each way in CAD, 0.17 at typical growth (v18: 0.90 with the sled across, free without). The hinge is not reduced: 1.0 degree at typical growth against v18's 0.70 in CAD. Reducing it needs a tighter shoulder, which would close the print window K-01 and K-05 need. |
| K-09 | minor | yes | Thumb walls, braces and root blocks square at the bed: first layer at the thumb tip 10.0 mm instead of 8.05, no down-facing face below Z 2 on the wings (measured (PF)). Changed approved feature, section 6. |

Clusters of other areas that this design touches: K-25 (the seam's share of bed-edge relief is done here, 0.8 mm),
K-46 (seam edges and skin: the 0.4 mm slot across floors, walls and lips cannot close because the pads stop it;
the boss tops have a 0.6 + 1.0 mm V at the seam; pull-apart slack 0.30 mm at typical growth), K-49 (hand steps
rewritten; opening with one grip left on is clear), K-39 (pad pockets must stay out of the seam zone), K-13 (lip
not changed), K-35 (the stop nose does not change the frame seam; it raises the sled left across the seam at a win).

## 4. Grafts and rejections

Taken from the runners-up.

| from | idea | where it is in this design |
|---|---|---|
| LC | One switch for the whole catch (`detent_enabled`), so the user's ruling on an integral snap is one parameter | `seam_snap_enabled`; built once with False (section 7) |
| LC | A coupon printed at three fits before any full half | section 8, tests 1 and 2 |
| RP | A named minimum for the park margin (`sled_park_margin_min_mm` 1.5) | `sled_park_clearance_min_mm`, asserted as soon as the margin is derived |
| RP | Section properties measured on plane sections of the build, not on hand-simplified rectangles | the stress table, section 2.7 |

Rejected, one line each.

- RP's side-shift hooks with a click finger: both grips must come off, the halves need a 7 mm sideways offset and a
  slide, and the sideways direction is left to a spring whenever the sled is not across the seam.
- RP's ridge-in-groove positive vertical lock: it engages by the sideways slide, so it cannot be combined with a
  straight drop.
- RP's congruent halves (one STL for both): with PF's joint it would need a hook on one side and a socket on the
  other of each half, a seam plan nobody built; the gain is small because both halves already print the same way.
  Worth a later revision.
- RP's backup stop block kept and typed flush with the palm wall: the same 1.787 mm as PF, but a buried block and a
  typed number stay in the model; PF deletes the block and derives the number.
- LC's tapered tooth with a true 0.55 mm offset socket: the taper turns 0.55 mm of fit into 1.23 mm of seam slack
  (0.58 typical), and three v18 checks are left failing.
- LC's free detent prong on half A: it stands 12.5 mm proud of a loose half A and reaches 34 MPa under a 10 N
  sideways knock (LC's own figure).
- LC's thumb walls left rounded and ears left to the user: the addendum makes the fix the default.
- A 13 mm hook neck (considered by the judge for the off-table extreme): the measured neck section already sits at
  the target, and a wider neck would move PF's measured fits and the socket for nothing.

## 5. Interfaces

The hands and table design. `hands_table_design.md` was read in full, and looked at last at 11:18 on 2026-12-04
(8,784 bytes, last written 10:50). It then held its sections 1 to 4 only: its Interfaces section had not been
written. The rows marked
"hands_table" answer what its sections 1 to 3 ask of the frame or put near the seam. None of it is built into the
judge's copy. The sled and grips design was not read (the judge may not), so its rows are stated from this side.

| interface | value in this design | what the other area must match |
|---|---|---|
| Sled length, channel length and park clearance | `sled_length_mm` 110.0, unchanged. Channel half-length `stop_inner_y_mm` = `palm_front_y_mm` = 111.787 (v18 110.287); `channel_length_mm` 223.574. The backup stop block is deleted: the bare sled stops on the palm wall. Park clearance `sled_park_clearance_mm` 1.787 in CAD (v18 0.287); as printed 1.19 / 1.04 mm (typical / poor) with a 0.15 mm foot on both sled ends, 1.49 / 1.34 with the sled's bottom edges relieved (calculated). Minimum `sled_park_clearance_min_mm` 1.5, asserted | sled_grips: the sled no longer than 110.287, and nothing on the bare sled reaching past its end faces. A bed-edge relief on the sled's bottom edges (K-25) is worth 0.3 mm of park clearance. hands_table: do not add `sled_park_travel_mm` 55.287 or any stop at Y 110.287: that is K-04's 0.287 mm again, and the assert stops the build. Use this design's `stop_inner_y_mm` line; it already does not depend on `travel_each_mm`, so a stop nose needs nothing more from the frame. If the palm wall moves, the channel and the park clearance move with it |
| Win travel at each setting and the lock margin at the win stop | The frame does not set the win travel: `win_travel(hp)` is `palm_front_y_mm` less the grip's stop face. With v18's grips: 54.787 / 49.787 / 44.787 / 39.787 mm at reach 90 / 85 / 80 / 75, and 0.213 / 5.213 / 10.213 / 15.213 mm of sled left in the losing half. With the hands_table 25 mm stop nose: 29.787 / 24.787 / 19.787 / 14.787 mm, and 25.213 / 30.213 / 35.213 / 40.213 mm left. The vertical lock does not depend on that margin: the ridges hold at every sled position. `backup_stop_clearance_mm` is now a result: 2.0 with v18's grips, 27.0 with the nose | Nothing while the catch is built. If the catch is ruled out (section 6), the sled left across the seam is the only vertical lock, and the stop nose must be built to resolve K-03 |
| Guide lip and sled flange | Not changed. Lip underside Z 9.9, guide top Z 16.0, floor top Z 5.0; lower channel wall X +/-46.369, upper channel X +/-41.2725. Sled flange Z 5.4 to 9.4 with its edge at X +/-45.869: 0.5 mm each side, 0.5 under the lip, 0.4 over the floor. At each seam end the floor, walls and lips stand back 0.2 mm and are eased 0.6 mm x 45 degrees over 0.6 mm. The vertical lock does not use the flange | sled_grips may change the lip or the flange freely. If the channel section changes, `seam_mouth()` follows only as far as its four parameters go (`channel_lower_width_mm`, `channel_upper_width_mm`, `floor_thickness_mm`, `guide_lip_bottom_z_mm`): give it the new section polygon otherwise. A lip support, if one is kept, stays out of X 46 to 75, Y -19 to 29 on each side |
| Seam boss and channel width | Boss inner face X +/-47.000 (derived: `channel_lower_width_mm`/2 + 0.631), outer face X +/-73.4, top Z 19.0. Half A's boss Y -18 to 0, half B's Y 0 to 28. Frame inside the lower channel 0.001 mm3; sled side travel 0.5 mm (measured, judge's build) | `channel_lower_width_mm` stays the name of the channel width; if it changes, the boss follows. Keep everything off half B's snap arm (X 71.4 to 73.4, Y 0.6 to 25), its slot and the sockets. Free faces for anything added: half A's boss outer face (X 73.4, Y -18 to -3) and half B's frame side (X 57) beyond Y 28 |
| Grip height against palm height | Not changed: grip deck Z 18.8, crimp top Z 28.8, palm crest Z 33.8, crimp ledge 10.0, crimp-to-palm difference 5.0; the build's checks on them pass. The boss tops (Z 19.0) are 0.2 mm above the grip deck, outboard of X 47 | Nothing. hands_table keeps the crest at Z 33.8, so the print height stays 33.8 |
| Crimp width and bar ends | Between the bosses the frame is free above the guide tops (Z 16) for X -47.0 to 47.0. v18's bar (78 mm, X +/-39) is 8.0 mm from the bosses | hands_table's 88 mm bar (X +/-44) clears the bosses by 3.0 mm in X, and its underside at X 44 is at Z 22.5, 3.5 mm above the boss tops (calculated). A bar wider than 90 mm needs its underside above Z 19.5 outboard of X 45, or `seam_boss_channel_clear_mm` raised |
| Grip drop-in window | 56.787 mm between the centred bare sled and the palm wall (`palm_front_y_mm` - `sled_length_mm`/2); 113.574 mm with the sled parked at the other end. The frame is closed first and the grips go in last | A grip with the 25 mm nose is 77 mm long: the sled must be pushed 20.3 mm or more toward the other end first. With one grip left on while the frame is opened, that grip (with a nose) lies 25.2 to 40.2 mm into the other half's upper channel, which is open above; the half that holds the sled is the one moved (calculated; not swept) |
| Reach settings | Four settings kept: reach 90 / 85 / 80 / 75 at hold centres 50 / 55 / 60 / 65; the build's assert on them passes. The seam does not touch them | Nothing |
| hands_table: stop recess (X -30 to 30, Z 12 to 18.5 in the palm wall) and rib end 55.0 | The bare sled stops with its end face (Z 5.4 to 11.0) on the palm wall below the recess floor (Z 12.0) | If the rib runs to the sled end (55.0) and the soft strip stands 0.5 mm proud, the rib end (X -15 to 15, Z 10.8 to 15.0) meets the strip first: the parked sled then clears the seam by 1.287 mm in CAD, 0.69 at typical growth, unless pushed home (calculated). Keep the strip out of X -16 to 16 (two strips, X 16 to 30 each side), or end the rib 0.6 mm short of the sled end |
| hands_table: start pointers on the guide wall tops at the seam | Seam faces inboard of X 47.0 stand back 0.2 mm per half; the boss inner face is at X 47.0 | Add the pointers in `frame()`, before the seam cut, and run them to X 47.0. `seam_keep()` then sets them back 0.2 mm from the seam plane and chamfers their top seam edge (0.6 mm on A, 1.0 on B). A pointer face left on Y = 0 would be a second butt contact |
| hands_table: 1.0 mm top-edge chamfers at Z 16 and Z 19, and boss-end ramps | The seam outline's top edges are already chamfered: 0.6 mm on half A, 1.0 mm on half B, and 1.4 mm cams on the hooks' outboard top edges. Pad contact ends at Z 18.0. Boss ends are at Y -18 (A) and Y 28 (B) | Do not chamfer the seam outline a second time. To have 1.0 mm on half A as well, set `seam_key_top_chamfer_mm` = 1.0: contact is unchanged and the neck section loses 0.3 of 223.7 mm2 (calculated; not built). Guide wall tops, the bosses' inner top edges and half A's boss outer and end edges take the 1.0 mm chamfer freely. On half B: at most 0.6 mm on the arm's outer top edge (Y 0.6 to 25), and the end ramp runs from Z 19 at Y 25 to Z 16 at Y 28, not from Y 15 |
| hands_table: pad pockets in the bed face | Keep-out: X 47 to 73.4, Y -18 to 28 on each side (bosses, hooks, sockets, arms). First-layer areas in section 2.5 | The pockets as given (X -50 to 50, Y 116 to 128; X 16 to 46 each side, Y 6 to 18 from the seam) are clear of the keep-out. The seam-end pair takes 720 mm2 of bed contact per half at the end where K-05's lift acts: if the first print lifts more than 0.3 mm at the bosses, move that pair to 30 mm or more from the seam |
| hands_table: thumb wings (K-09, K-05, K-36, K-48) | Wall, brace and root have square bottom edges (built from below the bed, cut at Z 0). Ears under both thumb wall tips at (+/-115, +/-128). The thumb face check in the diff expects the flat face at X 58 to 115.5, Z 0 to 12.5 | hands_table's wall (radius 3, flat face to X 114, Z 0 to 11) replaces this design's wall line. It must keep the square bottom and leave nothing below Z 0 (its brace clip is still typed from Z -1), and `x1` and `z1` in the thumb face check must be set to its face. The ears still land under the wall tips |
| hands_table: setting marks and not-a-setting groove | Nothing of the seam lies beyond 28 mm from the seam plane | Nothing: the marks start 43 mm from it |
| Slicer settings shared by all parts | 0.2 mm layers for the frame halves from Z 0 to 19; seam bosses solid; no slicer brim on the frames; layer-start seam off the pads and hooks | hands_table's 0.08 mm variable layers over the palm crests are compatible if they start above Z 19 |
| Checks and text (docs_checks) | `checks.json` gains `seam_free_play_measured`, `frame_clear_of_the_lower_channel_at_the_seam` and `seam_snap_blocks_vertical_separation_without_sled` (with `snap_enabled`). `clearances_mm` gains measured `seam_pull_apart_play`, `seam_sideways_play_each_way`, `seam_vertical_play_each_way` and `sled_park_clearance`, measures `guide_each_side`, and loses the typed `frame_half_play_upper_bound` 0.21 and `total_seam_opening_upper_bound` 0.42. `seam_teeth` becomes `seam_hooks`; `seam_teeth_per_side` becomes `seam_hooks_per_side`. The thumb face rows report Z 0 to 12.5 | `v18\DESIGN_DECISIONS.md` still describes the tapered teeth and their 6.6 MPa rating (lines 21 to 34, 49 to 51, 55 to 57, 89 and 97); the module docstring and `model['name']` in `build.py` still say v18. To be rewritten by docs_checks, not here |

## 6. Changed approved features, and what needs the user's decision

### Changed approved features

| feature | old | new | why | cluster |
|---|---|---|---|---|
| Low flat upright thumb faces | Flat face at Y 133, X 58 to 115.5, Z 1.5 to 12.5 (11.0 mm high) above a 1.5 mm bottom radius; first layer of the wall 8.05 mm wide, the second layer overhanging it by 0.36 mm | The same face in the same place, flat from Z 0 to 12.5 (12.5 mm high); square bottom edge; first layer 10.0 mm wide (measured (PF)). Top and vertical edges keep their 1.5 mm radius | A rounded bottom edge prints its second layer over air and leaves the thumb tips, the least anchored points of each half, with 80 percent of their bed contact. Only the bottom edge changes: the face is extended downward, not moved or reshaped | K-09, K-05 |

No other approved feature is changed by this area: the palm shape, the 10 mm crimp ledge, the 5 mm crimp-to-palm
difference, the crimp width and the place of the thumb faces are untouched, and the build's checks on them pass.
The hands and table design changes the thumb wall further and lists that itself.

### Needs the user's decision

**1. Does an integral printed snap arm count as a fastener?** The binding decision is "no metal hardware and no
fasteners". The geometry cannot settle what was meant.

- The arms are printed in one piece with half B. There is no separate part, the part count stays five, and the
  device still comes apart into the two frame halves.
- For allowing them: v18's own `model.json` (line 3, status) describes a frame "held by integral snap latches at
  the seam" under "No fasteners anywhere", and `v18\DESIGN_DECISIONS.md` lines 3 to 6 name what is ruled out as
  separate parts (bolt, key, cover, screw).
- Against: v18's `fastener_free_grip` (`build.py:56`) says "no bolt, key, cover or spring" for the grip, and a snap
  arm is a spring.
- **Default the builder builds: keep the arms (`seam_snap_enabled=True`).**
- If the user rules them out: set `seam_snap_enabled=False`. That build was run once (section 7): five watertight
  parts, every check passes, the hooks still block pull-apart, and nothing but the sled holds the halves vertically.
  K-01, K-02, K-04 and K-06 are unaffected. K-03 then rests on the sled across the seam: resolved at every win stop
  only if the hands and table stop nose is built (25.2 mm or more of sled left); without the nose it is v18's
  0.213 mm at the reach 90 win. Either way, with a grip off and the sled parked nothing holds the halves vertically,
  so the frame must not be carried by one half in that state. K-08's vertical shear returns to the sled's 0.90 mm.
  The take-apart steps lose the squeeze: lift the half that holds the sled.

No decision is needed about grips: only the grip on the parking side has to come off, as in v18.

## 7. Checked, and not checked

### Checked (once each)

All on copies in `v19\review\panel\work\frame_seam_judge\`; v18 was not run.

| what | how | result |
|---|---|---|
| The final combination builds (PF's edit plus `seam_snap_enabled` and `sled_park_clearance_min_mm`) | `cad\build.py`, one run; rows read by `show_checks.py` | exit 0; five parts watertight and one component in the assembly and the print STL; no row with `pass_check` false; no false summary flag |
| Same solid as PF's build | volumes in the two `checks.json` files | identical to 0.001 mm3 for all five parts (half A 214,563.912 mm3, half B 204,153.747 mm3), so PF's `measure.py` and `measure2.py` results are quoted and not re-run |
| At risk from the combination: clearances | same run | seated overlap 0.0 mm3; free play sideways 0.449, pull apart 0.699, push together 0.0, up 0.45, down 0.45 mm; frame inside the lower channel 0.001 mm3; sled side travel 0.5 mm; park clearance 1.7868 mm; bare sled 0.0 mm3 at its stop and 46.94 mm3 at 0.1 mm beyond |
| At risk: assembly path | same run | 0.0 mm3 in every path row: half A lowered onto half B and the parked sled (21 positions over 40 mm), half B lowered (21), grip lowered into the closed frame (42), re-index (122), swap (38) |
| At risk: bed fit | same run | print outlines with ears 242.0 x 148.0 x 33.8 (A) and 242.0 x 134.0 x 33.8 (B): 7.0 mm to the bed edge in X |
| The lock | same run | hooks: 0.0 mm3 at 0.6 mm of pull-apart, 36.27 at 1.0, 196.06 at 2.0; interlock 150.8 mm2 (6.63 MPa bearing at 1000 N). Ridges, no sled: 4.455 mm3 at a 1.5 mm lift, 5.175 at -1.5. Centred sled: 8,020.86 mm3 at a 2 mm lift |
| Disputed: PF's stresses were hand formulas on simplified sections | `sections.py`, one run: plane sections of the build and contact areas by overlap volume | PF is on the safe side for the neck (13.0 against 12.3), ear, jaw and shoulder, and level on the section beside the pocket (13.7 against 13.9). PF's "10.5 with 15 mm of floor" does not reproduce: 7.1. Section 2.7 uses the measured sections |
| Disputed: click force | same run, hand formula | 7.5 N/mm in bending alone on the measured arm section, 26.4 N for the pair at 0.95 mm and friction 0.3: the top of PF's 22 to 26 N, whose low end includes twist |
| Disputed: parked sled as printed | by hand | PF's 1.34 / 1.19 mm counts one first-layer foot. The sled has one at each end: 1.19 / 1.04 mm (typical / poor), still clear |
| Disputed: hinge with the sled across the seam | by hand | PF's "about 0.9 degrees, as in v18" is not supported: the sled binds at about 1.9 degrees and v18's measured hinge is 0.70 (K-08). On a typical print the shoulder slack sets it at 1.0 degree with or without the sled |
| The geometry is as section 2.3 describes | `look.py`, one image: plan sections at Z 10 and Z 3.2, X-Z section through the ridge | matches |
| The fallback builds | `nosnap_build.py` (`seam_snap_enabled=False`), one run | exit 0; five parts watertight, one component; no row with `pass_check` false; half A 214,645.048 mm3, half B 197,880.586 mm3; pull-apart blocked as above; 0.0 mm3 at a 1.5 mm lift with no sled, either way; every path row 0.0 mm3; print outlines unchanged |
| The diff in section 2.4 is the file that was built | `make_diff.py`; `checks.json` of both builds; `check_diff.py` | the diffed `build.py` has SHA-256 95b1bd9a...4023, the hash both builds recorded. Taken back out of this file and applied to v18's `build.py`, the diff gives the built file line for line (19 hunks, 824 lines) |

Numbers all three proposals agree on were not re-derived: the boss inner face at X 47.0 and the park clearance of
1.787 mm (both also appear in the build rows above).

### Not checked

- No slicer run and no print. Overhang, bridge and first-layer statements come from mesh normals and plan sections.
- PF's measurements were not repeated on the judge's copy (same solid): the as-printed sections, first-layer areas,
  ear contact areas, the overhang audit and the opening sweep with one grip left on.
- Warp, corner lift and shrink are not modelled (K-05). The lift the shoulder window takes and the pressing force
  beyond it are PF's calculation from the skeptic's straight-line model.
- The snap arm's stiffness, the click force, friction and wear are calculated only. The squeeze of take-apart step 2
  was not tried on a hand.
- Stresses are hand formulas on measured sections, with no stress concentration factor and no finite element run.
  Case (b)'s 0.44 of the pull is the skeptic's calculation for v18's geometry, and rows 7 and 8 of the stress table
  are PF's; neither was rechecked.
- Opening with one grip left on was swept (PF) at settings 50 and 65 only, with straight lifts and v18's grips; not
  with a stop-nose grip.
- Nothing from the hands and table design is built into the copy (stop nose, recess, pointers, top-edge chamfers,
  ramps, pad pockets, radius 3 thumb walls, 88 mm bar). What section 5 says about them is calculated or read off
  their dimensions. Its sections 5 to 12 did not exist when this was written.
- The sled and grips design was not read; its interfaces are stated from this side only.
- `seam_key_top_chamfer_mm` = 1.0 and the tight and loose coupons of section 8 were not built.
- The fallback's first-layer areas and ear contact were not measured, only its build rows.
- `DESIGN_DECISIONS.md` and the reviews are not edited.

## 8. First print tests

Cheapest first.

1. **Seam coupon**, one side of the seam, before any full half. Clip half A with a box X 44 to 76, Y -20 to 16 and
   half B with X 44 to 76, Y -1 to 31, full height (in the slicer, or `frame_halves()[0]^box(44,76,-20,16,-1,40)`
   and `frame_halves()[2]^box(44,76,-1,31,-1,40)`). Print both flat as they lie, from the spool the halves will use.
   - The slot behind the arm is open and free of strings; the arm moves.
   - Half A's coupon drops into half B's under its own weight to within 2.7 mm of seated, then clicks home under 11
     to 13 N on a kitchen scale (one side, so half the pair's figure). 7 to 18 N is acceptable.
   - Pull-apart slack at the pad with a feeler gauge: 0.2 to 0.4 mm expected (0.30 at typical growth).
   - Sideways play 0.15 to 0.25 mm each way; vertical play under 0.3 mm.
   - 50 clicks in and out: force by feel, whitening at the arm root, wear on the ridge.
2. **Fit ladder** (from LC), only if test 1 is tight or sloppy: two more half B coupons. `seam_fit_x_mm`,
   `seam_fit_shoulder_mm`, `seam_ridge_height_mm` = 0.35, 0.60, 1.10 (tight) and 0.55, 0.80, 1.30 (loose); the
   default is 0.45, 0.70, 1.20. The ridge height moves with the sideways fit so that the arm still deflects 0.75 mm,
   and half A's coupon serves all three (its groove depends only on the difference of the two). Take the tightest
   that drops together with no force but the click and has 0.1 mm or more of pull-apart slack. Not built here.
3. **Full halves, before the ears are peeled.** Slide a feeler under a straightedge at each boss and each thumb tip.
   At the bosses: up to 0.15 mm, assemble as is; 0.15 to 0.3 mm, expect to press the seam flat while closing; over
   0.3 mm, reprint with the bed hotter or the draught removed, or raise `seam_fit_shoulder_mm` by 0.1 (and move the
   seam-end pad pockets, section 5). At the thumb tips any lift is cosmetic.
4. **On a flat table.** The step between the floors at the seam is 0.2 mm or less; the bare sled crosses the seam
   freely and parks at either end with its near end visibly inside the seam line (about 1.2 mm); the halves then
   come apart and go together by hand with the steps of section 2.6.
5. **Carried.** Assembled, with the sled parked and then centred, pick the frame up by one palm end: note the droop
   (about 1 degree, 2.3 mm at the far end) and whether either side unclicks. Then open it with the far grip left on
   (take apart, step 3), once at reach 90 and once at reach 75.
6. **Hand-held pull**, last. Two people pull with the device held off the table and the palms on the crests,
   building up over several rounds; after each round look for whitening at the hook necks and beside the sockets.
   This is the one case that sits at or over the target (section 2.7).

Knobs, if a test fails (calculated (PF)).

- Click too stiff or too soft: `seam_ridge_height_mm` 1.2 to 1.0 cuts the typical deflection from 0.95 to 0.75 mm,
  about 21 percent less force (the groove follows); `seam_arm_thickness_mm` works with its cube (1.8 gives 27
  percent less, 2.2 gives 33 percent more).
- A seam end lifts more than the window takes: each 0.1 mm more of `seam_fit_shoulder_mm` adds about 0.06 to
  0.10 mm of lift tolerance, 0.1 mm of slack and 0.33 degrees of droop.
- The user dislikes the catch or rules it out: `seam_snap_enabled=False` (section 6).
