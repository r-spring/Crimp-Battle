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
3. **Grip lock:** v18's two thin square teeth become a rack of three buttress teeth across the rib and both
   rails, all three in mesh at every setting. Tooth and land are each thickest at their own root, which is what
   the 5 mm pitch had prevented: 5.5 to 8.7 MPa at 1000 N on one tooth by the reviews' formula, against 67 to
   100 in v18 (target 9). With friction on the tooth faces added, the target holds while the three teeth share
   the pull, but not on one tooth alone (11.3 and 13.2 MPa): section 3. Nothing on the grip or sled prints in
   mid-air or needs support.
4. **Heights:** the grip deck, the crimp and the palm crest all rise 2.0 mm (crimp top Z 30.8, palm crest
   Z 35.8), which gives the grip body, the sled and the lock their sections. The 10 mm ledge and the 5 mm
   crimp-to-palm difference are kept.
5. **Hands:** each grip gets a 25 mm stop nose, so the bar can never close on the palm wall; the palm crest and
   wrist edge are rounder; the crimp bar is 88 mm wide with rounded ends; the settings are marked.
6. **Checks:** every number in `checks.json` and in the instructions is measured from the exported STLs, and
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

- **Guide lip (from the sled and grips design, K-13).** The lip's underside becomes a 45 degree face from the
  channel wall at Z 7.4 to the lip edge at Z 12.4965, over a bevelled sled flange. No support under the lip.

**Printing.** Both halves flat, table face down, 0.2 mm layers, no supports, no slicer brim. Fill (the lead's
rule, added after the critic pass; the frame judge specified only the boss box): at least 4 perimeters and 5 top
and bottom layers everywhere, and 100 percent infill inside three boxes on each half, in assembly coordinates:
the seam zone (X 30 to 73.4 on each side, 30 mm each side of the seam, Z 0 to 19: bosses, hooks, sockets, the
guide wall and lip beside them and the 15 mm of floor the stress rows count); the palm wall's stop band (X -45
to 45, from the wall face 6 mm into the block, Z 5 to 22); and the thumb wing roots (X 45 to 75, 60 to 90 mm
from the seam, Z 0 to 18). With ears: A 242 x 148 x 35.8, B 242 x 134 x 35.8 (2 mm taller than the frame judge's 33.8,
because the palm crest rises with the crimp: R11): 7.0 mm to the bed edges in X, clear of the front left zone.

**Strength.** On a table the seam is in compression: pads 3.2 MPa at 1000 N. At 1000 N of seam tension the worst
hook section is 13.9 MPa, in the layer plane (target 17). The only miss is the device held in the air with the
whole palm load on the crest at a 1000 N pull. With the crest at Z 35.8 that case rises from the frame judge's
1.38 to 1.55 times the pull (calculated by the lead with the judge's formula): hook neck 19.1 MPa, and the
section beside the socket 21.6 MPa if no floor is counted (11.0 with 15 mm of floor). The hand-held pull is the
last print test for that reason.

**Hand steps.** Section 8.3 gives the one sequence for the whole device.

**Clusters.** K-01, K-02, K-03, K-04, K-06, K-07, K-09 resolved. K-05 (warp) has its fixes built in, but the
lift itself can only be read on the first print (test 8 in section 11). K-08 (minor) partly: vertical shear is
now held to 0.45 mm in CAD at every sled position, but the droop when carried by one end is about 1.0 degree
against v18's 0.70; a tighter shoulder would close the print window K-01 needs.

## 3. Sled and grips (K-10 to K-34)

Chosen: the **print-first** design as the base (26 of 35 points; robust prototype 25, least change 22), with the
judge's own lock in place of its tooth row. Full text, functions, stress table and print notes:
`panel/sled_grips_judge.md`.

**Why a new lock.** None of the three designs reached the 9 MPa target across layers for the two critical lock
clusters with one tooth carrying 1000 N (25.6, 14.7 to 29.2 and 13.6 to 16.4 MPa). All three treated the 5 mm
pitch as a ceiling. The judge found the way round it: in one row, tooth thickness plus land thickness is always
5 mm less the play, and the earlier designs spent that as two thin rectangles. Sloping the backs gives the same
4.25 mm to the tooth where the tooth bends and to the land where the land bends.

**The design.**

- **Rack (K-10, K-11, K-12).** Three teeth on the grip, loaded faces vertical at local Y -15, -20, -25, each a
  strip across all three slots (bearing width 60.4 mm). Six notches per sled half across the rib and both rail
  heads (58.0 mm). Backs slope 2.0 along Y per 1.0 of height: tooth 1.2 thick at the tip and 4.4 at the roof,
  land 1.05 at the top and 3.85 at the foot. All three teeth are in mesh at each of the four settings. Each tooth
  prints as a bridge between two legs that stand on the bed.
- **Seat (K-15, K-16).** The grip's bed face sits on the sled deck (Z 11.2). Nothing else touches at rest: 0.6 mm
  over the land tops, 0.75 mm under the tooth tips. Under load the grip rocks 1.06 to 1.50 degrees until the hook
  catches (v18: 1.6 to 2.2), and the lock is sized for that rocked state.
- **Hook (K-14, K-22).** Four lips, all on the two inner legs, one each side, so their sideways pushes cancel.
  They sit 1.0 mm under 45 degree flanks, start 1.1 mm above the bed, and have a root 2.5 mm high. Free lift
  0.9 mm over the first 5 mm (carries the load), opening to 1.7 mm (lets the grip tilt). Clear tilt window 3.1 to
  7.0 degrees in CAD (measured).
- **Sections (K-17, K-18).** The 2.0 mm of extra height goes into taller legs and taller rib and rail heads:
  grip body I 2552 mm4 (v18 1292), sled at a notch I 6651 mm4. Body 13.2 to 16.3 MPa, sled 14.6 to 16.7 MPa at
  1000 N (target 17).
- **Fits (K-23, K-24, K-25).** 0.40 mm per side on the rib and rail heads; 0.35 + 0.40 mm along the pull; a
  0.4 mm x 45 degree relief on every bed edge that is a fit.
- **Sled and guide lip (K-13, K-26).** The sled flange is bevelled at 45 degrees under a 45 degree guide lip,
  0.40 mm apart square to the faces; rail and rib flanks at 45 degrees. No face on the sled is flatter than 45
  degrees and nothing needs support. The tail recesses are gone (K-28).
- **Carried from hands and table.** The 25 mm stop nose (with a 3 mm chamfer on its top end edge), the 88 mm bar,
  the rib ended flush at 55.0.

**Printing.** Sled flat, bottom on the bed (91.7 x 110.0 x 13.8 mm, 119.5 g). Grips flat, bar up (88.0 x 77.0 x
19.6 mm, 62.3 g each). No supports, no brim. Solid sections (100 percent infill or enough perimeters). Longest
bridge 30.8 mm (v18: 31.0). Every flat height is on the 0.2 mm layer grid (K-31).

**Strength at 1000 N on one tooth alone** (the panel's formula; target 9 MPa across layers).

| case | tooth root | land root |
|---|---|---|
| grip level | 5.5 | 6.3 |
| grip rocked as far as the hook allows | 7.6 | 8.7 |
| rocked, with friction 0.25 on the tooth faces (the judge's added term) | 11.3 | 13.2 |
| rocked, friction 0.25, three teeth sharing with the worst at twice its even share | 7.6 | 8.8 |
| outer bound: the whole 1000 N as a line on the far edge of the overlap (not reached while the faces touch over their height) | 10.3 | 12.3 |

So the target is met by the formula the reviews and skeptics used. With friction added it is met while the teeth
share, and on one tooth alone only up to 790 N (tooth) and 680 N (land); in the outer bound up to 870 N and
730 N. Those misses are stated, not relabelled; the pull tests (7a and 14) are what settle them.

**Other sections over their target, each in one stated case.**

- Hook lip root at the win stop, setting 75, the other hand off, no friction on the stop face: 18.1 MPa in-plane
  (target 17; met there up to 940 N). In play: 11.6 to 14.9.
- Rail neck at the win stop: 7.2 MPa across layers, or 10.3 if only 7 mm of neck works (target 9).

**The 2000 N proof load.** The targets of 17 and 9 MPa at 1000 N are the proof requirement (34 and 18 MPa at
2000 N) halved, so every section that meets its target at 1000 N also meets the proof, and every stated miss is
a miss of the proof as well. Doubled (calculated): the lock on one tooth alone with friction 22.6 and 26.4 MPa
against 18; the hook lip at the stop 36.2 against 34; the frame held in the air with the palm load on the crest
38.2 and 43.2 against 34. No print test in section 11 goes above 1000 N.

**What the lock gives up.** Sloped backs hold one way only. Pulled toward the palm wall a grip is locked. Pushed
toward the centre it clicks over the notches, 5 mm a click, as far as setting 90. This is a changed approved
feature (section 9) and the owner's decision 4 (section 10).

**Clusters.** Resolved: K-10 to K-19, K-22 to K-32. Partly: K-21 (major), K-20, K-33, K-34 (minor).

- **K-21, a pull angled upward.** The angle at which the nose starts to lift is not raised: 11 to 14 degrees
  above level with no friction, 18 to 21 with friction (calculated; v18 reads the same by this formula). The
  verification found that a braced squeeze does not reach it; an arm pull with the hand off the palm block can.
  What changes is the result, and it depends on where the sled is:
  - Sled within 20.2 mm of the centre: the grip slides until its nose is on the palm wall, with the bar still
    25 mm from the wall and 20 mm of tail on the rails.
  - Sled more than 20.2 mm toward the other player (possible only while the other grip is at 90 or 85, whose
    stops are at 29.787 and 24.787 mm): the tail leaves the rib and rails before the nose reaches the wall, and
    **the grip comes off in the hand** under load (the judge's calculation: slide to the wall 79.787 - hold + d,
    slide off the rails 100 - hold). Once a grip lets go the sled runs toward the other player, so it can pass
    20.2 mm during the release itself (the critic's reasoning; not calculated).
  - In both cases the other player's nose still stops the sled with his bar 25 mm from his wall: the crush that
    made this outcome critical in v18 does not happen.
  Raising the angle needs hooked tooth faces, which add about 8 MPa at the roots and undo the K-11 and K-12 fix:
  decision 5. No geometry was found that keeps a lifted grip on the rails without also blocking the way grips
  are fitted and removed, which is the same motion.

## 4. Hands and table (K-35 to K-48)

One design (`panel/hands_table_design.md`), fitted to the frame decision, then reviewed by the panel lead.

**The design.**

- **Stop nose (K-35, critical).** Each grip's base runs on 25 mm past the bar at deck height (Z 11.2 to 20.8
  on the raised deck), solid. The nose end is the win stop, so above the deck the bar stops 25.0 mm from the
  palm wall at all eight stops (measured by this designer and again by the sled and grips judge). 25 mm is the
  finger gap of ISO 13854.
- **Cost of the nose.** Win travel per player falls from 54.787 / 49.787 / 44.787 / 39.787 mm to 29.787 /
  24.787 / 19.787 / 14.787 mm (reach 90 / 85 / 80 / 75). A grip goes on or off only while the other grip is at
  90 or 85, or off. This is the one real trade in the plan: section 10, decision 1.
- **Palm (K-37, K-42).** Crest radius 2 to 4, wrist edge radius 2 to 6, for the arched brace every hand can
  reach. The crest stays 5 mm above the crimp, which puts it at Z 35.8 (R11); 45 degrees stays.
- **Crimp bar (K-40).** 78 to 88 mm wide, plan corners radius 3, top end edges radius 2, end undersides at 45
  degrees. It clears the seam bosses by 3.0 mm in X.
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
| K-35 fix built | Yes, and measured at all eight stops. A smaller closing gap remains below the deck: the nose end still closes on the palm wall inside the channel, on a flat band 6.2 mm high. It needs a finger pushed more than 3 mm below the deck in front of the nose. The lead asked the sled and grips judge to reduce it: the nose's top end edge is now a 3 mm x 45 degree chamfer, so a fingertip lying on that edge meets a wedge, not a square corner. What is left is stated as a residual, guarded by a rule (nothing goes into the channel between a grip and its wall) and tested in section 11 (test 13). |
| Does anything block assembly | No, but fitting has a rule (other grip at 90 or 85). The tilt path of the longer grip was swept clear by the sled and grips judge. |
| Bed fit | The frame outline is the frame design's, 2 mm taller; the grip is 88 x 77 x 19.6 mm. |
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
- One parameter table; a scan fails the build on a new typed number in a geometry function, measured against a
  baseline recorded at the first v19 build (K-56, R19).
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
| `seam_boss_x_mm` | [46.0, 70.0] typed | derived [47.000, 73.4]; **[47.000, 83.4] after the 5 Dec fix (R20)** | inner face follows the channel wall, outer face follows the snap arm (K-02, K-06) | frame_seam |
| `seam_boss_channel_clear_mm` | none (boss 0.369 inside the channel) | 0.631 | boss stands outside the channel by more than the 0.45 mm sideways play (K-02) | frame_seam |
| `seam_boss_half_y_mm` | 18.0 | 18.0 (half A) | unchanged | frame_seam |
| `seam_boss_half_y_b_mm` | none | 28.0 | half B's boss reaches past the snap arm root (K-03) | frame_seam |
| `seam_boss_end_y_b_mm` | none | derived: 28.0 with the catch, 18.0 without | boss length follows the switch | frame_seam |
| `seam_tooth_*`, `seam_fit_mm` | [58.0], 4.0, 8.0, 6.0, 0.2 | deleted | tapered tooth replaced by the hook (K-01) | frame_seam |
| `seam_key_out_x_mm` | none | 70.95 as judged; **80.95 after the 5 Dec fix (R20)** | hook's outboard face; leaves 7.131 mm of guide wall beside the socket | frame_seam |
| `seam_key_neck_w_mm` | none (tooth 10.0 at the seam) | 12.0 as judged; **14.0 after the 5 Dec fix (R20)** | neck section for the off-centre hook load (K-06, K-07) | frame_seam |
| `seam_key_head_over_mm` | none | 5.0 | 2.45 mm of flat shoulder contact | frame_seam |
| `seam_key_neck_len_mm`, `seam_key_head_len_mm` | none | 7.0, 7.0 as judged; **8.0, 8.0 after the 5 Dec fix (R20)** | 6.3 mm jaw in half B | frame_seam |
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

| name | v18 | v19 | why | area |
|---|---|---|---|---|
| `sled_deck_top_z_mm` | 11.0 | 11.2 | the grip's bed face seats on the deck (K-15) | sled_grips |
| `dovetail_top_z_mm` | 15.5 | 17.6 | taller rail head: the notch stays above the flanks (K-11, K-12, K-18, K-31) | sled_grips |
| `index_rib_top_z_mm` | 15.0 | 17.6 | rib and both rails carry the same lands | sled_grips |
| `index_notch_floor_z_mm` | 13.0 | 15.8 | foot of the notch (K-12, K-19) | sled_grips |
| `index_channel_roof_z_mm`, `hook_roof_z_mm` | 16.0, 16.6 | 18.2, 18.2 (asserted equal) | 0.6 mm over the land tops; each tooth runs across all three slots (K-10, K-15) | sled_grips |
| `hold_base_top_z_mm` | 18.8 | 20.8 | grip body section (K-17) | sled_grips |
| `crimp_top_z_mm` | 28.8 | 30.8 | follows the deck: the crimp ledge stays 10.0 | sled_grips |
| `palm_actual_max_z_mm` | 33.8 | 35.8 | keeps the 5 mm crimp-to-palm difference; the frame is 35.8 tall | sled_grips, on the frame |
| `hold_base_length_mm` | 52.0 | derived 77.0 | the stop nose (K-35) | sled_grips, hands_table |
| `guide_lip_bottom_z_mm` | 9.9 (flat underside) | 7.4, new meaning: where the 45 degree underside leaves the channel wall | support-free lip (K-13) | sled_grips, on the frame |
| `v19_flange_edge_top_z_mm`, `v19_flange_bevel_top_x_mm` | flat flange top at 9.4 | 7.334, 42.0 | bevelled flange, 0.40 mm square to the lip (K-13) | sled_grips |
| `index_positions_mm` | [20 .. 45] | not read; `notch_positions()` gives 25, 30, 35, 40, 45, 50 | one notch for each tooth at each setting | sled_grips |
| `index_teeth_*`, `index_tooth_*` | two teeth, 2.0 and 1.0 high, 2.0 thick, fit 0.25 | not read | replaced by the `v19_tooth_*` and `v19_fit_*` names | sled_grips |
| `hook_local_y0_mm`, `hook_local_y1_mm`, `hook_lip_drop_mm` | -46.0, -34.0, 0.55 | not read | replaced by the `v19_lip_*` names | sled_grips |
| `v19_tooth_face_local_y_mm` | teeth centred at -20 and -30 | [-15.0, -20.0, -25.0] | three teeth at the notch pitch (K-11) | sled_grips |
| `v19_tooth_tip_mm`, `v19_tooth_tip_z_mm`, `v19_tooth_back_slope` | 2.0 thick, square | 1.2, 16.6, 2.0 | buttress tooth, 4.4 thick at the roof (K-11) | sled_grips |
| `v19_tooth_root_fill_mm`, `v19_notch_fill_mm`, `v19_corner_fill_mm` | none | 0.3, 0.4, 0.4 | 45 degree fills at the loaded corners (K-19) | sled_grips |
| `v19_fit_loaded_mm`, `v19_fit_back_mm` | 0.25, 0.25 | 0.35, 0.40 | 0.75 mm of play along the pull (K-23) | sled_grips |
| `v19_groove_half_mm`, `v19_channel_half_mm` | 7.3, 15.5 | 7.4, 15.4 | 0.40 mm per side on rail and rib heads (K-24) | sled_grips |
| `v19_bed_relief_mm` | none | 0.4 | relief on every bed edge that is a fit (K-25) | sled_grips |
| `v19_rail_x_mm`, `v19_rail_end_y_mm` | 29, 54 (typed) | 29.0, 54.0 | unchanged, now named; rails stay 0.5 mm short of the stop strips | sled_grips |
| `v19_rail_neck_half_mm`, `v19_rail_head_half_mm` | 4.0, 7.0 | 4.8, 7.0 | 45 degree flank in place of 36 (K-26) | sled_grips |
| `v19_rib_neck_half_mm`, `v19_rib_head_half_mm` | 15.0, plain rib | 12.8, 15.0 | the rib gets the same flanks, for the two lips in the channel (K-14) | sled_grips |
| `v19_rail_flank_z_mm` | 10.8 to 13.0 | [12.0, 14.2] | on the 0.2 grid; lip root 2.5 high (K-14, K-26, K-31) | sled_grips |
| `v19_rail_end_chamfer_mm` | none | 1.0 | lead-in on the head ends (K-32) | sled_grips |
| `v19_slot_local_y_mm` | -46 to 8 (typed) | [-46.0, 8.0] | slots end at local 8, solid nose beyond | sled_grips |
| `v19_lip_out_mm`, `v19_lip_local_y_mm`, `v19_lip_free_lift_mm` | 0.89 of overlap, -46 to -34, lift 1.151 | 1.4, [-45.0, -40.0, -34.0], [0.9, 1.7] | hook lips (K-14, K-16, K-22) | sled_grips |
| `v19_nose_chamfer_mm` | none | 3.0 | top edge of the stop face (K-35 residual) | sled_grips |
| `v19_centre_mark_mm` | 0.7 wide, 0.3 high | [1.2, 0.4] | two perimeters and two layers (K-30, K-31) | sled_grips |

Deleted with their code: `tail_recess()`, v18's `index_notches()`, the 36 degree rail flanks.

### 6.4 Unchanged and relied on

`channel_lower_width_mm` 92.738, `channel_upper_width_mm` 82.545, `floor_thickness_mm` 5.0, `guide_top_z_mm`
16.0, `seam_boss_top_z_mm` 19.0, `sled_length_mm` 110.0, `palm_front_y_mm` 111.787, `frame_main_width_mm`
114.0, the grip's bed face at Z 11.2, the four reach settings (hold centres 50 / 55 / 60 / 65), the 10 mm crimp
ledge and the 5 mm crimp-to-palm difference.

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
| R11 | Heights. The frame and the hands and table designs kept the grip deck at Z 18.8, the crimp top at 28.8 and the palm crest at 33.8. The sled and grips design raises the deck and crimp by 2.0 mm. | Deck 20.8, crimp top 30.8, palm crest 35.8 (`palm_actual_max_z_mm`). The whole upper palm profile moves up 2.0 mm with its apex (virtual apex 41.457, wall flat ends Z 31.8, rear face flat top Z 17.758); crest radius 4, wrist radius 6, 45 degrees and the crest's place at Y 115.787 stay. Frame print height 35.8. Any cut box that stops at Z 35 must reach Z 45. The 0.08 mm crest layers move to Z 33.4 to 35.8. | The 2 mm is what closes K-17 and K-18 and gives the lock its roots. Moving the profile up as one piece is what the palm code does when that one parameter changes, and it changes the approved palm shape least. Not built: the palm on a 35.8 crest was not modelled by any designer. |
| R12 | Guide lip. The frame design relied on a flat lip underside at Z 9.9. | The 45 degree lip: `guide_lip_bottom_z_mm` 7.4 with its new meaning, the `frame()` lip line of `sled_grips_judge.md` section 2.4 (g), and `seam_mouth()` rebuilt from the channel polygon in its section 5. | K-13. The seam design's mouth easing follows the channel section; the frame judge said to give it the new polygon. The up-and-down play of a half on the sled becomes 0.966 mm (v18 0.90), still under the 1.1 mm a snap ridge needs to cam out. |
| R13 | Crimp bar. Both the hands and table design and the sled and grips design wrote `crimp_bar()` and the grip body. | The sled and grips versions (`cartridge()` and `crimp_bar()` in its section 2.4 (e)): 88 mm wide, end undersides rising from (X 39.5, Z 20.5) to (X 44, Z 25.0), bar square at the deck. | They are the ones built with the new lock and the raised deck. Width, end radii and the place of the finger face are as hands and table set them, so its ticks stay true. |
| R14 | Stop face and contact. Hands and table: flat Z 11.2 to 18.0, 360.7 mm2. | Flat Z 11.6 to 17.8 with a 0.4 mm relief below and a 3.0 mm x 45 degree chamfer above. Contact about 324 mm2 with the two strip recesses (483.9 mm2 on a plain wall). The stop check asks for at least 300 mm2. | The chamfer is the K-35 residual measure. 1000 N on 324 mm2 is 3.1 MPa. |
| R15 | Sled rails at the stop. An early sled build ran the rails to 55.0 with the rib. | Rib to 55.0 (flush), rails to 54.0. | Rail ends at 55.0 would rest on the stop strips and hold the parked sled off the wall (park clearance 1.287, under the 1.5 minimum). The palm wall stays rigid for X -16 to 16 up to Z 17.6, the height of the taller rib end. |
| R16 | Hook at the win stop. Hands and table: "the tail hook sees nothing new at the stop". | It is a load case of its own: the stop couple is 11.1 to 13.6 times the pull (N mm per N) against 8.7 to 11.2 in play. Lip root up to 18.1 MPa at setting 75 with the other hand off and no friction on the stop face (target 17, met there up to 940 N). | The stop face's middle is at Z 14.7 and the teeth at Z 17.1 on the raised grip. Test 15 looks at the lips. |
| R17 | Fifth-seat scan range. Hands and table: no flat seat between hold 65.25 and 86. | The check scans hold 65.5 to 80. | With the sled centred the nose is on the wall at hold 79.787. Past about hold 83 the grip can lie flat and unlocked, but only on the fitting path with the sled pushed to the other end. |
| R18 | Guide wall under the new lip. | Built as designed. | A 45 degree lip turns sled uplift into an outward push: 259 N per wall over 110 mm, with both players pulling 15 degrees above level at 1000 N (the sled and grips judge's figure). The lead checked the wall by hand: it is 10.63 mm thick (X 46.369 to 57), and 259 N acting 5 mm above its root gives 259 x 5 / (110 x 10.63^2 / 6) = 0.6 MPa across layers, against a target of 9. |
| R19 | The number scan (K-56) against the area functions. Section 5 fails the build on a typed number in a geometry function; the three area files' functions are full of them (corner radii, ear positions, `box(-40.7725, 40.7725, -4, 4, 10.8, 18.8)`, tick positions). | The builder pastes the area functions as written. Any number in them that already exists in `P`, or is derived from one, is read from `P` (the builder does this while merging). Every other typed number goes on a baseline list recorded at the first v19 build, and the scan fails the build only on a typed number that is not on that list. | Naming about a hundred detail numbers before the first build is work with no check behind it, and renaming is where merge errors come from. The baseline keeps the scan's purpose: no new second source of truth after v19. |
| R20 | A seam fix made after the judged design. On 2026-12-05 the card "Investigate Claude Session F9684C Status" strengthened the hooks on a copy of the judged frame build (`v19/fix/` on that card's branch, commit `d711e97`): `seam_key_out_x_mm` 70.95 to 80.95, `seam_key_neck_w_mm` 12.0 to 14.0, neck and head each 7.0 to 8.0 long, and 3 mm fillets in the inside corners where the brace root and the thumb wall meet the frame side. | The builder takes the fix's values. What follows from them: boss outer face X 83.4 (derived), hook tip at Y 16, half A 149 mm deep on the bed, 20.2 mm of wall beside the socket (was 7.131), boss keep-out X 47 to 83.4, and the seam-zone solid box of section 2 runs to X 83.4. Its thumb wall change (inner end at X 45) is already R2. Wherever sections 1, 2 and 8 give the judged hook's numbers, these replace them. | It answers the one frame case this plan left over its target, the hand-held pull (section 2). That card reports the weakest section at 14.0 MPa, against 19.2 before, at 1380 N on the 33.8 crest. Scaled by the lead to the 35.8 crest that is about 15.8 MPa (calculated, linear), under the 17 target. The figures are that card's own; this panel and the critic did not review them. The click force, the snap arm figures and tests 1 and 2 were worked out for the judged hook and were not redone. |

## 8. Cross-area interfaces

### 8.1 Values every area must match

| interface | value | set by | must match |
|---|---|---|---|
| Sled length | 110.0 mm (at most 110.287); nothing on the bare sled past its end faces | sled_grips | frame_seam (park clearance) |
| Channel end and park clearance | `stop_inner_y_mm` 111.787; parked bare sled 1.787 mm clear of the seam in CAD, 1.19 typical as printed (1.49 with the sled's bottom end edges relieved) | frame_seam | sled_grips, hands_table |
| Win travel per player | 29.787 / 24.787 / 19.787 / 14.787 mm at reach 90 / 85 / 80 / 75 | hands_table (stop nose) | sled_grips (lock checked at these stops), docs_checks |
| Sled left in the losing half at a win | 25.213 / 30.213 / 35.213 / 40.213 mm | hands_table | frame_seam (only needed if the catch is ruled out) |
| Seam boss | inner face X +/-47.000, outer X +/-73.4, top Z 19.0; keep-out X 47 to 73.4, Y -18 to 28 each side | frame_seam | hands_table (pockets, bar, chamfers), sled_grips (any lip support) |
| Crimp bar | 88 mm wide (X +/-44), end undersides rising at 45 degrees from (X 39.5, Z 20.5) to (X 44, Z 25.0); clears the bosses by 3.0 mm in X and 6.0 mm above their tops, and the guide wall tops by 7.27 mm (calculated) | hands_table (width, ends), sled_grips (built) | frame_seam |
| Grip base and stop nose | base local Y -45 to +32 (77 long), solid from local 8 to 32, Z 11.2 to 20.8; stop face flat Z 11.6 to 17.8, 3.0 mm chamfer above; contact about 324 mm2 with the strip recesses | hands_table, sled_grips | docs_checks (at least 300 mm2) |
| Grip drop-in | a 77 mm grip needs 78 mm: the other grip at 90 (8.574 mm room) or 85 (3.574), or off; at 80 it collides (measured twice) | hands_table, sled_grips | docs_checks, the instructions |
| Grip and palm heights | grip bed face Z 11.2, grip deck Z 20.8, crimp top Z 30.8, palm crest Z 35.8 (5.0 difference), crimp ledge 10.0 | sled_grips | frame_seam (print height 35.8), hands_table (palm profile, R11) |
| Guide lip and sled flange | lip underside 45 degrees from (X 46.369, Z 7.4) to (X 41.2725, Z 12.4965); flange edge X 45.869 up to Z 7.334, then a 45 degree bevel to X 42.0 at Z 11.2; 0.50 mm per side, 0.40 mm square to the sloped faces (0.566 of lift); no lip support | sled_grips | frame_seam (`frame()` lip line, `seam_mouth()` polygon, R12) |
| Palm wall at the stop | rigid and flat for X -16 to 16 up to Z 17.6 (rib end) and Z 5.4 to 11.2 over the full width (sled end); strips at X 16 to 30 each side, Z 12.2 to 17.2 | hands_table | sled_grips (rails end at 54.0) |
| Reach settings | 90 / 85 / 80 / 75 at hold centres 50 / 55 / 60 / 65; the grip seats flat at these four only (nowhere from 65.5 to 80); ticks at Y 43 / 48 / 53 / 58 | sled_grips (rack), hands_table (marks) | docs_checks |
| Sled rib, rails and centre mark | rib end 55.0, flush with the sled end; rails end 54.0; centre mark X -40.27 to 40.27, 1.2 wide, Z 18.8 to 19.2; centre bridge top Z 18.8, level with the start pointers | hands_table, sled_grips | frame_seam |
| Slicer | 0.2 mm layers everywhere; frames: no slicer brim, 4 perimeters, 5 top and bottom layers, three solid boxes per half (section 2), 0.08 mm variable layers only over Z 33.4 to 35.8; sled and grips: solid, supports off, bridges slow with full fan, first-layer compensation at most 0.1 mm | all areas | the print notes |

### 8.2 Checks and text that follow from the interfaces

`checks.json` gains the seam rows the frame design names (`seam_free_play_measured`,
`frame_clear_of_the_lower_channel_at_the_seam`, `seam_snap_blocks_vertical_separation_without_sled`), the 25.0 mm
gap above the deck at all eight stops with at least 300 mm2 of stop contact, the travel table, the fifth-seat
scan, and the rows of `panel/docs_checks_design.md`. `v18/DESIGN_DECISIONS.md` describes the tapered teeth and
their 6.6 MPa rating: v19's copy is rewritten from this plan.

### 8.3 Hand steps for the whole device

One sequence, joined from the frame design (its section 2.6) and the sled and grips design (its section 2.6,
steps A to E). The instructions in `model.json` are written from this list (K-49). "Nose" is a grip's solid
end, toward its own palm wall; "tail" is its slotted end, toward the centre.

**The fitting rule.** A grip goes on or comes off only while the other grip is at 90 or 85, or is off. The nose
makes the grip 77 mm long; the sled can only make room for it by moving toward the other end, and the other
grip's nose limits that.

**Once, after printing** (if pads and strips are used: decision 3). Stick the pads into the three pockets under
each half and two strips into the recesses in each palm wall.

**Assemble.**

1. Lay half B on the table. Slide the bare sled into its channel from the seam end, rails up, bevelled edges
   under the guide lips, until it stops on B's palm wall. Its near end is then 1.787 mm inside half B. (The sled
   is the same both ways round.)
2. Hold half A level above half B with its two hooks over the two sockets and lower it straight down. It drops
   freely until 2.7 mm above seated.
3. Press down on half A's two seam bosses, one hand on each, until both sides click (22 to 26 N in total,
   calculated).
4. First grip. The sled is still parked in half B, so the open end is A's. Hold grip A bar up, tail toward the
   centre, nose 5 to 8 mm higher than the tail. Lower it between the sled end and A's palm wall until the tail's
   bottom edge is level with the sled deck. Push it toward the centre, nose still up: the rib and the two rails
   enter the three slots. Slide to about setting 90 or 85 and lower the nose: three teeth drop into three
   notches and the base lies flat.
5. Second grip. Push the sled toward A until grip A's nose stops on A's wall. Fit grip B the same way at B's
   end (8.574 mm of room with A at 90, 3.574 at 85).
6. Slide the sled to the centre (centre mark between the start pointers) and set each grip (next list).

**Change a setting** (either grip, any time).

1. Hands off both bars.
2. Lift the nose 5 to 8 mm, gently, until the hook stops it. Do not lever past the stop: the nose is a 15 to 1
   lever on the four hook lips, and about 30 N at the nose end already loads them to their target (calculated).
3. Slide the grip until the bar's finger face is at the setting tick on the guide wall (one pit = 90, four
   pits = 75; true with the sled centred).
4. Lower the nose. Push the bar toward the palm wall until it stops (up to 0.75 mm).
5. Check: the base lies flat, and a firm pull on the bar toward the palm wall does not move the grip.

A longer reach can also be set without lifting: pushed toward the centre the grip clicks over, 5 mm a click.
Because a nudge can do the same, **players check both ticks before each round** (decision 4).

**Remove a grip.** Other grip at 90 or 85, or off. Push the sled toward the other end until it stops. Lift the
nose 5 to 8 mm and slide the grip toward its own palm wall until the tail has left the rails. Lift it out.

**Take apart.**

1. Remove the grip at the end where the sled will park. The other grip may stay on.
2. Push the sled fully to that end. It stops on the palm wall, 1.787 mm clear of the seam. That half is now
   "the half that holds the sled".
3. Slide the frame until the half that holds the sled hangs over the table edge as far as the seam. The empty
   half stays flat on the table and carries the frame.
4. At each side of the seam put the fingertips under the seam boss of the half that holds the sled and the thumb
   on top of the empty half's boss (if the empty half is B, press behind the socket, 15 to 28 mm from the seam;
   if it is A, anywhere on its boss top). Squeeze both hands: each side unclicks at 11 to 13 N (calculated).
5. Lift the half that holds the sled straight up 19 mm, level, with the sled and the kept grip in it. If that
   half is B, its ridges rub along the hooks for about 14 mm (about 4 N). Lift this half and not the empty one:
   the kept grip reaches 25 to 40 mm over the empty half and rises with the sled.
6. Slide the sled out.

(The frame judge's version had the whole frame held in the air, which leaves the empty half held by nothing once
the ridges unclick. The table-edge version above is the lead's; it has not been tried by hand: test 10.)

**What holds the halves together:** in play, the two pads in compression and both palms; carried or with a grip
off, the two snap ridges (22 to 26 N to release against 4.2 N hanging); at a win stop, the ridges and at least
25.2 mm of sled across the seam.

**Rules for the instructions:** nothing goes into the channel between a grip and its palm wall (K-35 residual);
brace the palm in the arched posture (K-37); play on a table that does not slide, or on a mat (K-39); keep the
device out of a hot car and off a sunny sill, since PETG softens at 68 to 71 C (K-33); keep the forearm on the
table and the palm on its block, and never pull upward with the hand off the block, because a grip can then lift
out and come off in the hand (K-21); a white line at a notch floor, a tooth root or a hook lip means that part
is finished: the sled and the grips are replaceable parts, reprint them (K-20).

## 9. Changed approved features

The owner's instruction of 2026-12-04 ("fix everything"): where a fix changes an approved feature, the fix is
the default and the feature changes only as far as the fix needs.

| feature | old (v18) | new (v19) | why | cluster |
|---|---|---|---|---|
| Height of the crimp and the palm above the table | grip deck Z 18.8, crimp top Z 28.8, palm crest Z 33.8; frame 33.8 tall | grip deck Z 20.8, crimp top Z 30.8, palm crest Z 35.8; frame 35.8 tall. The 10 mm crimp ledge, the 5 mm crimp-to-palm difference and the 45 degree palm slope are kept; both hands sit 2 mm higher | The 2 mm gives the grip legs, the rib and rail heads and the lock their sections: grip body 13.2 to 16.3 MPa (v18 23 to 28), sled at a notch 14.6 to 16.7 (v18 21.5 to 28.4) | K-17, K-18, K-11, K-12, K-14 |
| The grip lock holds one way | square teeth held a seated grip both ways along the sled | the buttress rack holds against the pull only. Pushed toward the centre a grip clicks over the notches, 5 mm a click, until its tail meets the centre bridge just inside setting 90. A grip left between settings seats itself under the pull at the next setting toward its palm wall | The sloped backs are what make tooth and land thick at their roots inside the 5 mm pitch: 5.5 and 6.3 MPa instead of 67 to 100 and 21 to 32. See decision 4 | K-11, K-12 |
| Fitting a grip | a grip dropped in at any time | a grip goes on or off only while the other grip is at 90 or 85, or off | the 25 mm stop nose makes the grip 77 mm long | K-35 |
| Palm shape | crest radius 2 at Y 113.787; wrist edge radius 2; planar slope 24.34 mm | crest radius 4 at Y 115.787; wrist edge radius 6; planar slope 17.86 mm. 45 degrees and the 30 mm nominal slope kept; the crest stays 5 mm above the crimp (now Z 35.8, row 1) | The arched brace meets the crest at 38 degrees and the wrist edge at 54. Radius 4 widens the crest band to about 8 mm at 2 mm of palm indentation, against 2 to 3 mm. Keeping the crest height is what moves the slope out 2.0 mm | K-37, K-42 |
| Crimp width | 78 mm, square ends | 88 mm, plan corners radius 3, top end edges radius 2, 45 degree end undersides | Four fingers of a large hand; round ends for the little finger | K-40 |
| Thumb faces (place kept, Y 133) | flat X 58 to 115.5, Z 1.5 to 12.5; edges radius 1.5; rounded bottom edge | flat X 58 to 114 on the wing, Z 0 to 11 (the palm block's rear face is in the same plane from X 45, so the hands and table design measured 51 to 114); edges radius 3; square bottom edge. Because the crimp and palm rise 2.0 mm (row 1) while the face's flat top drops from Z 12.5 to 11.0, the face sits 3.5 mm lower relative to the hand than in v18 | The rounded bottom printed its second layer over air and left the thumb tips with 80 percent of their bed contact; rounder top edges are the cheap fix the verification allows. The place does not move. One review already called the face low: test 16 (thumb landing) decides whether it must be raised | K-09, K-05, K-36, K-44 |
| Win stroke (approved behaviour) | per player 54.787 / 49.787 / 44.787 / 39.787 mm | 29.787 / 24.787 / 19.787 / 14.787 mm | The stop nose (section 10, decision 1) | K-35 |
| Thumb wing height near the root | 14 mm | 18 mm from X 55 to 73, in front of the wall; the thumb face stays 14 mm | Wing root under a hard lean | K-48 |

Unchanged: the 10 mm crimp ledge, the 5 mm crimp-to-palm height difference, the place of the thumb faces, the
four reach settings, two frame halves, the sled and grips as separate drop-in parts.

## 10. Needs the user's decision

Only real either-or choices. The builder builds the default unless the owner says otherwise.

**1. Finger protection or stroke (K-35).** The reach setting fixes the gap between the bar and the palm wall at
the start. Every millimetre left open at the stop is a millimetre of win travel lost: the geometry cannot give
both.

- **Default: the 25 mm stop nose is built.** Nothing can be crushed between the bar and the palm wall. Two
  players on the same setting share 59.6 / 49.6 / 39.6 / 29.6 mm of stroke (v18: 109.6 / 99.6 / 89.6 / 79.6).
  That is under the 40 mm the owner once rejected as too short, at the 80 and 75 settings. Grips go on and off
  only with the other grip at 90 or 85.
  - At reach 75 one player's win travel is 14.787 mm. That is 0.21 mm under the 15 mm the project brief gives
    as the least travel for the loser's fingers to let go, and first contact with the soft strips comes at
    about 14.3 mm.
  - 25 mm clears a finger and most thumbs. The largest thumbs (26 mm joint breadth) need
    `stop_nose_length_mm = 26`: 1 mm less win travel per player at every setting (reach 75: 13.787 mm).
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

**4. One-way lock or two-way lock (K-11, K-12).**

- **Default: the one-way buttress rack.** It is the only lock found that meets the strength target inside the
  5 mm pitch by the panel's formula (5.5 to 8.7 MPa on one tooth at 1000 N; target 9). With friction 0.25 on
  the tooth faces it meets the target only while the three teeth share the pull (7.6 / 8.8 MPa); one tooth
  alone then reads 11.3 / 13.2 MPa, met up to 790 / 680 N. The price: a grip is not held against a push
  toward the centre. A nudge can lengthen a reach by a click, and at the end of a hard round a grip nobody is
  holding can click inward when the sled stops. Neither can pass setting 90. The rule that goes with it: check
  both ticks before each round.
- Otherwise: a two-way square rack (the robust-prototype design's). A seated grip stays put both ways, but one
  tooth alone at 1000 N reads 13.6 MPa: the target is then met only up to about 660 N on one tooth. Friction
  adds more to these thinner roots (about 7 to 8 MPa, against 4 to 4.5 on the buttress roots).

**5. Vertical or hooked tooth faces, for a pull angled upward (K-21).**

- **Default: vertical faces.** K-11 and K-12 are met as decision 4 states. A pull more than 11 to 14 degrees
  above level (18 to 21 with friction) can start to lift a grip out. Only an arm pull with the hand off the
  palm block reaches that angle (verified); a braced squeeze does not. What happens next depends on the sled:
  - sled within 20.2 mm of the centre: the grip slides until its nose is on the palm wall, with the bar still
    25 mm from the wall and 20 mm of tail on the rails;
  - sled more than 20.2 mm toward the other player (possible only with the other grip at 90 or 85, whose win
    travel is 29.787 / 24.787 mm): the tail leaves the rib and rails first and **the grip comes off in the
    hand**. The sled can pass 20.2 mm during the release itself, since the other player's pull is then
    unopposed (reasoning, not calculated). Nothing is crushed: the other player's nose still stops the sled.
  No geometry was found that holds a lifted grip on the rails without also blocking fitting and removal, which
  are the same motion. The guard is the rule (forearm on the table, palm on the block). Test 14 measures the
  real angle and where the grip ends up.
- Otherwise: about 10 degrees of hook on the tooth faces. The angle rises by about 5 to 6 degrees, but the teeth
  then also hold the grip down, which adds about 8 MPa at the roots: one tooth alone reads 13.5 and 14.3 MPa,
  and a setting is harder to change.

**If the pull test breaks a tooth or a land below 1000 N** there is no more section to find inside a 5 mm pitch.
The next step would be a 10 mm pitch with a second pair of grips whose crimp sits 5 mm further out. That changes
"two grips" and is the owner's to open; it is not designed here.

## 11. First print tests

In order, cheapest first. Coupons come before any full part.

Each test names where its full method, pass figures and what-to-change are written (FS = `frame_seam_judge.md`
section 8, SG = `sled_grips_judge.md` section 8, HT = `hands_table_design.md` section 12).

**Coupons and small parts, before any frame half.**

1. **Seam coupon** (FS 1; K-01, K-03). One side of the seam, both halves' pieces. The arm moves; the pieces drop
   together to within 2.7 mm and click home at 11 to 13 N; pull-apart slack 0.2 to 0.4 mm; 50 clicks without
   whitening at the arm root.
2. **Fit ladder** (FS 2), only if test 1 is tight or sloppy: two more half B coupons, tight and loose.
3. **Palm coupon** (HT 1; K-37). A 40 mm slice of the palm block with 0.08 mm crest layers. Brace the heel on it
   in the arched posture as hard as a full pull, at the reach 90 and 75 hand positions. Pass: no pain at the
   crest or wrist edge, no slip. Build it with the crest at Z 35.8 (R11).
4. **The lock fits** (SG 1; K-10, K-15, K-23). Print the sled and one grip. Three straight tooth strips across
   each slot, no hanging loops. At each setting the base lies flat and the grip has 0.15 to 0.75 mm of play.
   Measure the tooth tips from the grip's bed face (5.4 mm in CAD): what is missing is bridge sag.
5. **Changing a setting** (SG 2; K-22). Nose up 5 to 8 mm, slide through all four settings both ways, drop in
   flat each time. Tail lift 0.4 to 0.9 mm before the lips catch. Then, once, at one setting: lift the nose end
   against the hook stop through a scale to 30 N and look at the four lips for whitening. The nose is a 15 to 1
   lever on the lips; about 26 to 36 N puts their roots at the 17 MPa target and 52 to 72 N at their strength
   (the critic's calculation from the judge's lip row). If 30 N marks them, stop and report before any
   frame print: the lips then need more root.
6. **The one-way lock** (SG 3; decision 4). It holds against a hand pull at each setting and clicks toward the
   centre. Slide the sled fast and stop it dead ten times each way with the grip loose: count the clicks the
   grip makes on its own. This is the evidence for decision 4.
7. **No fifth seat** (SG 4, HT 6; K-27, K-41). The grip lies flat nowhere past setting 75 while its tail is on
   the rails.

7a. **Lock pull without a frame** (added after the critic pass; K-11, K-12, K-17, K-18). Print the second grip.
   Sled and both grips alone, flat on a table: one bar anchored, the other pulled level through a scale at 250,
   500, 750 and 1000 N, ten seconds each, with both grips at 90 and then both at 75. After each step look at the
   tooth roots, the land roots and the notch sections. Pass: no crack, no white line, each grip still drops in
   flat. If a root breaks below 1000 N: stop, report the pull and which root, and print no frame half until the
   owner has seen the note at the end of section 10. This is the lock's first real load, and it needs no frame.

**Full frame halves.**

8. **Flatness before the ears are peeled** (FS 3; K-05). Feeler under a straightedge at each boss and thumb tip.
   At the bosses: up to 0.15 mm assemble as is; 0.15 to 0.3 mm expect to press the seam flat; over 0.3 mm reprint
   hotter or out of the draught, or raise `seam_fit_shoulder_mm` by 0.1.
9. **On a flat table** (FS 4, SG 5, HT 10; K-02, K-04, K-13). Step between the floors at the seam 0.2 mm or
   less. The bare sled slides freely under the 45 degree lips, lifts 0.1 to 0.6 mm, crosses the seam, and parks
   at either end visibly inside the seam line, resting on rigid wall and not on the strips.
10. **Fitting and opening** (SG 6, HT 7; K-32, K-49). Fit the second grip with the first at 90, then at 85;
    confirm it cannot be done at 80. Open the frame with one grip left on, once at reach 90 and once at 75. Each
    goes as section 8.3 says, with no forcing.
11. **Carried** (FS 5; K-03, K-08). Assembled, sled parked and then centred, pick the frame up by one palm end:
    note the droop (about 1 degree) and whether either side unclicks.
12. **Bar ends and marks** (HT 8, HT 9; K-40, K-41). Run 90 / 90 and 75 / 75 through the full travel: no touch on
    the guide wall tops or pointers. Ticks and pits readable at arm's length.
13. **The gap at the stop** (SG 9, HT 3; K-35). A 25 mm block passes between the bar and the palm wall at each
    stop. Then lay a soft 12 mm rod (foam or rolled cloth, not a finger) over the nose end's top edge and close
    the stop by hand: does the chamfer push it out or nip it? If it nips, the rule is the only guard there.

**Under load, in this order.**

14. **Pull test** (SG 7; K-11, K-12, K-14, K-17, K-18, K-21). Frame closed on a table, one bar anchored, the
    other pulled level through a scale: 250, 500, 750, 1000 N, ten seconds each, at setting 90 and at 75. After
    each step look at the tooth roots and land roots. Pass: no crack, no white line, the grip still drops in
    flat. (Test 7a has already loaded the lock alone; this repeats it in the frame.) Then pull 15 to 20 degrees
    above level up to 500 N and note the angle at which the nose lifts (decision 5). Then the off-centre case:
    anchored grip at 90, sled held 25 mm toward it, the other grip pulled 15 to 20 degrees above level, building
    up to 500 N. Note where that grip ends up: nose on the wall, or off the rails. Keep hands and face out of
    its line. If a root breaks below 1000 N: stop and report the pull and which root.
15. **Twenty hard wins** (SG 8, HT 4; K-35, K-45, R16). One player lets go at full pull. After every five: both
    grips still on their settings, stop face, strips and the four hook lips unmarked. Repeat with the strips
    peeled off if decision 3 is open.
16. **Thumb landing** (HT 2; K-36). Mark where thumbs land over 10 hard pulls each. If they never reach the
    face, moving it forward becomes design work.
17. **Table slide** (HT 5; K-39). 10 full pulls each side on the usual table. Pass: under 2 mm of creep per
    round; otherwise the mat.
18. **Hand-held pull**, last (FS 6; K-06, K-07). Two people pull with the device off the table and the palms on
    the crests, building up over several rounds; look for whitening at the hook necks and beside the sockets.
    This is the one frame case over its target (section 2).

## 12. Every cluster: where the plan handles it

"Yes" = the fix is in the design. "Partly" = the fix is in, but a print or hand test must confirm it, or a
stated part is left. No confirmed critical cluster is left without a fix. One confirmed major cluster, K-21, is
left open in one case (its row).

| cluster | severity | what it is | handled | where and how |
|---|---|---|---|---|
| K-01 | critical | seam teeth with 0.09 to 0.10 mm of flank clearance, butt faces coincident | yes | section 2: hook with a gap per face, contact on two pads, bed chamfers |
| K-02 | critical | seam bosses 0.369 mm inside the channel | yes | section 2: boss face derived at the channel wall + 0.631 |
| K-03 | major | only the sled locks the halves vertically | yes | section 2: snap ridges hold at every sled position; R7 backs it up with 25.2 mm of sled at a win. Partly if decision 2 rules the arms out |
| K-04 | major | parked sled clears the seam by 0.287 mm | yes | section 2, R1: 1.787 mm, minimum 1.5 asserted |
| K-05 | major | warp and shrink at the seam | partly | section 2: ears, square wing bottoms, pads-only contact, 0.70 mm shoulder window; R4 moves the pad pockets. The lift is read on the print (test 8) |
| K-06 | minor | socket outer wall 3.8 mm | yes | section 2: the outer wall is no longer a load path |
| K-07 | minor | seam load in table play | yes | section 2: pads 3.2 MPa in compression; hooks sized for 1000 N of tension |
| K-08 | minor | seam shear and hinge when carried | partly | section 2: shear held to 0.45 mm; droop about 1.0 degree (v18 0.70), accepted for the print window; test 11 |
| K-09 | minor | rounded thumb wall bottoms overhang | yes | R2: square at the bed |
| K-10 | critical | grip teeth start in mid-air | yes | section 3: each tooth is a bridge between two legs |
| K-11 | critical | tooth roots 67 to 100 MPa across layers | yes, by the panel's formula | section 3: buttress teeth, 5.5 to 7.6 MPa on one tooth. With friction added, 11.3 on one tooth alone and 7.6 shared: stated in section 3, settled by tests 7a and 14, decision 4 |
| K-12 | critical | notch lands crack at 310 to 600 N | yes, by the panel's formula | section 3: buttress lands, 6.3 to 8.7 MPa. With friction added, 13.2 alone and 8.8 shared: as K-11 |
| K-13 | major | flat 5.1 mm guide lip overhang | yes | section 3, R12: 45 degree lip over a bevelled flange, no support |
| K-14 | major | tail hook is four first-layer wedges | yes | section 3: four lips on the inner legs, root 2.5 mm high, 11.6 to 14.9 MPa in play. One case over: 18.1 MPa at the win stop at setting 75 (R16), met up to 940 N |
| K-15 | major | seated grip rests on a tooth tip | yes | section 3: seat is the bed face on the deck; plays set and measured |
| K-16 | major | grip rocks 1.6 to 2.2 degrees under load | yes | section 3: 1.06 to 1.50 degrees; the lock is sized for the rocked state |
| K-17 | major (low end) | grip body shell 13 to 23 MPa on top | yes | section 3, R11: taller legs, 13.2 to 16.3 MPa |
| K-18 | major | sled notch section 21.5 to 28.4 MPa | yes | section 3, R11: taller heads, 14.6 to 16.7 MPa |
| K-19 | major (four of nine corners) | sharp corners at stressed sections | yes | section 3: 45 degree fills at the four loaded corners; seam corners have plan radii (section 2); wing root raised (section 4) |
| K-20 | minor | fatigue estimate | partly | no requirement beyond the 17 / 9 targets (verified); lock roots 5.1 to 5.8 MPa shared; body and sled run at 13 to 16.7 MPa at a full 1000 N |
| K-21 | major | an upward-angled pull lifts the grip | partly, and left open in one case | section 3: the angle is not raised. With the sled within 20.2 mm of the centre the stop nose bounds the result (bar stays 25 mm from the wall). With the sled further toward the other player (other grip at 90 or 85) the grip comes off in the hand. Only an arm pull with the hand off the palm block reaches the angle. Guarded by a rule (forearm on the table, palm on the block), not by geometry; decision 5; test 14 measures the angle and the off-centre case |
| K-22 | major | no tilt angle clears rib and rails as printed | yes | section 3: tilt window 3.1 to 7.0 degrees in CAD, at least 0.6 degrees wide in the worst print case; test 5 |
| K-23 | major | tooth-in-notch clearance closes as printed | yes | section 3: 0.75 mm of play in CAD; if it closes the teeth ride high and do not jam; test 4 gives the adjustment |
| K-24 | major | grip grooves need 0.40 mm per side | yes | section 3: 0.40 mm per side on rail and rib heads |
| K-25 | major | no first-layer relief on mating edges | yes | sections 2 and 3: 0.8 mm at the seam, 0.4 mm on every sled and grip fit edge |
| K-26 | minor | 36 degree rail flanks | yes | section 3: 45 degrees |
| K-27 | minor | no stop past the 65 setting | yes | section 3: the nose reaches the wall at hold 79.787 with 20 mm of tail on the rails |
| K-28 | minor | slot under the bridge edge | yes | section 3: tail recesses deleted |
| K-29 | minor | slivers and crevices | yes | section 3: by construction (overlaps of 0.2 to 0.4 mm); thumb wall crevice closed (R2). No slicer preview was run |
| K-30 | minor | centre mark too small to print | yes | section 3: 1.2 wide, 0.4 high |
| K-31 | minor | heights off the layer grid | yes | section 3: every flat height on the 0.2 mm grid |
| K-32 | minor | fiddly grip drop-in | yes | section 8.3: tail rests on the sled end, head ends chamfered, path swept; test 10 |
| K-33 | minor | creep and heat | partly | sections at or under half strength at 1000 N, nothing loaded at rest; heat is a rule in the instructions |
| K-34 | minor | drop and impact | partly | teeth and lips are inside the slots; a grip can still slide off if the frame tumbles |
| K-35 | critical | pocket between crimp and palm wall closes to 0 mm | yes, with a stated residual | section 4: 25 mm stop nose, measured at all eight stops. Residual below the deck reduced by the nose chamfer (R14), guarded by a rule, test 13. Decision 1 |
| K-36 | minor | thumb rest behind the thumb pad | partly | section 4: place kept (verified downgrade), rounder edges; test 16 |
| K-37 | major | palm crest and wrist edge | partly | section 4: crest radius 4, wrist radius 6, arched posture; test 3 (palm coupon) before any frame print |
| K-38 | minor | reach limits by hand size | yes | no change (verified downgrade); a setting guide in the instructions |
| K-39 | major | device slides on the table | partly | section 4: pad pockets; decision 3; a mat as fallback; test 17 |
| K-40 | major | 78 mm bar with square ends | yes | section 4, R13: 88 mm, rounded ends |
| K-41 | major | no setting marks; weak fifth seat | yes | section 4: ticks and pits; no flat seat from hold 65.5 to 80 (R17); test 7 |
| K-42 | minor | stair-stepped crests | yes | section 4: radius 4 and 0.08 mm layers over the crest |
| K-43 | minor | start line hard to line up | partly | section 4: full-width centre mark and seam pointers; starting at the centre stays a rule |
| K-44 | minor | unrounded edges under the hands | yes | section 4: chamfers and radii; R3 |
| K-45 | minor | harsh win stop | yes | section 4: two soft strips per wall (decision 3); 324 mm2 of rigid contact; test 15 |
| K-46 | minor | square seam edges | yes | section 2 (seam outline chamfers), section 4 (boss ramps), R3 |
| K-47 | minor | V notch above the stop contact | yes | section 4: the bar no longer reaches the wall |
| K-48 | minor | thumb wing root under a hard lean | yes | section 4: root 18 mm tall; 17 to 24 MPa at the 300 N misuse load only |
| K-49 | major | assembly and opening instructions cannot be followed | yes | section 8.3 is the one sequence (the take-apart steps were rewritten after the critic pass: the empty half stays on the table); section 5: each step backed by a path check; test 10 tries it by hand |
| K-50 | major | interference rows cannot see a clearance | yes | section 5: minimum-distance rows per interface |
| K-51 | major | checks that cannot fail | yes | section 5: no typed results; every value measured from the written STLs against a named minimum set close to the expected value. No planted faults: the owner's rule forbids them |
| K-52 | major | checks pass for the wrong reasons | yes | section 5: lock tested at each win stop; paths with grips on; seam by bisection |
| K-53 | minor | stale user-facing text | yes | section 5: all text generated from parameters and measurements |
| K-54 | minor | tail hook engagement is arithmetic | yes | section 5: hook measured from the meshes |
| K-55 | minor | tilted sweeps are not motion envelopes | yes | section 5: sampled slides with a distance bound |
| K-56 | minor | two sources of truth in build.py | yes | section 5: one parameter table; a scan as a build step |
| K-57 | minor | stale STLs in the print folders | yes | section 5: the build writes into emptied folders |
| K-58 | minor | check names for parts that are gone | yes | section 5: renamed; dead code deleted |
| K-59 | minor | needle triangles in the meshes | yes | section 5: the tail recesses that made them are gone (K-28); vertex merge before export |
| K-60 | minor | independent verifier not part of the build | yes | section 5: it is the last build step |

Counts: 60 clusters. Handled 50; partly 10 (K-05, K-08, K-20, K-21, K-33, K-34, K-36, K-37, K-39, K-43). K-03
drops to partly only if the snap arms are ruled out. Of the partly handled, four are major: K-05, K-21, K-37 and
K-39. K-05, K-37 and K-39 each have their fix built in and a named print or hand test. **K-21 is the one
confirmed major cluster without a geometric fix**: its harm is bounded in one case and guarded only by a rule
in the other (decision 5, section 14). All six critical clusters are handled; three of them carry a stated
limit (K-11 and K-12 with friction on one tooth alone; K-35 below the deck).

## 13. Not checked

- Nothing was sliced, printed or pulled. Every as-printed figure is calculated from the verified deviation band
  (wall growth 0.05 to 0.15 mm per face, first-layer foot up to 0.15 mm).
- The area designs were each built on their own copy of v18. **They were built together once, as a preview, on
  2026-12-05** (`panel/preview_build/`): the fixed seam build (R20) merged with the hands and table build, the
  crest at 35.8 (R11), the 45 degree lip and `seam_mouth()` polygon (R12), the hands and table `seam_boss()`
  (R9), and the sled and grips judge's sled and grip. Result, read once: each part is one solid, and no part
  overlaps another (0.000 mm3) with the sled at the centre and at the reach 90 win stop, grips at 90 and 75.
  That is all it shows. The build's own checks (`main()`), the seam play rows, the lowering path, clearances
  and the print copies with ears were not run on it. The builder's first full build is still that test.
- The sled and grips judge built its sled and grip against a stand-in frame with plain palm walls, and its
  functions ran in its own script, not inside a copy of `build.py`. `seam_mouth()` with the new channel polygon
  (R12), the palm on a 35.8 crest (R11) and the merged `seam_boss()` (R9) exist as code only in the preview
  build above.
- Stresses are hand formulas on sections measured from the meshes: no finite element run, no stress
  concentration factors.
- In the lock: friction on the tooth faces (0.25 assumed), how three teeth share the pull, and the sag of the
  bridged tooth tips and backs. The pull tests (7a and 14) are the only real check.
- The one-way lock under the jolt at the stop: one figure only (the sled must push with about 0.52 of the
  winner's pull to jump his grip). Test 6 and test 15 are the check.
- The crest-load figures in section 2 (19.1 and 21.6 MPa) are the lead's scaling of the frame judge's rows to
  the 35.8 crest, not a new section measurement.
- Warp, shrink, creep, wear and impact at the stop are not modelled.
- Hand comfort, thumb reach, table slide and stop harshness need hands: section 11.
- The documents and checks design is a specification; none of it is written as code.
- Lifting the nose hard against the hook stop: the 26 to 36 N figure is the critic's hand calculation from the
  judge's lever ratio and lip formula. Nothing tests it before test 5.
- The table-edge take-apart steps (section 8.3) are the lead's and have not been tried: test 10.
- The frame fill rule (4 perimeters, three solid boxes per half) is the lead's choice. It was not sliced, and
  no stress row was recalculated for it.
- The 2000 N proof load: no section was designed to it and no test goes above 1000 N (section 3).
- Where a lifted grip ends up when the sled is off centre (K-21) is calculated from lengths only; the motion
  during the release is reasoning. Test 14 is the check.
- The seven reviews were consolidated by finding ID. The critic sampled them and found two sub-items no cluster
  fix carried (both now in the rules of section 8.3); others may exist.

## 14. Critic pass

One fresh critic read this plan against `CONSOLIDATED.md`, the brief and the panel files, looking only for what
is missing or wrong. Its full text is `panel/critic.md`.

**Its verdict.** No confirmed critical cluster is left without a fix. One confirmed major cluster, K-21, is
partly unresolved, and the plan misstated what is left. Two claims were overstated: the lock's strength with
friction (K-11, K-12) and the take-apart steps (K-49).

**The twelve gaps and what was changed.**

| gap | what the critic found | what was changed |
|---|---|---|
| G1 (blocking) | The plan said a lifted grip always stops with its nose on the palm wall. With the sled more than 20.2 mm toward the other player it comes off in the hand. | Corrected in section 3, decision 5 and the K-21 row. New rule in section 8.3 (forearm on the table, palm on the block). Test 14 gains the off-centre case. **The outcome itself is not designed out.** |
| G2 | The lock was called "met" where the plan's own friction row misses; two judge rows and the 2000 N proof load were missing. | Friction caveat in section 1 and decision 4; outer-bound row, rail neck and hook lip figures, and a proof-load paragraph in section 3. |
| G3 | The lock was first loaded only after both frame halves were printed. | New test 7a: sled and two grips pulled alone, before any frame half. |
| G4 | The take-apart step left the empty half held by nothing. | Section 8.3 rewritten: the empty half stays on the table; thumb places and the ridge rub restored. Untried: test 10. |
| G5 | Decision 1 left out the 15 mm let-go travel and the largest thumbs. | Both added to decision 1, with the cost of a 26 mm nose. |
| G6 | Lifting the nose hard can overload the hook lips; no figure, no test. | Reason and the 30 N figure in section 8.3; a 30 N lift in test 5; listed in section 13. |
| G7 | The number scan would fail the build on the area files' own code. | R19: functions pasted as written, numbers already in `P` read from it, the rest on a recorded baseline. |
| G8 | One check rule planted faults, which the owner's rule forbids. | Removed from `docs_checks_design.md`. A measured value against a named minimum is the proof. |
| G9 | The frames had no fill rule outside the seam bosses. | Section 2: 4 perimeters, 5 top and bottom layers, three solid boxes per half. The lead's choice, not sliced. |
| G10 | The check spec left thresholds to invent and kept a stale instruction. | `docs_checks_design.md`: a threshold per path, three derived clearances named, the stale line replaced. |
| G11 | Two figures for one thumb face; the height change's effect on the thumb unstated. | Section 9: one figure (X 58 to 114) and the 3.5 mm relative drop; test 16 decides. |
| G12 | Two instruction lines from the reviews were missing. | Section 8.3: the white-line rule (reprint) and forearm on the table. |

**Still open after the pass.**

- **K-21 (major, confirmed in part).** A grip lifted out by an upward arm pull, with the sled more than 20.2 mm
  toward the other player, comes off in the hand. It needs the hand off the palm block and the other grip at 90
  or 85. Nothing is crushed. It is guarded by a rule, measured by test 14 and put to the owner as decision 5.
- **K-11 and K-12 (critical).** Fixed by the panel's formula. With friction on the tooth faces, one tooth alone
  misses the 9 MPa target (11.3 / 13.2 MPa). Tests 7a and 14 settle it; the note at the end of section 10 says
  what follows a break.
- **K-35 (critical).** Fixed above the deck. A fingertip below the deck at the nose end is guarded by a chamfer
  and a rule: test 13.
- The 2000 N proof load is not met on paper at three sections (section 3) and is not tested.

No second critic was run on the changes.
