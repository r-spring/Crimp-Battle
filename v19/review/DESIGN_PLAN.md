# Crimp Battle v19: design plan

Written for the builder card that builds v19, and for the owner's decisions in section 10.

**What this is.** Seven reviews of v18 gave 103 findings. They were merged into 60 clusters (`CONSOLIDATED.md`,
K-01 to K-60), the 24 in doubt were verified, and the fixes were designed by a panel. This file is the result:
one design per area, one parameter table, the decisions that were made where designs disagreed, and what is left
for the owner.

**How to use it.** Each area has a full specification in `v19/review/panel/`, with the exact edits to
`build.py`. This file says what was chosen and settles every difference between those files. Where a panel file
and this file disagree, **this file wins** (section 7 lists each case).

| area | clusters | full specification (in `v19/review/panel/`) | how it was decided |
|---|---|---|---|
| Frame and seam | K-01 to K-09 | `frame_seam_judge.md` (section 2.4 is the diff against v18's `build.py`) | three independent designs, one judge |
| Sled and grips | K-10 to K-34 | `sled_grips_judge.md` | three independent designs, one judge |
| Hands and table | K-35 to K-48 | `hands_table_design.md` (section 9 is the diff) | one design, reviewed by the panel lead |
| Documents and checks | K-49 to K-60 | `docs_checks_design.md` | written directly: the reviews agree |

**Binding decisions kept.** The device comes apart into two pieces, the two frame halves. The sled and the two
grips stay separate drop-in parts. Four reach settings (90 / 85 / 80 / 75 mm). Each half fits a 256 x 256 mm
bed with 5 mm or more to each edge. No metal hardware and no fasteners (one question on this in section 10).

**Conventions.** X across, Y along the pull (half A negative, half B positive), Z up, millimetres, seam plane
Y = 0. "Measured" means read once from a build copy by the named designer or judge; "calculated" means by hand.
Nothing in this plan has been sliced or printed.

## 1. The v19 design in short

1. **Seam:** the halves still join by lowering one straight onto the other. v18's tapered teeth become one
   square-shouldered hook per side with a gap typed for each face, contact on two pads only, and a printed snap
   arm that holds the halves together vertically whether or not the sled is across the seam.
2. **Channel:** the seam bosses are derived from the channel wall, so they cannot sit in the sled's path again.
   The bare sled stops on the palm wall and parks 1.787 mm clear of the seam.
3. **Sled and grips:** see section 3.
4. **Hands:** each grip gets a 25 mm stop nose, so the bar can never close on the palm wall; the palm crest and
   wrist edge are rounder; the crimp bar is 88 mm wide with rounded ends; the settings are marked.
5. **Checks:** every number in `checks.json` and in the instructions is measured from the exported STLs, and
   every check has a named minimum it can miss.

## 2. Frame and seam (K-01 to K-09)

Chosen: the **print-first** design (29 of 35 points; robust prototype 23, least change 21), with four grafts.
Full text, diff, stress table and print notes: `panel/frame_seam_judge.md`.

**Why this one.** It keeps the join the owner knows, and only the grip on the parking side has to come off. The
robust-prototype design locked better but needed a 7 mm sideways slide and both grips off. The least-change
design turned 0.55 mm of fit into 1.23 mm of seam slack.

**The design.**

- **Hook and socket.** Half A carries one hook per side (neck 12.0 wide, head 17.0 wide, 7.0 + 7.0 long, full
  boss height); half B has a through socket. Gaps: 0.45 mm sideways, 0.70 mm at the pull-apart shoulder, 0.90 mm
  at the tip. Every seam face is vertical or at 45 degrees: no supports.
- **Contact on two pads.** The halves touch only on the two boss pads (312 mm2). Every other seam face stands
  back 0.2 mm per half. Every bed-side seam edge has a 0.8 mm x 45 degree chamfer; socket tops have a 1.0 mm
  lead-in.
- **Vertical lock.** The outboard wall of each socket is a 2.0 mm snap arm, 21.4 mm long, with a 1.2 mm ridge
  that sits in a V groove low on the hook (Z 3.2). Click and release 22 to 26 N for the pair (calculated). One
  parameter, `seam_snap_enabled`, removes it; that fallback was built once and passes.
- **Bosses.** Inner face at X 47.000 = channel wall + 0.631 (derived). Outer face X 73.4. Half A's boss Y -18
  to 0, half B's Y 0 to 28.
- **Park clearance.** `stop_inner_y_mm` = `palm_front_y_mm` = 111.787; the backup stop block is deleted. Parked
  bare sled 1.787 mm clear of the seam (minimum 1.5, asserted before any geometry is built).
- **Bed adhesion.** Thumb walls, braces and root blocks are square at the bed. Each print STL carries four
  one-layer ears (12 mm), two of them at the seam bosses.

**Printing.** Both halves flat, table face down, 0.2 mm layers, no supports, no slicer brim. Seam bosses solid
(modifier box). With ears: A 242 x 148 x 33.8, B 242 x 134 x 33.8: 7.0 mm to the bed edges in X, clear of the
front left zone.

**Strength.** On a table the seam is in compression: pads 3.2 MPa at 1000 N. At 1000 N of seam tension the worst
hook section is 13.9 MPa, in the layer plane (target 17). The only miss: held in the air with the palm on the
crest at a 1000 N pull, the section beside the socket reaches 19.2 MPa if no floor is counted (9.8 with 15 mm
of floor) and the hook neck sits at 17.0.

**Hand steps.** Section 8.3 gives the one sequence for the whole device.

**Clusters.** K-01, K-02, K-03, K-04, K-06, K-07, K-09 resolved. K-05 (warp) has its fixes built in, but the
lift itself can only be read on the first print (test 3 in section 11). K-08 (minor) partly: vertical shear is
now held to 0.45 mm in CAD at every sled position, but the droop when carried by one end is about 1.0 degree
against v18's 0.70; a tighter shoulder would close the print window K-01 needs.

## 3. Sled and grips (K-10 to K-34)

SLED_GRIPS_PENDING

## 4. Hands and table (K-35 to K-48)

One design (`panel/hands_table_design.md`), fitted to the frame decision, then reviewed by the panel lead.

**The design.**

- **Stop nose (K-35, critical).** Each grip's base runs on 25 mm past the bar at deck height (Z 11.2 to 18.8),
  solid. The nose end is the win stop, so above the deck the bar stops 25.0 mm from the palm wall at all eight
  stops (measured). 25 mm is the finger gap of ISO 13854.
- **Cost of the nose.** Win travel per player falls from 54.787 / 49.787 / 44.787 / 39.787 mm to 29.787 /
  24.787 / 19.787 / 14.787 mm (reach 90 / 85 / 80 / 75). A grip goes on or off only while the other grip is at
  90 or 85, or off. This is the one real trade in the plan: section 10, decision 1.
- **Palm (K-37, K-42).** Crest radius 2 to 4, wrist edge radius 2 to 6, for the arched brace every hand can
  reach. Crest top stays at Z 33.8 (5 mm above the crimp), 45 degrees stays.
- **Crimp bar (K-40).** 78 to 88 mm wide, plan corners radius 3, top end edges radius 2, end undersides at 45
  degrees. It clears the seam bosses by 3.0 mm.
- **Thumb rests (K-36, K-44, K-48).** Place kept (Y 133). Edges radius 3, square at the bed, wing root 18 mm
  tall from X 55 to 73.
- **Settings (K-41, K-43).** Ticks on the guide wall tops with 1 to 4 pits (one pit = reach 90), a
  not-a-setting groove, and the sled rib ended at 55.0 so the unintended fifth seat is gone (measured: no flat
  seat between hold 65.25 and 86). Start pointers at the seam and a full-width centre mark.
- **Edges (K-44, K-46).** 1.0 mm chamfers on the guide wall tops and boss inner edges, 0.6 mm on the other boss
  edges, boss end ramps, 2 mm palm side chamfers, 0.8 mm deck chamfer.
- **Stop and table (K-45, K-39).** Two recesses per palm wall for soft strips, and three pad pockets under each
  half (section 10, decision 3). The parked sled bears on rigid wall between the strips.

**The lead's review.** Checked against the verified verdicts (`verify/verify_C7`, `verify_C6`):

| point | finding |
|---|---|
| Thumb rest place and reach settings | Kept, as the skeptics' downgrade of K-36 and K-38 requires. No relocation is designed on the strength of the simple hand model. |
| K-35 fix built | Yes, and measured at all eight stops. A smaller closing gap remains below the deck: the nose end (7.6 mm tall, Z 11.2 to 18.8) still closes on the palm wall inside the channel. It needs a fingertip pushed into the channel in front of the nose. Stated as a residual, tested in section 11 (test 8), and the nose end shape is settled in section 7. |
| Does anything block assembly | No, but fitting has a rule (other grip at 90 or 85). Opening with one grip left on was measured clear at hold 50 and 65. |
| Bed fit | Unchanged: the frame outline is the frame design's; the grip is 88 x 77 x 17.6 mm. |
| Stick-on pads and strips | They are bought parts, not printed. The plan builds the pockets and recesses and makes the pads optional: section 10, decision 3. |
| Not built together | This design was built on v18's seam, not on the judged seam. The builder's first build is the first time the two meet (section 13). |

**Clusters.** K-35, K-38, K-40, K-41, K-42, K-44, K-45, K-46, K-47, K-48 resolved. Partly, each waiting on a
hand test that no model can replace: K-36 (thumb landing), K-37 (palm coupon), K-39 (table slide; a mat is the
fallback), K-43 (starting at the centre stays a rule).

## 5. Documents and checks (K-49 to K-60)

Full text: `panel/docs_checks_design.md`. In short:

- Every number in `checks.json`, `model.json` and the print notes is measured from the STLs the build has just
  written. No typed results (K-51, K-53).
- One minimum-distance row per interface, asserted against a named clearance (K-50).
- The grip lock is tested at every setting with the sled at the centre and at both win stops; frame paths are
  swept with the grips on; a forbidden shortcut must be shown blocked (K-52, K-49).
- The tail hook is measured (K-54); straight slides are sampled with a distance bound (K-55).
- One parameter table; a scan fails the build on a new typed number in a geometry function (K-56).
- The build writes into emptied folders and asserts the file list (K-57); dead code and stale names go (K-58);
  meshes are cleaned before export (K-59); the independent verifier is the last build step (K-60).
- The assembly and opening instructions are written from section 8.3 of this file (K-49).

All twelve clusters are handled. None changes a printed shape.

## 6. Parameter table (v18 to v19, reconciled)

One table for the whole device. "Derived" means the build computes it; a derived value must not be typed. Where
two designs gave different values, the value here is the decided one and section 7 says why. Parameters that
only shape a feature in detail (plan radii, mark positions) are in the area files.

### 6.1 Frame and seam

| name | v18 | v19 | why | area |
|---|---|---|---|---|
| `seam_boss_x_mm` | [46.0, 70.0] typed | derived [47.000, 73.4] | inner face follows the channel wall, outer face follows the snap arm (K-02, K-06) | frame_seam |
| `seam_boss_channel_clear_mm` | none (boss 0.369 inside the channel) | 0.631 | boss stands outside the channel by more than the 0.45 mm sideways play (K-02) | frame_seam |
| `seam_boss_half_y_mm` | 18.0 | 18.0 (half A) | unchanged | frame_seam |
| `seam_boss_half_y_b_mm` | none | 28.0 | half B's boss reaches past the snap arm root (K-03) | frame_seam |
| `seam_boss_end_y_b_mm` | none | derived: 28.0 with the catch, 18.0 without | boss length follows the switch | frame_seam |
| `seam_tooth_*`, `seam_fit_mm` | [58.0], 4.0, 8.0, 6.0, 0.2 | deleted | tapered tooth replaced by the hook (K-01) | frame_seam |
| `seam_key_out_x_mm` | none | 70.95 | hook's outboard face; leaves 7.131 mm of guide wall beside the socket | frame_seam |
| `seam_key_neck_w_mm` | none (tooth 10.0 at the seam) | 12.0 | neck section for the off-centre hook load (K-06, K-07) | frame_seam |
| `seam_key_head_over_mm` | none | 5.0 | 2.45 mm of flat shoulder contact | frame_seam |
| `seam_key_neck_len_mm`, `seam_key_head_len_mm` | none | 7.0, 7.0 | 6.3 mm jaw in half B | frame_seam |
| `seam_fit_x_mm` | 0.2 (0.09 to 0.10 in the mesh) | 0.45 | sideways faces 0.25 / 0.15 mm as printed (K-01) | frame_seam |
| `seam_fit_shoulder_mm` | none (0.21 slack from the taper) | 0.70 | four faces grow: must exceed 0.60; slack 0.30 typical (K-01, K-05) | frame_seam |
| `seam_fit_tip_mm` | 0.2 | 0.90 | never a contact face | frame_seam |
| `seam_face_relief_mm` | 0 | 0.2 per half | contact on the two pads only (K-01) | frame_seam |
| `seam_bed_chamfer_mm` | 0 | 0.8 | bed-edge relief on every seam edge; 0.40 left after growth and foot (K-01, K-25) | frame_seam |
| `seam_socket_lead_in_mm` | 0 | 1.0 | lead-in on socket and half B pad tops | frame_seam |
| `seam_key_top_chamfer_mm` | 0 | 0.6 | hook and half A pad tops (K-46) | frame_seam |
| `seam_mouth_relief_mm` | none | 0.6 | a 0.45 mm step between halves cannot catch the sled (K-03, K-08) | frame_seam |
| `seam_snap_enabled` | none | True | one switch for the catch (section 10, decision 2) | frame_seam |
| `seam_arm_thickness_mm`, `seam_arm_root_y_mm`, `seam_arm_tip_gap_mm`, `seam_arm_slot_mm` | none | 2.0, 25.0, 0.6, 1.4 | snap arm (K-03) | frame_seam |
| `seam_ridge_height_mm`, `seam_ridge_centre_z_mm`, `seam_ridge_tip_flat_mm`, `seam_ridge_y_mm` | none | 1.2, 3.2, 0.3, [1.6, 5.6] | ridge on the arm (K-03) | frame_seam |
| `seam_groove_vertical_gap_mm`, `seam_groove_start_y_mm`, `seam_cam_chamfer_mm` | none | 0.45, 1.0, 1.4 | groove and cams on the hook; no preload at rest (K-03, K-08) | frame_seam |
| `brim_ear_diameter_mm`, `brim_ear_height_mm` | none | 12.0, 0.2 | hold-down ears, print STL only (K-05) | frame_seam |
| `stop_inner_y_mm` | sled/2 + travel + 0.5 = 110.287 | = `palm_front_y_mm` = 111.787 | bare sled stops on the palm wall; channel no longer tied to the win travel (K-04) | frame_seam |
| `sled_park_clearance_mm` | 0.287, unnamed | derived 1.787 | names the margin (K-04) | frame_seam |
| `sled_park_clearance_min_mm` | none | 1.5 | asserted before any geometry is built (K-04) | frame_seam |
| `backup_stop_clearance_mm` | 0.5 typed | derived: 27.0 with the stop nose (2.0 without) | follows from the two lines above and the win travel | frame_seam, hands_table |
| `channel_length_mm` | 220.574 | 223.574 | follows `stop_inner_y_mm` | frame_seam |
| `stop_top_z_mm` | 10.0 | deleted | backup stop block removed (K-04) | frame_seam |

### 6.2 Hands and table

| name | v18 | v19 | why | area |
|---|---|---|---|---|
| `stop_nose_length_mm` | none | 25.0 | bar stops 25 mm from the palm wall above the deck (K-35, K-47, K-03) | hands_table |
| `stop_nose_local_y_mm` | none (stop face at local 7.0) | derived 32.0 | the grip's stop face | hands_table |
| `win_travel(hp)` | 54.787 / 49.787 / 44.787 / 39.787 | 29.787 / 24.787 / 19.787 / 14.787 | win stop on the nose (K-35) | hands_table |
| `travel_each_mm` | 54.787 | derived 29.787 | follows | hands_table |
| `palm_inner_crest_radius_mm` | 2.0 | 4.0 | wider crest band for the arched brace (K-37, K-42) | hands_table |
| `palm_wrist_edge_radius_mm` | 2.0 | 6.0 | no 2 mm edge under the heel (K-37) | hands_table |
| `crimp_width_mm` | 78.0 (typed -39, 39 in the solid) | 88.0, read by `crimp_bar()` | four fingers of a large hand (K-40) | hands_table |
| `crimp_end_plan_radius_mm`, `crimp_end_top_radius_mm` | none | 3.0, 2.0 | rounded bar ends (K-40, K-44) | hands_table |
| `thumb_wall_edge_radius_mm` | 1.5 (typed in the solid) | 3.0, read by the wall line | rounder edges (K-36, K-44) | hands_table |
| thumb wall, brace, root (`build.py:127-131`) | rounded bottoms from Z 0 | built from below the bed and cut at Z 0; wing root 18 mm tall from X 55 to 73 | square at the bed (K-09, K-05); wing root 1.65 times stiffer (K-48) | hands_table (replaces the frame design's lines) |
| thumb face check | flat face Z 1.5 to 12.5, X to 115.5 | Z 0 to 11, X 58 to 114 | follows the wall above | hands_table |
| `rib_end_y_mm` | 54.0 typed | 55.0 | removes the fifth seat (K-41) | hands_table, on the sled |
| `centre_mark_half_x_mm` | 18.0 typed | 40.27 | start mark reaches the pointers (K-43) | hands_table, on the sled |
| `top_edge_chamfer_mm` | 0 | 1.0 | guide wall tops, boss inner top edges (K-44) | hands_table |
| `boss_top_chamfer_mm` | 0 | 0.6 | other boss top edges, off the seam outline (K-44, K-46) | hands_table |
| `palm_side_chamfer_mm` | 0 | 2.0 | palm block side edges (K-44) | hands_table |
| `deck_chamfer_mm` | 0 | 0.8 | grip deck perimeter (K-44) | hands_table |
| `stop_strip_x_mm` | none | [16.0, 30.0] | two strip recesses per palm wall, clear of the parked sled's rib (K-45) | hands_table |
| `pad_pocket_depth_mm` | none | 1.0 (0 if the owner rules pads out) | pad pockets in the bed face (K-39) | hands_table |
| `print_copy()` recentring | float centre | whole-millimetre centre | float32 export stays watertight | hands_table |

### 6.3 Sled and grips

SLED_GRIPS_PARAMETERS_PENDING

### 6.4 Unchanged and relied on

`channel_lower_width_mm` 92.738, `channel_upper_width_mm` 82.545, `floor_thickness_mm` 5.0, `guide_top_z_mm`
16.0, `seam_boss_top_z_mm` 19.0, `sled_length_mm` 110.0, `palm_front_y_mm` 111.787, `frame_main_width_mm`
114.0, the four reach settings (hold centres 50 / 55 / 60 / 65), the 10 mm crimp ledge and the 5 mm
crimp-to-palm difference.

## 7. Reconciliation

Each line is a place where two designs disagreed or overlapped, and what the builder builds.

| # | conflict | decided | why |
|---|---|---|---|
| R1 | Channel end. Hands and table first set `stop_inner_y_mm` to 110.287 through a new park-travel parameter; the frame design sets it to the palm wall (111.787). | The frame design's line. No `sled_park_travel_mm`. | 110.287 is K-04's 0.287 mm park clearance again. The stop nose limits the win travel on the grip, so the channel need not. |
| R2 | Thumb wall, brace and root block: both designs rewrite `build.py:127-131`. | The hands and table lines (radius 3, wing root 18 mm). | They include the frame design's one requirement, a square bottom edge. The thumb face check reads X 58 to 114, Z 0 to 11. |
| R3 | Top-edge chamfers on the seam bosses. | The seam outline keeps the frame design's 0.6 mm (A) and 1.0 mm (B) and is not chamfered again. `seam_boss()` takes the hands and table replacement (0.6 mm other edges, 1.0 mm inner edge, end ramps; half B's ramp at Y 25 to 28; at most 0.6 mm on the snap arm's outer top edge). | A second chamfer on the outline would cut into the pads and hooks. |
| R4 | Pad pockets near the seam (first drawn at Y 6 to 18). | Moved to Y 30 to 42. | They took 720 mm2 of bed contact per half where warp lifts the seam end (K-05). Bed contact left: 16,632 / 16,037 mm2 (calculated). |
| R5 | Soft strips at the stop against the parked sled. | Two strips per wall at X 16 to 30 each side; X -16 to 16 stays rigid. | The parked bare sled's rib end bears between the strips, so the 1.787 mm park clearance holds. |
| R6 | Start pointers on the guide wall tops at the seam. | Built in `frame()` before the seam cut, run to X 47.0. | The seam cut then sets them back 0.2 mm like every other central seam face; a pointer left on Y = 0 would be a third contact. |
| R7 | Win travel. The frame design quoted v18's travel (54.787 mm at reach 90). | The stop nose's travel: 29.787 / 24.787 / 19.787 / 14.787 mm. `backup_stop_clearance_mm` becomes 27.0, derived. | The nose is the K-35 fix. It also leaves 25.2 mm or more of sled in the losing half at every win (v18: 0.213 mm at reach 90), which backs up K-03. |
| R8 | Hand steps. Each design wrote its own. | One sequence, section 8.3. | The frame steps did not know the nose's fitting rule; the hands steps did not know the catch. |
| R9 | `seam_boss()` with the hands and table edges was written but not run on the judged seam. | The builder merges the two and treats the first build as the check: seated overlap 0.0 mm3, the seam play rows, and the lowering path, once. | Each was built only on its own copy. |
| R10 | Stick-on pads and strips are not printed parts. | Pockets and recesses are built; pads and strips are optional (section 10, decision 3). | The device works without them; K-39 and K-45 are then handled by a mat and by the rigid stop band. |
SLED_GRIPS_RECONCILIATION_PENDING

## 8. Cross-area interfaces

### 8.1 Values every area must match

| interface | value | set by | must match |
|---|---|---|---|
| Sled length | 110.0 mm (at most 110.287); nothing on the bare sled past its end faces | sled_grips | frame_seam (park clearance) |
| Channel end and park clearance | `stop_inner_y_mm` 111.787; parked bare sled 1.787 mm clear of the seam in CAD, 1.19 typical as printed (1.49 with the sled's bottom end edges relieved) | frame_seam | sled_grips, hands_table |
| Win travel per player | 29.787 / 24.787 / 19.787 / 14.787 mm at reach 90 / 85 / 80 / 75 | hands_table (stop nose) | sled_grips (lock checked at these stops), docs_checks |
| Sled left in the losing half at a win | 25.213 / 30.213 / 35.213 / 40.213 mm | hands_table | frame_seam (only needed if the catch is ruled out) |
| Seam boss | inner face X +/-47.000, outer X +/-73.4, top Z 19.0; keep-out X 47 to 73.4, Y -18 to 28 each side | frame_seam | hands_table (pockets, bar, chamfers), sled_grips (any lip support) |
| Crimp bar | 88 mm wide (X +/-44), underside rising at 45 degrees from X 40 to 44; clears the bosses by 3.0 mm and the guide walls by 4.772 mm | hands_table | sled_grips (the bar is on the grip), frame_seam |
| Grip base and stop nose | base local Y -45 to +32 (77 long), solid from local 8 to 32, Z 11.2 to 18.8; stop contact centroid Z 14.37 | hands_table | sled_grips (rail slots end at local 8) |
| Grip drop-in | a 77 mm grip goes in with the sled pushed 21.2 mm or more toward the other end: the other grip at 90 (8.574 mm room) or 85 (3.574), or off | hands_table, frame_seam | sled_grips (fit steps), docs_checks |
| Grip and palm heights | grip deck Z 18.8, crimp top Z 28.8, palm crest Z 33.8 (5.0 difference), crimp ledge 10.0 | sled_grips, hands_table | frame_seam (print height 33.8) |
| Reach settings | 90 / 85 / 80 / 75 at hold centres 50 / 55 / 60 / 65; ticks at Y 43 / 48 / 53 / 58 | sled_grips (index), hands_table (marks) | docs_checks |
| Sled rib and centre mark | rib end 55.0, flush with the sled end; centre mark X -40.27 to 40.27 | hands_table | sled_grips |
| Slicer | 0.2 mm layers; frames: no slicer brim, bosses solid, 0.08 mm variable layers only above Z 31.4 | frame_seam, hands_table | all |
SLED_GRIPS_INTERFACES_PENDING

### 8.2 Checks and text that follow from the interfaces

`checks.json` gains the seam rows the frame design names (`seam_free_play_measured`,
`frame_clear_of_the_lower_channel_at_the_seam`, `seam_snap_blocks_vertical_separation_without_sled`), the 25.0 mm
gap above the deck at all eight stops with at least 300 mm2 of stop contact, the travel table, the fifth-seat
scan, and the rows of `panel/docs_checks_design.md`. `v18/DESIGN_DECISIONS.md` describes the tapered teeth and
their 6.6 MPa rating: v19's copy is rewritten from this plan.

### 8.3 Hand steps for the whole device

HAND_STEPS_PENDING

## 9. Changed approved features

The owner's instruction of 2026-12-04 ("fix everything"): where a fix changes an approved feature, the fix is
the default and the feature changes only as far as the fix needs.

| feature | old (v18) | new (v19) | why | cluster |
|---|---|---|---|---|
| Palm shape | crest radius 2 at Y 113.787; wrist edge radius 2; planar slope 24.34 mm | crest radius 4 at Y 115.787; wrist edge radius 6; planar slope 17.86 mm. Crest top Z 33.8, 45 degrees and the 30 mm nominal slope kept | The arched brace meets the crest at 38 degrees and the wrist edge at 54. Radius 4 widens the crest band to about 8 mm at 2 mm of palm indentation, against 2 to 3 mm. Keeping the crest top at 33.8 is what moves the slope out 2.0 mm | K-37, K-42 |
| Crimp width | 78 mm, square ends | 88 mm, plan corners radius 3, top end edges radius 2, 45 degree end undersides | Four fingers of a large hand; round ends for the little finger | K-40 |
| Thumb faces (place kept, Y 133) | flat X 56.5 to 115.5, Z 1.5 to 12.5; edges radius 1.5; rounded bottom edge | flat X 51 to 114, Z 0 to 11; edges radius 3; square bottom edge | The rounded bottom printed its second layer over air and left the thumb tips with 80 percent of their bed contact; rounder top edges are the cheap fix the verification allows. The place does not move | K-09, K-05, K-36, K-44 |
| Win stroke (approved behaviour) | per player 54.787 / 49.787 / 44.787 / 39.787 mm | 29.787 / 24.787 / 19.787 / 14.787 mm | The stop nose (section 10, decision 1) | K-35 |
| Thumb wing height near the root | 14 mm | 18 mm from X 55 to 73, in front of the wall; the thumb face stays 14 mm | Wing root under a hard lean | K-48 |
SLED_GRIPS_CHANGED_FEATURES_PENDING

Unchanged: the 10 mm crimp ledge, the 5 mm crimp-to-palm height difference, the place of the thumb faces, the
four reach settings.

## 10. Needs the user's decision

Only real either-or choices. The builder builds the default unless the owner says otherwise.

**1. Finger protection or stroke (K-35).** The reach setting fixes the gap between the bar and the palm wall at
the start. Every millimetre left open at the stop is a millimetre of win travel lost: the geometry cannot give
both.

- **Default: the 25 mm stop nose is built.** Nothing can be crushed between the bar and the palm wall. Two
  players on the same setting share 59.6 / 49.6 / 39.6 / 29.6 mm of stroke (v18: 109.6 / 99.6 / 89.6 / 79.6).
  That is under the 40 mm the owner once rejected as too short, at the 80 and 75 settings. Grips go on and off
  only with the other grip at 90 or 85.
- Otherwise: v18's stroke, and the confirmed critical pinch of a thumb or dropped little finger. A shorter nose
  is one parameter (`stop_nose_length_mm`), but under 25 mm it no longer clears a finger.

**2. Does a printed snap arm count as a fastener?** The seam's vertical lock is a spring arm printed in one
piece with half B. No separate part; the part count stays five.

- **Default: keep the arms** (`seam_snap_enabled=True`). v18's own `model.json` already describes "integral
  snap latches" under "no fasteners".
- If ruled out: `seam_snap_enabled=False` (built once, passes). Then only the sled holds the halves together
  vertically. With the stop nose that is 25.2 mm or more of sled at every win, but with a grip off and the sled
  parked nothing holds them, so the frame must not be carried by one half in that state.

**3. Stick-on pads and stop strips.** Silicone or EPDM pads under each half (K-39) and two soft strips in each
palm wall (K-45) are bought, not printed.

- **Default: pockets and recesses are built, pads and strips fitted.** Pads only help a player who presses down;
  the hands-on slide test decides whether they are enough.
- If ruled out: `pad_pocket_depth_mm = 0`, no strip recesses, and the instructions say to play on a mat.
SLED_GRIPS_DECISIONS_PENDING

## 11. First print tests

In order, cheapest first. Coupons come before any full part.

FIRST_PRINT_TESTS_PENDING

## 12. Every cluster: where the plan handles it

"Yes" = the fix is in the design. "Partly" = the fix is in, but a print or hand test must confirm it, or a
stated part is left. No confirmed critical or major cluster is left without a fix.

CLUSTER_TABLE_PENDING

## 13. Not checked

- Nothing was sliced, printed or pulled. Every as-printed figure is calculated from the verified deviation band
  (wall growth 0.05 to 0.15 mm per face, first-layer foot up to 0.15 mm).
- The area designs were each built on their own copy of v18. **They have never been built together.** The
  builder's first full build is that test; R9 names what to read from it.
- Stresses are hand formulas on sections measured from the meshes: no finite element run, no stress
  concentration factors.
- Warp, shrink, creep, wear and impact at the stop are not modelled.
- Hand comfort, thumb reach, table slide and stop harshness need hands: section 11.
- The documents and checks design is a specification; none of it is written as code.
