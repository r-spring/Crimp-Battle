# hands_table design (v19), label hands_table_design

Status: complete. Every number marked "measured" was measured once on the build copy (section 9); "calculated"
numbers are hand arithmetic. Fitted to the frame_seam decision (`frame_seam_judge.md` sections 2 and 5): see
section 8, first row.

## 1. Concept

- K-35 (critical): each grip gets a **stop nose**: its base runs on 25 mm past the bar's terminal face at deck height
  (Z 11.2 to 18.8). The nose end is the win stop. Above the deck the bar stops 25.0 mm from the palm wall at all
  eight stops (ISO 13854 finger gap). Cost: 25 mm of win travel per player at every setting, and a grip goes on or
  off only with the other grip at 90 or 85 (or off). The four reach settings stay.
- K-37 (major): designed for the **arched brace** (palm pitch 38 to 54 degrees, which every hand reaches at every
  setting): crest radius 2 to 4, wrist edge radius 2 to 6. Crest top kept at Z 33.8 (5 mm above the crimp); 45
  degrees and the 30 mm nominal slope kept.
- K-40 (major): bar 78 to 88 mm, rounded ends, 45 degree end undersides.
- K-36 and K-38 (minor): thumb rests and reach settings stay where they are. Thumb walls get radius 3 top edges and
  square bottoms; the rest goes to the first-print tests.
- Minor and table items: setting ticks and pits, rib end 55 (no fifth seat), start pointers, 1 mm chamfers on the
  guide wall tops and boss inner edges, boss end ramps, palm side chamfers, a deck chamfer, raised wing roots, two
  soft strips at the stop, pad pockets under each half. The seam outline's own edges are frame_seam's.

## 2. Parameters

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| `stop_nose_length_mm` (new) | none | 25.0 | bar stops 25 mm from the palm wall above the deck | K-35, K-47, K-03 |
| `stop_nose_local_y_mm` (new, derived) | none (stop face = `hold_terminal_face_local_y_mm` 7.0) | 32.0 | the grip's stop face; `win_travel` uses it | K-35 |
| `win_travel(hp)` (`build.py:75-76`) | `palm_front_y_mm-(hp+hold_terminal_face_local_y_mm)` | `palm_front_y_mm-(hp+stop_nose_local_y_mm)`: 29.787 / 24.787 / 19.787 / 14.787 | win stop on the nose | K-35 |
| `travel_each_mm` (derived) | 54.787 | 29.787 (follows) | frame_seam's derived `backup_stop_clearance_mm` becomes 27.0 | K-35, K-04 |
| `stop_inner_y_mm` (`build.py:83`) | `sled/2+travel_each+0.5` = 110.287 | frame_seam's line, `= palm_front_y_mm` = 111.787 | bare sled parks on the palm wall, 1.787 clear of the seam; nothing extra from this design | K-04 |
| backup stop block (`build.py:112-115`) | Z 4.8 to 10 from `stop_inner_y_mm` | deleted (frame_seam) | as decided | K-04 |
| `palm_inner_crest_radius_mm` (`build.py:27`) | 2.0 | 4.0 | crest band for the arched brace at 38 degrees | K-37, K-42 |
| `palm_wrist_edge_radius_mm` (`build.py:27`) | 2.0 | 6.0 | no 2 mm edge under the heel at 54 degrees | K-37 |
| `crimp_width_mm` (`build.py:22`; typed -39, 39 at `build.py:200`) | 78.0 | 88.0, read by `crimp_bar()` | four fingers of a large hand | K-40 |
| `crimp_end_plan_radius_mm`, `crimp_end_top_radius_mm` (new) | none | 3.0, 2.0 | rounded bar ends | K-40, K-44 |
| `thumb_wall_edge_radius_mm` (`build.py:36`; typed 1.5 at `build.py:127`) | 1.5 | 3.0, and the wall line now reads it | rounder edges; frame_seam's thumb face check then gives X to 114, Z to 11 | K-36, K-44 |
| thumb wall (`build.py:127`) | `rounded_block(55,117,123,133,0,14,1.5,32)` | `rounded_block(45,thumb_outer_x,thumb_wall_front_y,thumb_wall_back_y,-6,thumb_wall_height,thumb_wall_edge_radius,32)` cut at Z 0 | square bottom, no crevice at the palm block | K-36, K-44, K-09, K-29 |
| brace clip (`build.py:130`) | `box(46,117,60,133,-1,20)` | `box(46,115.5,60,131.5,0,20)` | the wall's radius 3 corner survives | K-36, K-44 |
| brace and root (`build.py:129`, `:131`) | from Z 0, rounded bottoms | from Z -4, cut at Z 0; plus an 18 mm block X 55 to 73 | square at the bed; wing root 1.65 times the section modulus | K-48, K-09 |
| `rib_end_y_mm` (new; typed 54 at `build.py:176`) | 54.0 | 55.0 | removes the fifth seat at hold 75 | K-41 |
| `centre_mark_half_x_mm` (new; typed 18 at `build.py:180`) | 18.0 | 40.27 | start mark reaches the pointers | K-43 |
| `top_edge_chamfer_mm` (new) | 0 | 1.0 | guide wall top edges, boss inner top edges | K-44 |
| `boss_top_chamfer_mm` (new) | 0 | 0.6 | the other boss top edges off the seam outline (snap arm's outer edge at frame_seam's limit) | K-44, K-46 |
| `palm_side_chamfer_mm` (new) | 0 | 2.0 | palm block side edges | K-44 |
| `deck_chamfer_mm` (new) | 0 | 0.8 | grip deck perimeter | K-44 |
| `stop_strip_x_mm` (new) | none | [16.0, 30.0] | two strip recesses each side, clear of the parked sled's rib (X -15 to 15) | K-45 |
| `pad_pocket_depth_mm` (new) | none | 1.0 | pad pockets in the bed face | K-39 |
| `print_copy()` recentring (`build.py:239`) | float centre | whole-millimetre centre | float32 export stays watertight | - |

## 3. New and changed features

Assembly frame, player B (+Y) given; player A is the same turned 180 degrees about Z unless stated.

1. **Stop nose (grip).** Base `rr(80, 77, 2)` from local Y -45 to +32 (centre -6.5), Z 11.2 to 18.8. The rail
   slots and channel still stop at local Y 8, as in v18, so the nose (local 8 to 32) is solid: 607.4 mm2 (measured).
   Stop face local Y 32: flat X -38 to 38, Z 11.2 to 18.0, then the 0.8 deck chamfer. Seated, the nose always lies
   past the sled end (local 8 = sled Y 58 or more).
2. **Stop strip recesses (frame, each palm wall).** Two, at X 16 to 30 and X -30 to -16: floor Z 12.2, back face Y
   113.287 (1.5 deep) up to Z 17.2, roof at 45 degrees out to (Y 111.787, Z 18.7). Each takes a 13 x 5 x 2 mm
   self-adhesive EVA or silicone strip, 0.5 mm proud. The nose lands on the strips first, then on the rigid wall
   around them: 360.7 mm2 (measured). X -16 to 16 stays rigid: the parked bare sled's rib end bears there.
3. **Palm block.** v18 profile with crest radius 4 and wrist radius 6. Virtual apex Z 39.457, so the crest top
   stays Z 33.8, now at Y 115.787. Wall flat ends Z 29.8. Slope line 2.0 mm further out (normal) than v18, virtual
   wrist corner (Y 133, Z 18.244), planar slope 17.86 mm, rear face flat top Z 15.758. Side edges at X +/-57
   chamfered 2 mm x 45 degrees (hull of the profile over X +/-55 and the profile inset 2 mm over X +/-57).
4. **Crimp bar.** Profile unchanged (Y -7 to 7, Z 18.5 to 28.8, radii 0.5 / 0.5 / 2 / 2), X -44 to 44. Past the
   base (|X| 40 to 44) the underside rises at 45 degrees from Z 18.5 to Z 22.5. Plan corners radius 3; top end edges
   radius 2. It clears the bosses (X 47) by 3.0 mm and passes 4.772 mm over the guide walls (measured).
5. **Thumb rests (all four).** Wall X 45 to 117, Y 123 to 133, Z 0 to 14, radius 3 on every edge but the bottom,
   which is square at the bed. Its inner end is buried in the palm block. Thumb face Y 133 (place kept): flat to X
   114, Z 0 to 11 (v18: X 56.5 to 115.5, Z 1.5 to 12.5). Brace clipped at X 115.5, Y 131.5. Brace and root square at
   the bed. Extra: root `rounded_block(55,63,66,86,-4,18,2,32)` cut at Z 0, and the brace re-made 18 mm tall inside
   the XZ trapezoid (39, -1), (92.5, -1), (73, 18.5), (58.5, 18.5), so it steps down at 45 degrees on both sides.
6. **Setting marks (both guide wall tops, both halves).** Tick X 46.8 to 49.4, 0.8 wide, 0.6 deep, at Y 43, 48, 53,
   58 (the finger face with the sled centred at hold 50 / 55 / 60 / 65). Beside it 1 to 4 pits, 1.0 x 1.0 x 0.6, at
   X centres 51.1, 52.7, 54.3, 55.9: one pit = reach 90, four = reach 75. Not-a-setting groove X 47.6 to 48.4, Y 60 to
   72, 0.6 deep. The fourth pit's outer edge runs 0.4 mm into the outer chamfer (still 0.2 deep there).
7. **Start pointers.** Built in `frame()` before the seam cut: one hull per side across the seam, corners
   (41.8, +/-5, 15 and 16), (47.0, +/-5, 15 and 16), ridge (41.8, 0, 16), (44.6, 0, 18.8), (47.0, 0, 18.8); mirrored
   in X. The cut splits it; frame_seam's `seam_keep()` sets each half back 0.2 mm and chamfers the ridge's seam edge.
   Top faces rise at 29 degrees toward the seam. The bar never comes nearer the seam than Y 13.21 (measured).
8. **Guide wall top chamfers.** 1.0 mm x 45 degrees on both top edges of each guide wall (X 41.27 and X 57), full
   length, both halves.
9. **Boss edges (in frame_seam's `seam_boss()`).** 0.6 mm x 45 degrees on every top edge, 1.0 mm on the inner top
   edge (X +/-47). End ramps: half A from Z 19 at Y -15 to Z 16 at Y -18; half B from Z 19 at Y 25 to Z 16 at Y 28.
   The seam outline's top edges keep frame_seam's 0.6 (A) and 1.0 (B) and are not chamfered again; the snap arm's
   outer top edge gets the 0.6. Code in section 9.
10. **Deck chamfer (grip).** Every convex edge of the base top (Z 18.8) not under the bar: 0.8 mm, four 0.2 mm
    terraces.
11. **Pad pockets (bed face, 1.0 deep, each half).** X -50 to 50, Y 116 to 128; X 16 to 46 and -46 to -16, Y 30 to
    42 (moved from Y 6 to 18, out of K-05's seam-end lift). Pads 1.5 mm silicone or EPDM sheet, cut 1 mm smaller
    than the pocket, 0.5 mm proud. 1,920 mm2 per half. No strip under the thumb walls.
12. **Sled (interface, section 8).** Rib end 55.0, flush with the sled end face. Centre mark X -40.27 to 40.27.

## 4. Clusters

| K-id | severity | resolved | how, in one line | depends on an in-doubt claim |
|---|---|---|---|---|
| K-35 | critical | yes (residual below the deck, section 12; travel trade, section 11b) | 25 mm stop nose: the bar stops 25.0 mm from the wall at all eight stops (measured) | no (confirmed twice) |
| K-36 | minor (C7) | partly | radius 3 top edges, brace clip, square bottoms; place kept; thumb test in section 12 | a relocation would rest on the proxy |
| K-37 | major | partly | crest 4 and wrist 6 for the arched brace, posture rule in the instructions, palm coupon | only a coupon or mock-up shows the arched posture is acceptable (C7) |
| K-38 | minor (C7) | yes (no change) | reach and frame length kept; setting guide in the instructions | no |
| K-39 | major (overstated) | partly | pad pockets and the brace instruction; a mat as fallback | pads help only a pressing palm |
| K-40 | major | yes | 88 mm bar, rounded ends, 45 degree end undersides | no |
| K-41 | major | yes | ticks and pits, not-a-setting groove, rib end 55: no flat seat between hold 65.25 and 86 (measured) | fifth seat as printed |
| K-42 | minor | yes | crest radius 4 and 0.08 mm variable layers over the crests | no |
| K-43 | minor | partly | full-width centre mark and seam pointers; starting at centre stays a rule | no |
| K-44 | minor | yes | chamfers and radii in section 3 | no |
| K-45 | minor (a question) | yes (strips built in) | two soft strips at the nose landing; 360.7 mm2 of rigid contact behind them | the harshness itself is unmeasured |
| K-46 | minor | yes | seam outline chamfers are frame_seam's; boss end ramps and boss top chamfers here | whether the seam opens in play |
| K-47 | minor | yes | the bar no longer reaches the wall | no |
| K-48 | minor | yes | brace and root 18 mm tall from X 55 to 73 | no |

## 5. Printing

**Frame halves A and B.** Flat, table face (Z 0) on the bed, as v18 and frame_seam.

- Supports: none. Every addition is a top-side face (chamfers, ticks, pits, groove, pointers, ramps), a vertical
  wall pocket (strip recesses) or a bed-face pocket.
- Steepest overhang: 45 degrees, the strip recess roofs (1.5 mm). Pointer tops are up-facing at 29 degrees; the
  raised brace's steps are up-facing at 45.
- Longest bridge: the pad pocket roofs at Z 1.0, 12 mm across (palm strip 100 x 12, pair 30 x 12). They are under
  the pads, not functional.
- Bed-side mating edges: none added. Thumb walls, braces and roots are square at the bed (the face starts at Z 0).
  The thumb face is not a mating face: scrape its first-layer foot flush if it shows.
- Bed contact: the pockets take 1,920 mm2 per half, none within 30 mm of the seam. On frame_seam's halves (18,552 /
  17,957 mm2 without ears, its measurement) that leaves 16,632 / 16,037 mm2 (calculated).
- Brim and ears: frame_seam's four ears per half; the two under the thumb wall tips (+/-115, +/-128) land under this
  wall (tip X 117).
- Bed fit: outline unchanged from frame_seam (A 242 x 148 with ears, B 242 x 134): 7.0 mm to the bed edges in X,
  54 / 61 mm in Y; clear of the 18 x 28 mm front-left zone. On this build copy (v18 seam) A is 234 x 139, B 234 x 133
  (measured).
- Slicer: 0.08 mm variable layers over the top 2.4 mm of each palm crest (Z 31.4 to 33.8), above frame_seam's 0.2 mm
  band (Z 0 to 19). Layer-start seam on the rear or side faces, not on the crest or the stop band of the palm wall
  (X -38 to 38, Z 11 to 19).

**Grips A and B.** Flat, base underside (Z 11.2) on the bed, bar up, as v18. 88 x 77 x 17.6 mm: 84 / 89.5 mm to the
bed edges, centred (measured extents).

- Supports: none. Steepest overhang: the bar end undersides, 45 degrees over 4 mm. The nose is solid deck-height base.
- Longest bridge: unchanged from v18 (channel and groove roofs; sled_grips).
- Bed-side edges: the nose has no fit. Its sides run 1.27 mm from the guide lips. A 0.15 mm foot on the stop face's
  bottom edge takes 0.15 mm off the travel and adds it to the gap, so no relief is needed.

**Sled.** Only the rib end (now flush with the end face) and the centre mark change; printing as v18.

## 6. Hand steps (only the steps this design changes)

**Once, after printing.**

1. Stick the pads into the three pockets under each half.
2. Stick two 13 x 5 x 2 mm strips into the recesses in each palm wall.

**Fitting the grips** (frame closed, sled in the channel: frame_seam closes the frame first, grips go in last).

1. Push the bare sled fully toward A: it stops on A's palm wall.
2. Lower grip B into the channel past the sled's B end, then fit it onto the sled as in v18 (tilt, slide, drop into
   the notch). Set it at 90 or 85 for now.
3. Push the sled toward B until grip B's nose touches B's wall.
4. Fit grip A the same way past the sled's A end. Room: 8.574 mm with B at 90, 3.574 mm with B at 85; at 80 or 75 it
   does not go in (measured on the mirror case, grip B).
5. Move B to its playing setting. Centre the sled on the pointers and check each finger face against its tick (one
   pit = 90, four = 75).

**Removing a grip.** Set the other grip to 90 or 85 (or take it off first). Push the sled toward the other end until
that nose touches. Take the grip off as in v18.

**Opening the frame.**

1. Take off the grip on the side the sled will park (the other grip at 90 or 85 for that).
2. Push the sled fully into that half: it stops on the palm wall, 1.787 mm clear of the seam.
3. Lift that half, with the sled and the kept grip, straight off the other (frame_seam's steps for the catch). The
   kept grip's nose lies 25.2 to 40.2 mm over the other half's channel, which is open above: the lift is clear
   (measured at hold 50 and 65).

**Closing.** The reverse, then refit the removed grip as in "Fitting", steps 3 and 4.

What holds the halves together is frame_seam's (the catch; the palms in play). At a win stop the nose leaves 25.213 to
40.213 mm of sled in the losing half (calculated from the measured travel).

## 7. Stresses

F is the stop force: the winner's pull less the loser's, 1000 N when the loser lets go. Frame and grips print flat,
so a horizontal load on a vertical face is in the layer plane.

| section | load case | stress at 1000 N, MPa | in-plane or across layers | target | miss |
|---|---|---|---|---|---|
| Nose end on the palm wall, both parts: 360.7 mm2 rigid contact (measured) | win stop | 1000 / 360.7 = 2.8 | in-plane | 17 | none |
| Nose body, local Y 8.5 to 32: 607.4 mm2 (measured); centroid Z 14.97, contact centroid Z 14.37 (measured), e = 0.6 mm | win stop | 1000 / 607.4 + 600 / (80 x 7.6^2 / 6 = 770) = 1.65 + 0.78 = 2.4 | in-plane | 17 | none |
| Neck behind the bar, local Y 7 to 8: slotted base, 300.9 mm2 (measured); centroid Z 16.27, I = 1,291 mm4 (calculated: channel to Z 16.0, rail slots to 16.6, webs 6.2 and 3.7 wide); e = 16.27 - 14.37 = 1.90 mm | win stop | 3.32 + 1000 x 1.90 x 5.07 / 1,291 = 10.8 compression at Z 11.2; 0.4 tension at Z 18.8 | in-plane | 17 | none |
| Bar-to-base joint, Z 18.8, X -40 to 40, Y -7 to 7: 80 x 13.92 = 1,113 mm2 (calculated) | stop force from bar to base (as in play) | 1000 / 1,113 = 0.90 shear | across layers | 9 | none |
| Bar overhang root, \|X\| 40: bar profile 14 x 10.3 | little finger's 250 N (25 percent) at 2 mm | M = 500 N mm, S = 10.3 x 14^2 / 6 = 336 mm3: 1.5 bending; 250 / 144 = 1.7 shear | in-plane | 17 | none |
| Thumb wall root (S-11's model, section 10 x 14) | 200 N thumb push | v18 9 (S-11); radius 3 top corners cost about 3 percent of the section modulus: about 9.3 (calculated) | in-plane | 17 | none |
| Brace and root, raised part X 55 to 73: 10 x 18 instead of 10 x 14 | 300 N down on a wing tip (misuse, S-11) | v18 28 to 40, divided by (18/14)^2 = 1.65: 17 to 24; normal use (100 N down) 5.5 to 8 | in-plane | 17 | up to 7 MPa at the misuse load only |

The grip as a whole: the pull acts at about Z 27 on the bar and the stop at Z 14.37, a couple of 12.6 F N mm. In play
the teeth (Z 13 to 15) react about 13 F N mm. So the tail hook (sled_grips) sees nothing new at the stop. v18's stop
couple was about 6.5 F N mm (contact centroid about Z 20.5 from the verified 608.4 and 271.1 mm2 parts; calculated).
The impact at the stop (about 0.7 J for a coasting sled, C6) is not in these numbers.

## 8. Interfaces

| interface | what this design needs from the other area | what it changes for the other area |
|---|---|---|
| frame_seam decision (`frame_seam_judge.md` 2 and 5) | Its values as decided: sled 110.0; `stop_inner_y_mm` = `palm_front_y_mm` = 111.787, no backup block; boss X 47.0 to 73.4, top Z 19.0, A Y -18 to 0, B Y 0 to 28; B's snap arm X 71.4 to 73.4, Y 0.6 to 25; central seam faces 0.2 mm back; deck 18.8, crimp 28.8, crest 33.8, reach 90 / 85 / 80 / 75; X -47 to 47 free above Z 16 | This design fits them. The six points, all adopted: (1) `sled_park_travel_mm` removed: the nose limits the win travel, the channel follows frame_seam's line; (2) strips out of X -16 to 16 (two per wall, X 16 to 30): the parked bare sled's rib bears on rigid wall and its rails stop 0.5 mm short of the strip faces (measured); (3) pointers in `frame()` before the seam cut, run to X 47.0; (4) seam outline not chamfered again: this design's seam V-grooves and tooth and socket chamfers are dropped; 0.6 mm on the snap arm's outer top edge; B's end ramp at Y 25 to 28; (5) seam-end pad pair moved to Y 30 to 42; (6) thumb wall square at the bed, flat face from Z 0 |
| Sled length, channel length, park clearance | Sled 110.0 (sled_grips); frame_seam's channel | Nothing from the nose. Parked bare sled 1.787 clear of the seam (measured). Derived `backup_stop_clearance_mm` 27.0 |
| Win travel and the lock margin | - | Travel 29.787 / 24.787 / 19.787 / 14.787 mm; sled left in the losing half 25.213 / 30.213 / 35.213 / 40.213 mm (K-03); `travel_each_mm` 29.787 |
| Guide lip and sled flange | Unchanged | The 1 mm chamfers sit on the free top corners (X 41.27 to 42.27 and 56 to 57); the lip root (X 46.369, Z 9.9 to 16) is untouched. If sled_grips reshapes the lip, keep a 1 mm chamfer or radius on its inner top edge |
| Seam boss and channel width | Boss inner face X 47.0, top Z 19.0 | The 88 mm bar clears the boss by 3.0 mm in X and 3.5 mm above its top at X 44. Boss edges and ramps go into `seam_boss()` (section 9); they stay out of the seam outline |
| Grip height against palm height | Deck 18.8, crimp top 28.8 (sled_grips) | Crest 33.8 kept (5.0 difference). The palm code derives the apex from `palm_actual_max_z_mm`, so a raised grip raises the crest with it |
| Grip drop-in window | frame_seam's window (56.787 mm centred, 113.574 parked) | The nose grip is 77 mm long: it goes in only with the sled pushed 21.2 mm or more toward the other end (tail 1 mm past the sled end), that is the other grip at 90 (8.574 mm room) or 85 (3.574), or off (measured) |
| Reach settings | Four settings and the index (sled_grips) | Nothing; the ticks mark the finger face at each setting |
| Grip (sled_grips) | Rail slots and channel ending at local Y 8; index teeth as v18 | Base local Y -45 to 32 (77 long), solid from 8 to 32; bar 88 wide by `crimp_bar()`; deck chamfer 0.8. The stop acts on the base: contact centroid Z 14.37. The neck at local 7 to 8 takes 10.8 MPa: if the slots run past local 8 or get deeper, recheck it. `cartridge_sweep_y` (`build.py:214`) still types -39, 39 |
| Sled rib and centre mark (sled_grips) | - | Rib end 55.0, flush with the sled end face (removes the fifth seat, measured). Centre mark X -40.27 to 40.27 at Z 18.7 to 19.1 |
| Tail hook (sled_grips) | - | Stop couple 12.6 F N mm, no more than in play (about 13 F): no new case |
| Thumb wings (frame_seam) | Ears at (+/-115, +/-128) | This wall, brace and root replace frame_seam's lines; nothing below Z 0; `thumb_wall_edge_radius_mm` 3.0 makes frame_seam's thumb face check read X 58 to 114, Z 0 to 11 |
| Table face (frame_seam) | Keep-out X 47 to 73.4, Y -18 to 28 | Pockets X -50 to 50, Y 116 to 128 and X 16 to 46, Y 30 to 42 on each side of each half; bed contact left 16,632 / 16,037 mm2 |
| Slicer (all areas) | 0.2 mm layers Z 0 to 19 (frame_seam) | 0.08 mm variable layers over Z 31.4 to 33.8 on the frames |
| Checks and text (docs_checks) | - | Text: fitting, removing and opening with the nose (other grip at 90 or 85); strips and pads; the arched-brace posture (K-37), the setting guide (K-38), table or mat (K-39); the 25 mm gap and the residual below the deck. Checks: assert the 25.0 mm gap above the deck at all eight stops and at least 300 mm2 of stop contact (360.7 by design: C-08's 600 mm2 was for v18's face); the travel table; thumb face Z 0 to 11; the fifth-seat scan; `thumb_contact_center_z_mm` 7.0 to 5.5 |

## 9. Checked

Built: v18's `build.py` and `cadlib.py` copied to `v19\review\panel\work\hands_table_design\cad\`, edited as below,
exported with `V19_EXPORT_ONLY=1` (the build returns after the export; v18's checks were not run). The seam in this
copy is v18's tapered teeth, not frame_seam's hooks; the boss edges and pointers were built on v18's boss as a
stand-in. Measured once each with manifold3d and trimesh on the float32 assembly STLs.

| check | what was measured | result |
|---|---|---|
| Mesh | watertight and bodies, five parts | all watertight, one body each |
| Bed fit (this copy) | print STL extents | frame A 234 x 139 x 33.8, B 234 x 133 x 33.8, sled 91.74 x 110 x 13.7, grips 88 x 77 x 17.6 |
| Mass at 1.27 g/cm3 | volume | A 269.8 g, B 262.1 g, sled 100.8 g, grip 54.2 g each |
| Win stop, both players, four settings | travel to touch; gap above the deck (the grip above Z 18.85 moved on until it touches); contact as the overlap 0.1 mm past the stop / 0.1 | travel 29.787 / 24.787 / 19.787 / 14.787; gap 25.000 at all eight; contact 360.7 mm2, centroid Z 14.37, X -38.62 to 38.62, Z 11.2 to 18.6; overlap at the stop 0.0721 mm3 (float32 rounding on a face contact) |
| Travel sweep | sled and both grips against both halves, 1 mm steps and both stops, settings 50/50, 65/65, 50/65 | worst 0.0721 mm3 (the stop contact) |
| Fitting grip B | lowered from Z +40 at hold 101 (tail 1 mm past the sled end), sled pushed toward A, then slid flat to hold 65; against the frame | A at 90: nose end 8.574 mm from the wall, 0.0 mm3; A at 85: 3.574, 0.0; A at 80: collides (828.6 mm3) |
| Opening | sled parked in A (56.787), grip A off, grip B at hold 50 and 65; half A with sled and grip B lifted 0 to 40 mm in 0.5 mm steps against half B | 0.0 mm3 both |
| Parked bare sled | pushed into half B | 1.787 mm clear of the seam; 0.1188 mm3 on the palm wall (face contact, float32); its material in the strip bands (\|X\| 16 to 30, Z 12.2 to 17.2) ends at Y 110.787, 0.5 mm short of a strip 0.5 proud |
| Bar ends | vertical drop to the frame at the closest passes (bar at Y 13.21 to 27.21 and 28.21 to 42.21) | 4.772 mm |
| Fifth seat (first run; grip and sled unchanged since) | grip B at seated height against the sled, hold 64 to 90 in 0.25 steps | flat only at 64.75 to 65.25 and 86 to 90 (past the sled end, where with the sled centred the nose would be in the wall); none between (v18: 75.0 to 75.25) |
| Palm at X 0 | section | crest top Z 33.800 at Y 115.787; rear face top Z 15.758 |
| Thumb face (first run; wall unchanged since) | coplanar faces at Y 133, X over 45 | 693 mm2; flat X 51 to 114 at Z 5.5, Z 0 to 11 at X 80 (v18: 696.3 mm2) |
| Seated halves | overlap | 0.0 mm3 |
| Grip sections across Y | areas | local 5 (under the bar) 1,164.4 mm2; local 7.5 (neck) 300.9; local 8.5 and 20 (nose) 607.4 |
| Refactor | frame volumes before and after typing the wall from its parameters | unchanged: 212,467.0 / 206,351.7 mm3 |

**Exact edits to `build.py`**, a unified diff against `v18\cad\build.py` (line numbers are v18's). On top of
frame_seam's build (its section 2.4) apply all of it except: the `stop_inner_y_mm` and backup-block hunks (frame_seam's
are the same) and the boss hunk (a stand-in: use the `seam_boss()` below). This diff's wall, brace and root lines
replace frame_seam's. `frame_cuts()` and the pointers sit in `frame()`, so frame_seam's `frame_halves()` carries them.
The `V19_EXPORT_ONLY` line is only for checking.

```diff
--- v18/cad/build.py
+++ v19 hands_table build.py
@@ -11,3 +11,5 @@
 from manifold3d import Manifold, Mesh
-from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl
+from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl, poly
+from manifold3d import JoinType
+import os
 ROOT=Path(__file__).resolve().parents[1]
@@ -63,3 +65,9 @@
        seam_tooth_reach_mm=6.0,seam_fit_mm=0.2,
-       palm_actual_max_z_mm=33.8,crimp_to_palm_height_difference_mm=5.0)
+       palm_actual_max_z_mm=33.8,crimp_to_palm_height_difference_mm=5.0,
+       # v19 hands_table
+       stop_nose_length_mm=25.0,crimp_end_plan_radius_mm=3.0,crimp_end_top_radius_mm=2.0,
+       top_edge_chamfer_mm=1.0,boss_top_chamfer_mm=0.6,palm_side_chamfer_mm=2.0,deck_chamfer_mm=0.8,rib_end_y_mm=55.0,
+       centre_mark_half_x_mm=40.27,stop_strip_x_mm=[16.0,30.0],pad_pocket_depth_mm=1.0)
+P['palm_inner_crest_radius_mm']=4.0;P['palm_wrist_edge_radius_mm']=6.0;P['crimp_width_mm']=88.0;P['thumb_wall_edge_radius_mm']=3.0
+P['stop_nose_local_y_mm']=P['hold_terminal_face_local_y_mm']+P['stop_nose_length_mm']
 angle=math.radians(P['palm_pitch_deg'])
@@ -75,3 +83,3 @@
 def win_travel(hp):
-    return P['palm_front_y_mm']-(hp+P['hold_terminal_face_local_y_mm'])
+    return P['palm_front_y_mm']-(hp+P['stop_nose_local_y_mm'])
 
@@ -82,3 +90,4 @@
 P['minimum_configured_travel_mm']=2*min(win_travel(hp) for hp in P['hold_positions_mm'])
-P['stop_inner_y_mm']=P['sled_length_mm']/2+P['travel_each_mm']+P['backup_stop_clearance_mm']
+# v19 (frame_seam decision): the bare sled stops on the palm wall; the stop nose limits the win travel.
+P['stop_inner_y_mm']=P['palm_front_y_mm']
 P['channel_length_mm']=2*P['stop_inner_y_mm']
@@ -108,10 +117,11 @@
     lower=P['channel_lower_width_mm']/2;upper=P['channel_upper_width_mm']/2
+    c=P['top_edge_chamfer_mm'];gt=P['guide_top_z_mm']
+    # v19 K-44: 1 mm x 45 deg chamfers on both top edges of each guide wall.
+    edge_cut=prism_y([(outer-c,gt),(outer,gt-c),(outer+1,gt-c),(outer+1,gt+1),(outer-c,gt+1)],-guide_end-1,guide_end+1)+\
+             prism_y([(upper-1,gt-c),(upper,gt-c),(upper+c,gt),(upper+c,gt+1),(upper-1,gt+1)],-guide_end-1,guide_end+1)
     for s in (-1,1):
-        side=box(lower,outer,-guide_end,guide_end,P['floor_thickness_mm'],P['guide_top_z_mm'])
-        lip=box(upper,outer,-guide_end,guide_end,P['guide_lip_bottom_z_mm'],P['guide_top_z_mm'])
+        side=box(lower,outer,-guide_end,guide_end,P['floor_thickness_mm'],P['guide_top_z_mm'])-edge_cut
+        lip=box(upper,outer,-guide_end,guide_end,P['guide_lip_bottom_z_mm'],P['guide_top_z_mm'])-edge_cut
         bits += [side if s>0 else side.mirror([1,0,0]),lip if s>0 else lip.mirror([1,0,0])]
-    # The centre carriage has backup stops at the largest permitted excursion.
-    # The broad terminal grip face meets the palm wall before the backup stop.
-    for sign in (-1,1):
-        bits.append(end(box(-lower,lower,P['stop_inner_y_mm'],guide_end,4.8,P['stop_top_z_mm']),sign))
+    # No backup stop block (frame_seam decision): the bare sled stops on the palm wall.
     palm_profile=fillet_pts([(P['palm_front_y_mm'],0),(P['palm_rear_y_mm'],0),
@@ -122,12 +132,28 @@
     palm_outline=rr(P['frame_main_width_mm'],P['frame_length_mm'],6,0,40)
-    palm=prism_x(palm_profile,-57,57) ^ palm_outline
+    # v19 K-44: 2 mm x 45 deg chamfer on the palm block side edges (the profile is convex, so a hull works).
+    pc=P['palm_side_chamfer_mm']
+    inset=poly(palm_profile).offset(-pc,JoinType.Miter)
+    palm=Manifold.batch_hull([prism_x(palm_profile,-57+pc,57-pc),
+                              inset.extrude(114.0).rotate([90,0,90]).translate([-57,0,0])]) ^ palm_outline
+    # v19 K-45: two soft-strip recesses where the stop nose lands on the palm wall, kept out of
+    # X -16 to 16 so the parked bare sled's rib end (X -15 to 15) bears on the rigid wall.
+    fy=P['palm_front_y_mm'];sx0,sx1=P['stop_strip_x_mm']
+    rec=prism_x([(fy-1,12.2),(fy+1.5,12.2),(fy+1.5,17.2),(fy,18.7),(fy-1,18.7)],sx0,sx1)
+    palm-=rec+rec.mirror([1,0,0])
     # Upright low thumb walls with uninterrupted flat wrist-facing contacts.
     # Diagonal ribs are 45 degrees in plan; all material grows from bed.
+    above=box(-200,200,-200,200,0,60)
     for xs in (-1,1):
-        wall=rounded_block(55,117,123,133,0,14,1.5,32)
+        # v19 K-36/K-44/K-09/K-29: radius 3 top and end edges, square bottom, inner end buried at X 45.
+        wall=rounded_block(45,P['thumb_outer_x_mm'],P['thumb_wall_front_y_mm'],P['thumb_wall_back_y_mm'],-6,
+                           P['thumb_wall_height_mm'],P['thumb_wall_edge_radius_mm'],32)^above
         length=math.sqrt(60**2+60**2)
-        brace=rounded_block(-5,5,-length/2-5,length/2+5,0,14,2,32).rotate([0,0,-45]).translate([83,103,0])
-        brace=brace^box(46,117,60,133,-1,20)
-        root=rounded_block(48,63,66,86,0,14,2,32)
-        wing=wall+brace+root
+        brace=(rounded_block(-5,5,-length/2-5,length/2+5,-4,14,2,32).rotate([0,0,-45]).translate([83,103,0]))^above
+        brace=brace^box(46,115.5,60,131.5,0,20)
+        root=rounded_block(48,63,66,86,-4,14,2,32)^above
+        # v19 K-48: brace and root 18 mm tall from X 55 to 73, stepping down at 45 degrees.
+        hi=(rounded_block(-5,5,-length/2-5,length/2+5,-4,18,2,32).rotate([0,0,-45]).translate([83,103,0]))^above
+        hi=hi^prism_y([(39,-1),(92.5,-1),(73,18.5),(58.5,18.5)],60,133)
+        hi+=rounded_block(55,63,66,86,-4,18,2,32)^above
+        wing=wall+brace+root+hi
         palm+=wing if xs>0 else wing.mirror([1,0,0])
@@ -136,6 +162,40 @@
     for sign in (-1,1):
+        # Stand-in for frame_seam's seam_boss(): v18's boss (X 46 to 70, |Y| 18) with the v19 hands_table edges.
         x0,x1=P['seam_boss_x_mm']
-        boss=rr(x1-x0,2*P['seam_boss_half_y_mm'],2,0,P['seam_boss_top_z_mm'],x=(x0+x1)/2)
+        bz=P['seam_boss_top_z_mm'];bl=2*P['seam_boss_half_y_mm'];bc=P['boss_top_chamfer_mm']
+        # v19 K-44: 0.6 mm x 45 deg round the boss top, 1.0 mm on its inner (lane-side) top edge.
+        boss=Manifold.batch_hull([rr(x1-x0,bl,2,0,bz-bc,x=(x0+x1)/2),rr(x1-x0-2*bc,bl-2*bc,2-bc,bz-bc,bz,x=(x0+x1)/2)])
+        boss-=prism_y([(x0-1,bz-c-1),(x0+c+1,bz+1),(x0-1,bz+1)],-bl,bl)
+        # v19 K-46: 45 degree ramps on the boss ends, Z 19 at |Y| 15 down to Z 16 at |Y| 18.
+        ramp=prism_x([(15,19),(18,16),(19,16),(19,20),(15,20)],x0-1,x1+1)
+        boss=boss-ramp-ramp.mirror([0,1,0])
         bits.append(boss if sign>0 else boss.mirror([1,0,0]))
-    return union_all(bits)
+    # v19 K-43: start pointers on the guide wall tops, one solid across the seam so the seam cut
+    # splits them (frame_seam's seam_keep() then sets each half back 0.2 mm). Tip ridge on Y 0.
+    pts=[(41.8,y,15) for y in (-5,5)]+[(47,y,15) for y in (-5,5)]+[(41.8,y,16) for y in (-5,5)]+\
+        [(47,y,16) for y in (-5,5)]+[(41.8,0,16),(44.6,0,18.8),(47,0,18.8)]
+    for xs in (-1,1):
+        bits.append(Manifold.hull_points(np.array([(xs*x,y,z) for x,y,z in pts],dtype=float)))
+    m=union_all(bits)
+    return m-frame_cuts()
+
+def frame_cuts():
+    """v19 hands_table cuts in the frame, both halves: K-41 setting ticks and pits, the not-a-setting
+    groove (guide wall tops, 0.6 deep), and K-39 pad pockets in the bed face."""
+    cut=[]
+    for s in (-1,1):
+        for xs in (-1,1):
+            def bx(xa,xb,ya,yb,z0,z1):
+                return box(min(xs*xa,xs*xb),max(xs*xa,xs*xb),min(s*ya,s*yb),max(s*ya,s*yb),z0,z1)
+            # One pit = reach 90 (hold 50, finger face Y 43) ... four pits = reach 75 (hold 65, Y 58).
+            for n_pits,yc in zip((1,2,3,4),(43,48,53,58)):
+                cut.append(bx(46.8,49.4,yc-0.4,yc+0.4,15.4,17))
+                for k in range(n_pits):
+                    xc=51.1+1.6*k
+                    cut.append(bx(xc-0.5,xc+0.5,yc-0.5,yc+0.5,15.4,17))
+            cut.append(bx(47.6,48.4,60,72,15.4,17))
+        d=P['pad_pocket_depth_mm']
+        for xa,xb,ya,yb in ((-50,50,116,128),(16,46,30,42),(-46,-16,30,42)):
+            cut.append(box(xa,xb,min(s*ya,s*yb),max(s*ya,s*yb),-1,d))
+    return union_all(cut)
 
@@ -175,3 +235,3 @@
         for x in (-29,29):bits.append(end(prism_y(male_rail_profile(x),4,54),sign))
-        bits.append(end(box(-15,15,4,54,10.8,P['index_rib_top_z_mm']),sign))
+        bits.append(end(box(-15,15,4,P['rib_end_y_mm'],10.8,P['index_rib_top_z_mm']),sign))
     # A full-width centre bridge removes the thin bending section at the split.
@@ -179,3 +239,4 @@
     # Raised centre mark avoids cutting a notch into the structural bridge.
-    bits.append(box(-18,18,-.35,.35,18.7,19.1))
+    hm=P['centre_mark_half_x_mm']
+    bits.append(box(-hm,hm,-.35,.35,18.7,19.1))
     m=union_all(bits)
@@ -188,4 +249,33 @@
 
+def chamfer_top_edges(m,z_top,c,n,region=(-300,300,-300,300)):
+    """v19: c x 45 deg chamfer (n terraces) on every convex edge of the faces lying at z_top, cut only
+    inside region (x0,x1,y0,y1). Material under anything that continues above z_top is kept whole."""
+    eps=0.01;x0,x1,y0,y1=region
+    above=m.slice(z_top+eps)
+    cutters=[]
+    for k in range(n):
+        z0=z_top-c+k*c/n;z1=z0+c/n;d=(k+0.5)*c/n
+        keep=(above+m.slice((z0+z1)/2).offset(-d,JoinType.Miter)).extrude(z1-z0).translate([0,0,z0])
+        cutters.append(box(x0,x1,y0,y1,z0,z1)-keep)
+    for cut in cutters:m=m-cut
+    return m
+
+def crimp_bar():
+    """v19 K-40: 88 mm bar, 45 degree underside past the base, rounded ends."""
+    hw=P['crimp_width_mm']/2;rp=P['crimp_end_plan_radius_mm'];rt=P['crimp_end_top_radius_mm']
+    profile=fillet_pts([(-7,18.5),(7,18.5),(7,P['crimp_top_z_mm']),(-7,P['crimp_top_z_mm'])],[.5,.5,2,2],n=12)
+    bar=prism_x(profile,-hw,hw)
+    under=prism_y([(-hw,18.5+hw-40),(-40,18.5),(40,18.5),(hw,18.5+hw-40),(hw,40),(-hw,40)],-10,10)
+    plan=prism_z(rrect_pts_local(2*hw,14,rp),0,40)
+    ends=prism_y(fillet_pts([(-hw,0),(hw,0),(hw,P['crimp_top_z_mm']),(-hw,P['crimp_top_z_mm'])],[0,0,rt,rt],n=8),-10,10)
+    return bar^under^plan^ends
+
+def rrect_pts_local(w,l,r):
+    from cadlib import rrect_pts
+    return rrect_pts(w,l,r,n=8)
+
 def cartridge():
-    m=rr(80,P['hold_base_length_mm'],2,11.2,18.8,y=-19)
+    # v19 K-35: the base runs on to the stop nose at local Y stop_nose_local_y_mm.
+    y0=P['hold_tail_inner_y_mm'];y1=P['stop_nose_local_y_mm']
+    m=rr(80,y1-y0,2,11.2,18.8,y=(y0+y1)/2)
     h0,h1=P['hook_local_y0_mm'],P['hook_local_y1_mm']
@@ -198,5 +288,5 @@
     for t in index_teeth():m+=t
-    profile=fillet_pts([(-7,18.5),(7,18.5),(7,28.8),(-7,28.8)],[.5,.5,2,2],n=12)
-    m+=prism_x(profile,-39,39)
-    return m
+    m+=crimp_bar()
+    # v19 K-44: deck chamfer on the base top where the bar does not sit.
+    return chamfer_top_edges(m,P['hold_base_top_z_mm'],P['deck_chamfer_mm'],4)
 
@@ -238,3 +328,4 @@
     b=np.asarray(p.bounding_box()).reshape(2,3)
-    return p.translate([-float(b[:,0].mean()),-float(b[:,1].mean()),-float(b[0,2])])
+    # v19: whole-millimetre recentring, so float32 export does not collapse near-coincident vertices.
+    return p.translate([-float(np.round(b[:,0].mean())),-float(np.round(b[:,1].mean())),-float(b[0,2])])
 def overlap(a,b):
@@ -397,2 +488,3 @@
     print('Five-part geometry/model exported. Checking all 16 asymmetric configurations.',flush=True)
+    if os.environ.get('V19_EXPORT_ONLY'):return
     # Release geometry: tilting the grip up about its tail hook has to raise every tooth clear of
```

**`seam_boss()` for frame_seam's build** (replaces its version; not run here):

```python
def seam_boss(half):
    """Both seam bosses of one half. Half A's reach across the seam so the hooks grow out of them.
    v19 hands_table: 0.6 mm x 45 deg on the top edges, 1.0 mm on the inner (lane-side) edge, and a
    45 degree ramp at the far end: half A Z 19 at Y -15 to Z 16 at Y -18, half B Y 25 to 28."""
    x0,x1=P['seam_boss_x_mm'];bz=P['seam_boss_top_z_mm'];bc=P['boss_top_chamfer_mm'];c=P['top_edge_chamfer_mm']
    if half=='a':y0,y1=-P['seam_boss_half_y_mm'],P['seam_key_neck_len_mm']+P['seam_key_head_len_mm']+2.0
    else:y0,y1=-1.0,P['seam_boss_end_y_b_mm']
    cx,cy,w,l=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0
    boss=Manifold.batch_hull([rr(w,l,2,0,bz-bc,x=cx,y=cy),rr(w-2*bc,l-2*bc,2-bc,bz-bc,bz,x=cx,y=cy)])
    boss-=prism_y([(x0-1,bz-c-1),(x0+c+1,bz+1),(x0-1,bz+1)],y0-1,y1+1)
    ramp=prism_x([(-3,bz),(0,bz-3),(1,bz-3),(1,bz+1),(-3,bz+1)],x0-1,x1+1)  # cutter for an end at Y 0 facing +Y
    boss-=ramp.translate([0,y1,0]) if half=='b' else ramp.mirror([0,1,0]).translate([0,y0,0])
    return boss+boss.mirror([1,0,0])
```

Outside the seam outline only half A's own side (Y -18 to 0) and half B's boss keep these edges: `seam_keep()` cuts
the rest to the hook and socket plan with its own top chamfers.

## 10. Not checked

- No slicer run: the 0.08 mm crest layers, the 12 mm pocket roofs, the 45 degree bar end undersides and the 0.6 mm
  marks as printed.
- No print and no hand: the arched posture and palm comfort (K-37), thumb reach (K-36), table slide (K-39), stop
  harshness and the strips (K-45), the residual below the deck (K-35).
- Stresses are hand calculations on measured or stated sections, no FE. The impact at the stop is left out.
- frame_seam's seam is not in this build copy: boss edges and pointers were built on v18's boss, and the `seam_boss()`
  above was not run.
- The grip's tilt and re-index path with the nose, and the teeth and tail hook with it (sled_grips). Fitting was
  checked against the frame only (straight lowering and a flat slide), not against the sled.
- v18's checks after the export were not run. `cartridge_sweep_y` (`build.py:214`) still types -39, 39.
- Strip and pad materials and their adhesives.
- The 0.0721 and 0.1188 mm3 overlaps were not rechecked in double precision.

## 11a. Changed approved features

| feature | old (v18) | new (v19) | why | cluster |
|---|---|---|---|---|
| Palm shape | crest r 2 at Y 113.787; wrist r 2; slope line through the apex at Z 36.628; planar slope 24.34 mm; rear face top Z 14.587 | crest r 4 at Y 115.787; wrist r 6; slope line 2.0 mm further out (apex Z 39.457); planar slope 17.86 mm; rear face top Z 15.758. Crest top Z 33.8, 45 degrees and the 30 mm nominal slope kept | The arched brace meets the crest at 38 degrees and the wrist edge at 54. Radius 4 widens the crest band past the 7.9 mm pain width at about 2 mm of palm indentation (2 x sqrt(2 x 4 x 2) = 8.0 mm, calculated), against 2 to 3 mm for radius 2 (C7). Radius 6 removes the 2 mm edge under large hands' heels at short settings. Keeping the crest top at 33.8 (the 5 mm difference) is what moves the slope out | K-37, K-42 |
| Crimp width | 78 mm, square ends | 88 mm, plan radius 3, top end radius 2, 45 degree end undersides | Four fingers of a large hand; round ends for the little finger | K-40 |
| Thumb faces (place kept, Y 133) | flat X 56.5 to 115.5, Z 1.5 to 12.5; edges r 1.5; rounded bottom | flat X 51 to 114, Z 0 to 11; edges r 3; square bottom | The cheap fix C7 allows: rounder edges, no notch at the bed (frame_seam squares the bottom too) | K-36, K-44 |
| Win stroke (approved behaviour) | per player 54.787 / 49.787 / 44.787 / 39.787 mm | 29.787 / 24.787 / 19.787 / 14.787 mm | The stop nose, section 11b | K-35 |
| Thumb wing height near the root | 14 mm | 18 mm from X 55 to 73, in front of the wall; the face stays 14 | Wing root under a hard lean | K-48 |

Unchanged: the 10 mm crimp ledge, the 5 mm crimp-to-palm difference, the four reach settings.

## 11b. Needs the user's decision

1. **Stop nose: finger protection against stroke.** Default built: the 25 mm nose. The start gap is fixed by the
   reach settings, so each millimetre of finger gap at the stop costs a millimetre of win travel: the geometry cannot
   give both.
   - With the nose: no crush above the deck (25.0 mm at every stop). Two players on the same setting share 59.6 /
     49.6 / 39.6 / 29.6 mm of stroke (v18: 109.6 / 99.6 / 89.6 / 79.6), under the 40 mm once rejected as too short
     at 80 and 75 (C6). Reach-75 win travel 14.787 mm, 0.21 mm under the brief's 15 mm let-go travel. Grips go on
     and off only with the other grip at 90 or 85.
   - Without it: v18's stroke, and the critical pinch of a thumb or dropped little finger (confirmed twice).
   - For the largest thumbs (26 mm joint breadth) set `stop_nose_length_mm` to 26: each player loses 1 mm more.

## 12. Risks and first-print tests

1. **Palm coupon (K-37).** Print a 40 mm slice of half B's palm block (X -20 to 20, Y 100 to 133, full height, crest
   layers at 0.08 mm; about 30 g). Clamp it and brace the heel on it in the arched posture, as hard as a full pull,
   at the reach 90 and 75 hand positions, 5 s each. Pass: no pain at the crest or wrist edge, no slip.
2. **Thumb landing (K-36).** On the first full print, the brief's thumb-landing test: mark where thumbs land over 10
   hard pulls each. If they never reach the face, moving it forward (to about Y 102 to 105) becomes design work.
3. **Gap and residual (K-35).** A 25 mm gauge block must slide freely between the bar's back face and the palm wall
   at each of the four stops. Check whether a fingertip lying on the nose can curl over its end in front of the wall:
   that is the crush left below the deck (Z 11.2 to 18.8).
4. **Stop harshness (K-45).** 20 hard wins with the strips, 20 with them peeled off. The strips must stay put; the
   rigid band must show no dents.
5. **Table slide (K-39).** Mark the frame's position; 10 full pulls each side on the usual table. Pass: under 2 mm
   of creep per round; otherwise the mat.
6. **Fifth seat (K-41).** Sled centred: try to seat each grip between the 75 notch and the wall end. It must not sit
   flat anywhere there.
7. **Fitting with the nose.** Fit both grips at 75 by section 6 (first at 90, then move it). The tilt path must clear
   the rib with the longer grip.
8. **Bar ends.** Run 90 / 90 and 75 / 75 through the full travel: no touch on the guide wall tops or pointers.
9. **Marks.** Ticks and pits readable at arm's length; the fourth pit runs into the outer chamfer.
10. **Parked sled.** The bare sled pushed home must rest on the rigid wall, not on the strips (0.5 mm room).
