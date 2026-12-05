# sled_grips: judge's final design (`sled_grips_judge`)

Status: complete. All eight sections are written. The design was built once and measured (section 7); nothing was
printed. Two choices are left for the user (section 6).

Words used below. LC = least change, RP = robust prototype, PF = print first (the three proposals). "Local Y" is the
grip's own axis: 0 at the crimp centre, positive toward that player's palm wall (outboard), the tail at -45. Sled
coordinates are for the +Y half (player B); the -Y half is the same turned 180 degrees about Z. "hp" is the hold
centre (50 / 55 / 60 / 65 = reach 90 / 85 / 80 / 75). Tags: (measured) = on the judge's build copy, script named;
(calculated) = hand formula given; (PF), (RP), (LC) = the designer's own measurement, not repeated.

## 1. Scores

| criterion | LC | RP | PF |
|---|---|---|---|
| 1. Resolves every confirmed critical and major cluster | 2: leaves K-11, K-12 (25.6 / 24.6 MPa), K-14 (leg root to 23.5 MPa), K-16, K-17, K-18 open | 3: K-14, K-15, K-16, K-22 closed; K-11, K-12 partly (13.6 / 13.8, 16.4 rocked); K-17 worse than v18 at reach 90 to 80 (20.6 to 23.1 at every setting); K-18 to 25.1 | 3: K-13 to K-16, K-19, K-22 to K-26 closed; K-17 closed only with the +2 mm top; K-11, K-12 partly (14.7 to 29.2) |
| 2. Support-free faces, overhangs and bridges | 3: teeth become 31 mm bridges, but the 36 degree rail flanks and the first-layer wedge lips stay, and the lip keeps a 1.8 mm flat ledge | 4: every face 45 degrees or a bridge held at both ends, island scan run; but the grip's seat is a bridged roof (its height is the bridge sag) | 5: overhang audit run on all parts; lips start 0.6 mm off the bed; the seat is the bed face on a top face |
| 3. Strength against 17 / 9 MPa | 1: lock 2.8 times over, hook leg and roof up to 2.6 and 3.0 times over | 3: best lock of the three (1.5 to 1.8 times over on one tooth), hook solved; grip body 1.21 to 1.36 over, sled up to 1.48 over | 3: hook solved, body solved at +2 mm; lock 1.6 to 3.2 times over because the 15 degree rake adds a pull-out force on the roots |
| 4. Fitting, adjusting, removing by hand | 4: measured tilt window 3.5 to 10.4 degrees, v18's motions | 3: release 4.24 degrees, but 0.71 mm of printed lip gap against 0.56 needed on a poor print; entry with the nose not checked | 4: tilted slide, removal and lowering paths swept clean; window 2.5 to 6.0 degrees |
| 5. Binding decisions and approved features | 5: nothing approved changes | 5: nothing approved changes | 4: crimp top and palm crest +2 mm (as far as K-17 needs; ledge, difference, slope kept) |
| 6. Simplicity and first-print risk | 4: 22 hunks, the build and all its checks run | 3: `main()` left describing v18; five new mechanisms at once | 4: one tooth row; full diff; `main()` checks skipped |
| 7. Conflicts with the other areas | 3: nose, 88 mm bar and rib end not treated | 4: written against the fixed frame, the nose, the bar and the rib end | 3: the +2 mm reaches the frame and the palm; section 8b treats the nose, the bar and the rib end |
| **Total** | **22** | **25** | **26** |

### Choice: PF (print first) is the base

- Its rail and rib section (45 degree flanks from Z 11.4 to 13.6, then a vertical head) puts the notch floor above
  the flanks, so every land keeps the full 58 mm at its root. RP's flanks run up to Z 15.0 and cut its land root to
  53.6 mm.
- Its grip sits with its bed face on the sled deck (a printed top face on a printed bottom face). RP's seat is a
  bridged roof on the land tops, so the tooth engagement would follow the bridge sag.
- Its hook (four ridges on the two inner legs, opposing pushes, tips 0.6 mm off the bed, tapered free lift) is the
  better-printing form of the idea RP also reached, and its paths were swept.
- It is the only one that closes K-17, and it supplied a complete diff.

Not kept from PF: the single tooth row and the 15 degree rake. Both are replaced by the judge's lock (section 2.1),
because none of the three reaches 9 MPa across layers and PF's rake makes it worse.

## 2. Final design

Built once as `v19\review\panel\work\sled_grips_judge\cad\jbuild.py` (sled, grip, and a stand-in for the frame's
channel and palm walls) and measured with `measure1.py`, `measure2.py`, `measure3.py` in the same folder. Their
printed output is kept one folder up as `measure1_out.txt`, `measure2_out.txt`, `measure3_out.txt`, and the three
exported solids are in `v19\review\panel\work\sled_grips_judge\stl\` (`sled.stl`, `grip.stl`, `frame_proxy.stl`).

### 2.1 Concept

- **Sled.** PF's body: a flange with a 45 degree bevel that runs under a 45 degree guide lip, and a flat deck at
  Z 11.2. Three tracks stand on the deck on each half: a rib at X 0 and a rail at X +29 and at X -29. All three have
  the same kind of section: a neck, 45 degree flanks from Z 12.0 to 14.2, and a vertical head up to Z 17.6.
- **Lock (the judge's).** A rack. Six notches at 5 mm pitch are cut across all three heads of each half. The grip
  carries three teeth at the same pitch, across all three of its slots. At every one of the four settings all three
  teeth sit in notches. Tooth and land are buttress shaped: the two faces that carry the pull are vertical, and the
  two backs slope at 26.6 degrees from horizontal (2.0 mm along Y for each 1.0 mm of height). The tooth is therefore
  thickest at its root in the grip's roof (4.4 mm) and the land is thickest at its foot in the head (3.85 mm), which
  is where each one's bending moment is largest.
- **Why this removes the limit instead of accepting it.** A tooth that seats at one setting stands 5 mm further out
  at the next setting, where its own land was. So in one row, at every height where tooth and land overlap,
  tooth thickness + land thickness = 5 mm less the play (4.25 mm here). v18 and the three proposals spend that
  4.25 to 4.5 mm as two near-rectangles (2.0 + 2.5, 2.0 + 2.25, 2.1 + 2.15), so each root is thin exactly where it
  is loaded. The sloped backs give the same 4.25 mm to the tooth at the top of the overlap and to the land at the
  bottom. The result, with one tooth alone carrying 1000 N: 5.5 MPa in the tooth and 6.3 MPa in the land when the
  grip sits level, 7.6 and 8.7 MPa at the largest rock the hook allows. The target is 9. These are by the panel's
  formula, which has no friction on the tooth faces; section 2.7 has one row with it.
- **Height.** The grip top and crimp top rise 2.0 mm, as in PF. PF put the 2 mm into a thicker roof. Here it goes
  into taller heads and taller legs: the notch stays above the flanks, the sled keeps a deep section under the
  notches (K-18) and the grip body gets a taller section (K-17).
- **Hook.** PF's four lips on the two inner legs, one on each face, so the sideways pushes on each leg cancel. The
  free lift is 0.9 mm over the first 5 mm from the tail (the part that carries the load) and opens to 1.7 mm over
  the next 6 mm (so the grip can tilt about its tail). The flanks are 0.6 mm higher than PF's, which makes the root
  of each lip 2.5 mm high instead of 1.9.
- **Seat.** The grip's bed face sits on the sled deck. Nothing else touches when no pull is applied: 0.6 mm over the
  land tops, 0.75 mm under the tooth tips at the loaded corner.
- **From hands_table, carried in full.** The 25 mm stop nose (base to local Y +32), the 88 mm bar with rounded ends
  and 45 degree end undersides, the rib ended at Y 55.0. They are set on the 20.8 deck (section 5). The two rails
  stay 1 mm short, at Y 54.0, as in v18: their ends face hands_table's stop strips on the palm wall.
- **Guide lip and flange.** PF's 45 degree lip underside and bevelled flange (K-13); the frame's new channel
  section is in section 5.

### 2.2 Parameters

Line numbers are v18's `build.py`. "No longer read" means the new functions do not use the name; the builder
deletes it or leaves it.

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| `sled_deck_top_z_mm` (`build.py:19`) | 11.0 | 11.2 | the grip's bed face seats on the deck | K-15 |
| `dovetail_top_z_mm` (`build.py:40`; typed 15.5 at `build.py:167`) | 15.5 | 17.6 | taller rail head: 1.0 mm of tooth engagement above a notch that stays 1.6 mm above the flanks; 12.2 above the sled's bed face, on the 0.2 grid | K-11, K-12, K-18, K-31 |
| `index_rib_top_z_mm` (`build.py:51`) | 15.0 | 17.6 | the rib and both rails now carry the same lands (the code asserts the two names are equal) | K-11, K-12 |
| `index_notch_floor_z_mm` (`build.py:51`) | 13.0 | 15.8 | foot of the notch (the fill and the sloped back meet at Z 15.817) | K-12, K-19 |
| `index_channel_roof_z_mm` (`build.py:51`) | 16.0 | 18.2 | 0.6 mm over the land tops | K-15 |
| `hook_roof_z_mm` (`build.py:43`) | 16.6 | 18.2 | groove roofs level with the channel roof, so each tooth runs across all three slots (asserted equal) | K-10, K-11 |
| `hold_base_top_z_mm` (`build.py:20`) | 18.8 | 20.8 | grip body section: I 2552 against 1292 mm4 | K-17 |
| `crimp_top_z_mm` (`build.py:22`) | 28.8 | 30.8 | follows the deck: the crimp ledge stays 10.0 | K-17 |
| `palm_actual_max_z_mm` (`build.py:64`) | 33.8 | 35.8 | frame and hands_table: keeps the 5 mm crimp-to-palm difference | K-17 |
| `hold_base_length_mm` (`build.py:20`) | 52.0 | 77.0, derived as `stop_nose_local_y_mm - hold_tail_inner_y_mm` | hands_table's nose | K-35 |
| `crimp_width_mm` (`build.py:22`; typed -39, 39 at `build.py:200` and `:214`) | 78.0 | 88.0, read by `crimp_bar()` | hands_table | K-40 |
| `guide_lip_bottom_z_mm` (`build.py:19`) | 9.9 | 7.4, with a new meaning: the Z at which the lip's 45 degree underside leaves the lower channel wall | support-free lip | K-13 |
| `index_positions_mm` (`build.py:40`) | [20, 25, 30, 35, 40, 45] | no longer read; `notch_positions()` gives 25, 30, 35, 40, 45, 50 | one notch for each tooth at each setting | K-11 |
| `index_teeth_local_y_mm`, `index_tooth_heights_mm`, `index_tooth_width_mm`, `index_tooth_fit_mm`, `index_tooth_half_x_mm` (`build.py:49`, `:50`) | [-20, -30], [2.0, 1.0], 2.0, 0.25, 15.0 | no longer read | replaced by the `v19_tooth_*` and `v19_fit_*` names | K-10, K-11, K-23 |
| `hook_local_y0_mm`, `hook_local_y1_mm`, `hook_lip_drop_mm` (`build.py:43`) | -46.0, -34.0, 0.55 | no longer read | replaced by the `v19_lip_*` names | K-14 |
| `stop_nose_local_y_mm`, `deck_chamfer_mm`, `rib_end_y_mm`, `centre_mark_half_x_mm`, `crimp_end_plan_radius_mm`, `crimp_end_top_radius_mm` (hands_table's new names) | none | 32.0, 0.8, 55.0, 40.27, 3.0, 2.0 | as hands_table set them | K-35, K-40, K-41, K-43, K-44 |
| `v19_rail_end_y_mm` (new; typed 54 at `build.py:175`) | 54 | 54.0 | unchanged: the rail ends stay 0.5 mm short of hands_table's stop strips when the bare sled is parked | K-45 |
| `v19_bed_relief_mm` (new) | none | 0.4 | 0.4 x 45 degree relief on every bed edge that is a fit: sled bottom, grip bottom, the three slot mouths | K-25 |
| `v19_flange_edge_top_z_mm`, `v19_flange_bevel_top_x_mm` (new) | flat flange top at 9.4 | 7.334, 42.0 | vertical flange edge to Z 7.334, then a 45 degree bevel to X 42.0 at the deck: 0.40 mm normal to the lip | K-13 |
| `v19_rail_x_mm` (new; typed 29 at `build.py:175`) | 29 | 29.0 | unchanged | - |
| `v19_rail_neck_half_mm`, `v19_rail_head_half_mm` (new; typed 4 and 7 at `build.py:167`) | 4.0, 7.0 | 4.8, 7.0 | 45 degree flank in place of 36 degrees | K-26 |
| `v19_rib_neck_half_mm`, `v19_rib_head_half_mm` (new; typed 15 at `build.py:176`) | 15.0 (plain rib) | 12.8, 15.0 | the rib gets the same flanks, for the two lips in the channel | K-14 |
| `v19_rail_flank_z_mm` (new) | 10.8 to 13.0 | [12.0, 14.2] | flank 2.2 wide and 2.2 high; both heights on the 0.2 grid; 0.6 higher than PF's so the lip root under it is 2.5 high | K-14, K-26, K-31 |
| `v19_rail_end_chamfer_mm` (new) | none | 1.0 | plan lead-in on the end corners of the heads; the top end edge stays square | K-32, K-41 |
| `v19_tooth_face_local_y_mm` (new) | teeth centred at -20 and -30 | [-15.0, -20.0, -25.0] (the loaded faces) | three teeth at the notch pitch; the front one as far out as the rail ends allow at hold 65, setting 75 (its land is 3.65 thick on the rails, 4.65 on the rib) | K-11 |
| `v19_tooth_tip_mm`, `v19_tooth_tip_z_mm`, `v19_tooth_back_slope` (new) | 2.0 thick, tips at 13.0 and 14.0, square | 1.2, 16.6, 2.0 | buttress tooth: 1.2 at the tip, 3.2 at the land top level, 4.4 at the roof | K-11 |
| `v19_tooth_root_fill_mm` (new) | none | 0.3 | 45 degree fill at the loaded-face root, kept 0.3 above the land top for bridge sag | K-19 |
| `v19_fit_loaded_mm`, `v19_fit_back_mm` (new) | 0.25, 0.25 | 0.35, 0.40 | 0.75 mm of play along the pull in CAD | K-23 |
| `v19_notch_fill_mm` (new) | none | 0.4 | 45 degree fill at the foot of each loaded land face | K-19 |
| `v19_groove_half_mm` (new; typed 7.3 at `build.py:195`) | 7.3 | 7.4 | 0.40 mm per side on the rail heads | K-24 |
| `v19_channel_half_mm` (new; typed 15.5 at `build.py:197`) | 15.5 | 15.4 | 0.40 mm per side on the rib head | K-24 |
| `v19_slot_local_y_mm` (new; typed -46, 8 at `build.py:197`) | -46 to 8 | [-46.0, 8.0] | hands_table: slots end at local 8, solid nose beyond | K-35 |
| `v19_lip_out_mm` (new) | 0.89 of overlap | 1.4 (1.0 of overlap under the flank) | lip rooted on a vertical wall | K-14 |
| `v19_lip_local_y_mm` (new) | -46 to -34 | [-45.0, -40.0, -34.0] | constant lift from -45 to -40, taper to -34 | K-14, K-22 |
| `v19_lip_free_lift_mm` (new) | 1.151 | [0.9, 1.7] | 0.9 carries the load and limits the rock; 1.7 lets the grip tilt | K-16, K-22 |
| `v19_nose_chamfer_mm` (new) | none | 3.0 | top edge of the stop face | K-35 |
| `v19_corner_fill_mm` (new) | none | 0.4 | 45 degree fills in the roof corners of the inner legs | K-19 |
| `v19_centre_mark_mm` (new; typed .35 and 19.1 at `build.py:180`) | 0.7 wide, 0.3 high | [1.2, 0.4] | two perimeters and two layers | K-30, K-31 |

### 2.3 New and changed features

Positions are in the assembly frame for the +Y half (player B); the -Y half is the same turned 180 degrees about Z.
Grip positions are in local Y, with Z as in the assembly.

**Sled** (one part, 91.738 x 110.0 x 13.8 mm, Z 5.4 to 19.2)

| feature | dimensions and position |
|---|---|
| Body | 91.738 x 110.0, plan corner radius 3. Bottom at Z 5.4 with a 0.4 x 45 degree relief all round (this is also the bed-edge relief on the bottom end edges). Vertical edge at X +/-45.869 from Z 5.8 to 7.334, then a 45 degree bevel to X +/-42.0 at Z 11.2. Deck flat at Z 11.2 from X -42 to 42 |
| Rib and rails | Rib at X 0: neck X +/-12.8, head X +/-15.0. Rails at X +/-29: neck +/-4.8, head +/-7.0 about the rail centre. On each half the rib runs from Y 4.0 to 55.0 (flush with the sled end face) and the rails from Y 4.0 to 54.0. Neck from Z 10.8 (0.4 inside the body) to 12.0; 45 degree flanks from Z 12.0 to 14.2; vertical head to Z 17.6 |
| Head ends | 1.0 x 45 degree plan chamfer on the two vertical end edges of each head (rib at Y 55.0, rails at Y 54.0). The top end edges are left square: a tooth that is one notch too far out lands on the end land, which is what stops a grip seating past hold 65 (setting 75) |
| Notches | Six on each half, cut across X -37 to 37 (all three heads). For a tooth face at Y_t = 25, 30, 35, 40, 45, 50: the loaded land face is vertical at Y_t + 0.35 from Z 16.2 to 17.6; a 0.4 x 45 degree fill runs from its foot down to the notch bottom at (Y_t - 0.033, Z 15.817); the back runs from there up to (Y_t - 3.6, Z 17.6) at 2.0 along Y per 1.0 of height |
| Lands | Five between the notches plus the end land. Each is 1.05 thick at its top (Z 17.6), 3.05 at Z 16.6, 3.85 at Z 16.2 (measured, `measure1.py`); bearing width 58.0 (rib 30 + rails 14 + 14). The end land runs from Y 50.35 to 54.0 on the rails (3.65 thick, with a vertical end face) and to 55.0 on the rib (4.65), measured. It is loaded only at setting 75, by the front tooth |
| Centre bridge | v18's: X +/-40.7725, Y -4 to 4, top Z 18.8 |
| Centre mark | X -40.27 to 40.27, Y -0.6 to 0.6, Z 18.8 to 19.2 |
| Removed | the tail recesses (`tail_recess()`), the v18 notches (`index_notches()`), the 36 degree rail flanks |

**Grip** (two identical parts, 88.0 x 77.0 x 19.6 mm, Z 11.2 to 30.8)

| feature | dimensions and position |
|---|---|
| Base | 80 wide (X +/-40), local Y -45 to +32, plan corner radius 2, Z 11.2 to 20.8. 0.4 x 45 degree relief on the bottom edge, 0.8 x 45 degree chamfer on the top edge |
| Stop nose | the base from local Y 8 to 32, solid (section 767.2 mm2, measured). Stop face at local 32: flat from Z 11.6 to 17.8, then a 3.0 x 45 degree chamfer to the deck at local 29 |
| Slots | Channel X +/-15.4; grooves X 21.6 to 36.4 and -36.4 to -21.6. All three run from the tail (open) to local Y 8, with the roof at Z 18.2 and a 0.4 x 45 degree relief on their mouths at the bed. Inner legs X 15.4 to 21.6 (6.2 thick); outer legs X 36.4 to 40.0 (3.6 thick) |
| Teeth | Three, with their loaded (outboard) faces vertical at local Y -15, -20, -25, across all three slots and 0.2 into the slot walls (bearing width 60.4). Tip 1.2 thick at Z 16.6; back sloped at 2.0 along Y per 1.0 of height, so 3.2 thick at Z 17.6 and 4.4 at the roof; 0.3 x 45 degree fill at the loaded-face root (Z 17.9 to 18.2) |
| Hook lips | Four: on the channel walls at X +/-15.4, pointing at the rib neck, and on the groove walls at X +/-21.6, pointing at the rail necks. Each stands 1.4 out of its wall. Its 45 degree top face lies 0.9 mm below the flank from local Y -45 to -40 and falls to 1.7 mm below at local -34. On the first 5 mm the tip is at Z 12.3 (1.1 above the bed), the underside runs at 45 degrees down to the bed 0.3 mm from the wall, and the root on the wall is 2.5 high (Z 11.2 to 13.7) |
| Roof corner fills | 0.4 x 45 degrees in the four roof corners of the two inner legs, local Y -44.6 to 6.6 |
| Crimp bar | hands_table's: X +/-44, local Y -7 to 7, from Z 20.5 (0.3 inside the deck) to 30.8; top edges radius 2; plan corner radius 3; top end radius 2; end undersides rising at 45 degrees from X +/-39.5 at Z 20.5 to X +/-44 at Z 25.0. The bar meets the deck square (v18's 0.5 radius at the root left a 0.2 mm crevice) |
| Finger face root | 1.0 x 45 degree fill at local Y -8 to -7, X +/-39 |
| Removed | the two v18 teeth, the wedge lips in the grooves, the 7.3 grooves, the terminal face at local 7 as the stop |

Clearances in CAD, all measured on the build (`measure1.py`): the grip on the sled has 0.35 mm to the loaded faces
and 0.40 mm behind the teeth, 0.40 mm per side, and 0.9 mm of lift at the tail; the sled in the channel has 0.50 mm
per side and 0.57 mm of lift (0.40 normal to the 45 degree faces).

### 2.4 `build.py` edits

The functions below are the ones that were built and measured (`jbuild.py`). They use `build.py`'s own helpers
(`rr`, `end`, `at_hold`, `box`, `prism_x`, `prism_y`, `prism_z`, `union_all`, `fillet_pts`, `Manifold`) and need
`rrect_pts` added to the `cadlib` import.

**(a) In the `P` dict.** Change the existing values, and add the new names:

```python
# existing names, v19 values
sled_deck_top_z_mm=11.2, guide_lip_bottom_z_mm=7.4,
hold_base_top_z_mm=20.8, crimp_width_mm=88.0, crimp_top_z_mm=30.8,
dovetail_top_z_mm=17.6, index_rib_top_z_mm=17.6, index_notch_floor_z_mm=15.8,
index_channel_roof_z_mm=18.2, hook_roof_z_mm=18.2,
palm_actual_max_z_mm=35.8,
# names hands_table introduced (same values)
stop_nose_local_y_mm=32.0, deck_chamfer_mm=0.8, rib_end_y_mm=55.0, centre_mark_half_x_mm=40.27,
crimp_end_plan_radius_mm=3.0, crimp_end_top_radius_mm=2.0,
# new, sled_grips
v19_bed_relief_mm=0.4,
v19_flange_edge_top_z_mm=7.334, v19_flange_bevel_top_x_mm=42.0,
v19_rail_x_mm=29.0, v19_rail_neck_half_mm=4.8, v19_rail_head_half_mm=7.0,
v19_rib_neck_half_mm=12.8, v19_rib_head_half_mm=15.0, v19_rail_flank_z_mm=[12.0,14.2],
v19_rail_end_y_mm=54.0, v19_rail_end_chamfer_mm=1.0,
v19_tooth_face_local_y_mm=[-15.0,-20.0,-25.0], v19_tooth_tip_mm=1.2, v19_tooth_tip_z_mm=16.6,
v19_tooth_back_slope=2.0, v19_tooth_root_fill_mm=0.3,
v19_fit_loaded_mm=0.35, v19_fit_back_mm=0.40, v19_notch_fill_mm=0.4,
v19_groove_half_mm=7.4, v19_channel_half_mm=15.4, v19_slot_local_y_mm=[-46.0,8.0],
v19_lip_out_mm=1.4, v19_lip_local_y_mm=[-45.0,-40.0,-34.0], v19_lip_free_lift_mm=[0.9,1.7],
v19_nose_chamfer_mm=3.0, v19_corner_fill_mm=0.4, v19_centre_mark_mm=[1.2,0.4],
```

After the dict:

```python
P['hold_base_length_mm']=P['stop_nose_local_y_mm']-P['hold_tail_inner_y_mm']
assert P['dovetail_top_z_mm']==P['index_rib_top_z_mm'] and P['index_channel_roof_z_mm']==P['hook_roof_z_mm']
```

**(b) `win_travel` (`build.py:75`).** The stop is the nose end, not the terminal face:

```python
def win_travel(hp): return P['palm_front_y_mm']-(hp+P['stop_nose_local_y_mm'])
```

**(c) Delete** `hook_female_profile`, `index_teeth`, `tail_recess`, `index_notches`, `female_rail_profile`
(`build.py:142` to `:170`) and the `tail_recess_*` entries of `P`. **Replace** `male_rail_profile`, `sled` and
`cartridge` (`build.py:166` to `:201`) with the functions in (d) and (e).

**(d) Sled.**

```python
def sled_body():
    """Flange with a 0.4 x 45 bed relief all round, a vertical edge to Z 7.334 and a 45 degree bevel to the deck."""
    L=P['sled_length_mm'];r=P['v19_bed_relief_mm'];W=P['sled_base_width_mm'];e=P['v19_flange_edge_top_z_mm']
    z0=P['sled_bottom_z_mm'];dt=P['sled_deck_top_z_mm'];wt=2*P['v19_flange_bevel_top_x_mm']
    s=lambda w,l,rad,z:rr(w,l,rad,z,z+0.001)
    return Manifold.batch_hull([s(W-2*r,L-2*r,3-r,z0),s(W,L,3,z0+r),s(W,L,3,e),s(wt,L,3,dt-0.001)])

def male_rail_profile(x):
    n=P['v19_rail_neck_half_mm'];h=P['v19_rail_head_half_mm'];z0,z1=P['v19_rail_flank_z_mm'];top=P['dovetail_top_z_mm']
    return [(x-n,10.8),(x+n,10.8),(x+n,z0),(x+h,z1),(x+h,top),(x-h,top),(x-h,z1),(x-n,z0)]

def rib_profile():
    n=P['v19_rib_neck_half_mm'];h=P['v19_rib_head_half_mm'];z0,z1=P['v19_rail_flank_z_mm'];top=P['index_rib_top_z_mm']
    return [(-n,10.8),(n,10.8),(n,z0),(h,z1),(h,top),(-h,top),(-h,z1),(-n,z0)]

def notch_positions():
    """Sled Y (on the +Y half) of the tooth faces at every setting: one notch for each."""
    return sorted({hp+y for hp in P['hold_positions_mm'] for y in P['v19_tooth_face_local_y_mm']})

def notch_profile_yz(yt):
    """(Y,Z) section of one notch. The loaded land face (outboard side of the notch) is vertical, with a
    0.4 x 45 fill at its foot; the other side is parallel to the tooth's sloped back."""
    k=P['v19_tooth_back_slope'];tz=P['v19_tooth_tip_z_mm'];fz=P['index_notch_floor_z_mm'];f=P['v19_notch_fill_mm']
    face=yt+P['v19_fit_loaded_mm'];top=P['index_rib_top_z_mm']+0.5
    c=yt-P['v19_tooth_tip_mm']-P['v19_fit_back_mm']+k*tz;back=lambda z:c-k*z
    if back(fz)<face-f:return [(back(fz),fz),(face-f,fz),(face,fz+f),(face,top),(back(top),top)]
    zi=(c-(face-f)+fz)/(1+k)                         # the sloped back meets the fill: V bottom
    return [(back(zi),zi),(face,fz+f),(face,top),(back(top),top)]

def sled():
    ye=P['rib_end_y_mm'];yr=P['v19_rail_end_y_mm'];rx=P['v19_rail_x_mm'];cm=P['centre_mark_half_x_mm'];mw,mh=P['v19_centre_mark_mm']
    rh=P['v19_rail_head_half_mm'];bh=P['v19_rib_head_half_mm'];c=P['v19_rail_end_chamfer_mm'];top=P['index_rib_top_z_mm']
    bits=[sled_body()]
    for sign in (-1,1):
        for x in (-rx,rx):bits.append(end(prism_y(male_rail_profile(x),4,yr),sign))
        bits.append(end(prism_y(rib_profile(),4,ye),sign))
    bits.append(box(-40.7725,40.7725,-4,4,10.8,18.8))
    bits.append(box(-cm,cm,-mw/2,mw/2,18.7,18.8+mh))
    m=union_all(bits)
    for sign in (-1,1):
        for yt in notch_positions():m-=end(prism_x(notch_profile_yz(yt),-37,37),sign)
        # plan lead-in on the end corners of the rail and rib heads (the top edge stays square: it blocks a fifth seat)
        for x0,h,y1 in ((-rx,rh,yr),(rx,rh,yr),(0.0,bh,ye)):
            for s in (-1,1):
                xc=x0+s*h
                m-=end(prism_z([(xc-s*c,y1+0.01),(xc+s*0.01,y1+0.01),(xc+s*0.01,y1-c)],P['sled_deck_top_z_mm'],top+1),sign)
    return m
```

**(e) Grip.**

```python
def tooth_profile_yz(y):
    """(Y,Z) section of one tooth, grip-local. Loaded face vertical at y, with a small 45 degree fill at its
    root (kept 0.3 above the land tops for bridge sag); back sloped; hangs from the roof."""
    k=P['v19_tooth_back_slope'];t=P['v19_tooth_tip_mm'];tz=P['v19_tooth_tip_z_mm'];r0=P['index_channel_roof_z_mm']
    f=P['v19_tooth_root_fill_mm'];rz=r0+0.05
    return [(y-t,tz),(y,tz),(y,r0-f),(y+f,r0),(y+f,rz),(y-t-k*(rz-tz),rz)]

def lip_section(wall,side,neck,lift):
    """(X,Z) section of a hook lip standing on the slot wall at X=wall and pointing along side (+1 or -1) at the
    neck face at X=neck. Its 45 degree top face lies `lift` below the rail or rib flank."""
    out=P['v19_lip_out_mm'];z0=P['v19_rail_flank_z_mm'][0];bed=P['hold_base_bottom_z_mm']
    tip=wall+side*out;zt=z0+abs(neck-tip)-lift;top=(wall,zt+out);we=wall-side*0.3   # 0.3 into the leg
    if zt>=bed:
        lo=max(bed,zt-out);return [(tip-side*(zt-lo),lo),(we,lo),(we,zt+out),top,(tip,zt)]
    return [(tip-side*(bed-zt),bed),(we,bed),(we,zt+out),top]

def hook_lips():
    """Four lips, one on each face of the two inner legs: constant free lift from ya to yb, tapering to yc."""
    ya,yb,yc=P['v19_lip_local_y_mm'];l0,l1=P['v19_lip_free_lift_mm'];out=[]
    ch=P['v19_channel_half_mm'];g=P['v19_groove_half_mm'];rx=P['v19_rail_x_mm']
    rn=P['v19_rib_neck_half_mm'];n=P['v19_rail_neck_half_mm']
    for wall,side,neck in ((ch,-1,rn),(-ch,1,-rn),(rx-g,1,rx-n),(-(rx-g),-1,-(rx-n))):
        out.append(prism_y(lip_section(wall,side,neck,l0),ya,yb))
        a=prism_y(lip_section(wall,side,neck,l0),yb-0.01,yb);b=prism_y(lip_section(wall,side,neck,l1),yc-0.01,yc)
        out.append(Manifold.batch_hull([a,b]))
    return out

def crimp_bar():
    """hands_table's 88 mm bar (45 degree underside past the base, rounded ends), set on the v19 deck."""
    hw=P['crimp_width_mm']/2;rp=P['crimp_end_plan_radius_mm'];rt=P['crimp_end_top_radius_mm']
    z0=P['hold_base_top_z_mm']-0.3;zt=P['crimp_top_z_mm']
    bw=P['hold_base_width_mm']/2-P['deck_chamfer_mm']+0.3   # where the deck chamfer is 0.3 below the deck
    profile=fillet_pts([(-7,z0),(7,z0),(7,zt),(-7,zt)],[0,0,2,2],n=12)   # square at the deck: no crevice at the root
    bar=prism_x(profile,-hw,hw)
    under=prism_y([(-hw,z0+hw-bw),(-bw,z0),(bw,z0),(hw,z0+hw-bw),(hw,zt+10),(-hw,zt+10)],-10,10)
    plan=prism_z(rrect_pts(2*hw,14,rp,n=8),0,zt+10)
    ends=prism_y(fillet_pts([(-hw,0),(hw,0),(hw,zt),(-hw,zt)],[0,0,rt,rt],n=8),-10,10)
    return bar^under^plan^ends

def cartridge():
    y0=P['hold_tail_inner_y_mm'];y1=P['stop_nose_local_y_mm'];W=P['hold_base_width_mm'];L=y1-y0;yc=(y0+y1)/2
    bed=P['hold_base_bottom_z_mm'];top=P['hold_base_top_z_mm'];r=P['v19_bed_relief_mm'];c=P['deck_chamfer_mm']
    s=lambda d,z:rr(W-2*d,L-2*d,2-d,z,z+0.001,y=yc)
    m=Manifold.batch_hull([s(r,bed),s(0,bed+r),s(0,top-c),s(c,top-0.001)])
    # nose end: 45 degree chamfer on the top edge of the stop face
    n=P['v19_nose_chamfer_mm']
    m-=prism_x([(y1-n-0.01,top+0.01),(y1+0.01,top-n-0.01),(y1+0.01,top+0.01)],-W/2-1,W/2+1)
    # slots for the rib and the two rails, open at the tail, ending at local Y 8, with a bed-side relief
    sy0,sy1=P['v19_slot_local_y_mm'];rz=P['index_channel_roof_z_mm'];ch=P['v19_channel_half_mm'];g=P['v19_groove_half_mm']
    rx=P['v19_rail_x_mm'];slots=[(-ch,ch),(rx-g,rx+g),(-rx-g,-rx+g)]
    for x0,x1 in slots:
        m-=box(x0,x1,sy0,sy1,bed-1,rz)
        m-=prism_y([(x0-r,bed-0.01),(x1+r,bed-0.01),(x1,bed+r),(x0,bed+r)],sy0,sy1)
    # three teeth across all three slots, 0.2 into the slot walls
    for y in P['v19_tooth_face_local_y_mm']:
        for x0,x1 in slots:m+=prism_x(tooth_profile_yz(y),x0-0.2,x1+0.2)
    # hook lips and 45 degree fills in the roof corners of the two inner legs
    for lip in hook_lips():m+=lip
    f=P['v19_corner_fill_mm']
    for wall,side in ((ch,-1),(-ch,1),(rx-g,1),(-(rx-g),-1)):
        we=wall-side*0.3
        m+=prism_y([(we,rz-f),(wall,rz-f),(wall+side*f,rz),(wall+side*f,rz+0.3),(we,rz+0.3)],sy0+1.4,sy1-1.4)
    m+=crimp_bar()
    # 1 x 45 fill at the root of the finger face
    m+=prism_x([(-8.0,top-0.01),(-6.99,top-0.01),(-6.99,top+1.0)],-W/2+1,W/2-1)
    return m
```

This `cartridge()` and `crimp_bar()` replace hands_table's versions of the same two functions: they carry its
nose, bar and deck chamfer, so its `chamfer_top_edges` call on the grip is not needed.

**(f) Sweep helpers (`build.py:207` to `:230`).** `cartridge_sweep_y` and `sled_sweep_y` rebuild v18's shapes by
hand (7.3 grooves, v18 teeth, a 78 mm bar). Replace their bodies with a stepped union of the real part, which is
what the judge's path checks used:

```python
def stepped_sweep_y(m,span,step=0.5):
    n=max(1,int(math.ceil(abs(span)/step)))
    return union_all([m.translate([0,span*i/n,0]) for i in range(n+1)])
def cartridge_sweep_y(span): return stepped_sweep_y(cartridge(),span)
def sled_sweep_y(span): return stepped_sweep_y(sled(),span)
```

These two were not run inside `build.py` (section 7).

**(g) Frame, guide lip (`build.py:111`; line 244 of frame_seam's copy).** One line changes:

```python
zw=P['guide_lip_bottom_z_mm'];zt=zw+(lower-upper)          # 7.4 and 12.4965
lip=prism_y([(upper,zt),(upper,P['guide_top_z_mm']),(outer,P['guide_top_z_mm']),(outer,zw),(lower,zw)],-guide_end,guide_end)
```

`build.py:112` mirrors `lip` for the other side, so nothing else in the loop changes. The matching change to
`seam_mouth()` is in section 5.

**(h) What `main()` still reads.** `main()` calls `index_teeth()` at `build.py:494`, the two sweeps at `:422`,
`:423`, `:443`, `:449`, `:450`, and reads `hold_terminal_face_local_y_mm` as the stop face at `:256`, `:538`,
`:563`. Those checks describe v18's lock and stop. They belong to docs_checks; until they are rewritten, export
with the early return hands_table added (`V19_EXPORT_ONLY`).

### 2.5 Printing

Overhangs, bridges and bed contact were measured on the meshes (`measure3.py`: every downward face flatter than
45 degrees, off the bed, listed by height). No slicer was run.

| | sled | grip (each) |
|---|---|---|
| Orientation | as modelled: bottom face (Z 5.4) on the bed | as modelled: bed face (Z 11.2) on the bed, bar up |
| Bed contact | 9924.6 mm2 (measured) | 2768.7 mm2 (measured) |
| Supports | none | none |
| Steepest overhang that is not a bridge | 45 degrees: the flanks of the rib and rails, and the bottom relief (2096 mm2 at 45 degrees; nothing flatter, measured) | 45 degrees: lip undersides, roof corner fills, tooth root fills, bar end undersides, bottom reliefs (502 mm2 at 45 degrees, measured) |
| Bridges | none | (1) three tooth tips at Z 16.6 (5.4 above the bed): strips 1.2 wide across each slot, 217 mm2. (2) the tooth backs, 26.6 degrees from flat, 646 mm2: each layer adds one line 0.4 mm further back, bridged from slot wall to slot wall. (3) the three slot roofs at Z 18.2 (7.0 above the bed), 2290 mm2. Every bridged line runs along X and is anchored in a leg at both ends |
| Longest bridge | none | 30.8 mm (channel); 14.8 mm (grooves). v18's was 31.0 |
| Bed-side relief | 0.4 x 45 degrees round the whole bottom | 0.4 x 45 degrees round the bottom and along both mouths of each slot |
| Brim or ears | none | none (a brim would have to be kept out of the slots) |
| Size, and margin on a 256 x 256 bed | 91.738 x 110.0 x 13.8 mm; 82.1 mm in X, 73.0 mm in Y | 88.0 x 77.0 x 19.6 mm; 84.0 mm and 89.5 mm |
| Mass at 1.27 g/cm3 | 119.5 g | 62.3 g |

Slicer settings for the sled and the grips:

- PETG, 0.4 mm nozzle, 0.2 mm layers, first layer 0.2 mm. Every flat height in section 2.3 is a whole number of
  0.2 mm layers above its own part's bed face (sled: 5.8 deck, 12.2 land top, 13.4 bridge top, 13.8 mark top;
  grip: 5.4 tooth tip, 7.0 roof, 9.6 deck, 19.6 bar top).
- Solid: 100 % infill, or enough perimeters that teeth, lands, lips, legs and roof are solid. The section values in
  section 2.7 are for solid sections.
- Bridges: full fan, 25 mm/s or slower, normal bridge flow. In the preview the tooth tips, the tooth backs and the
  roofs must be drawn across the slots (along X), leg to leg.
- Supports off. Elephant-foot compensation off, or at most 0.1 mm: the reliefs are sized for a 0.15 mm foot.
- Seam: aligned, and placed off the tooth faces and land faces (sled: on a flange corner; grip: on the nose end).

Fits as printed, for wall growth g of 0.05 / 0.10 / 0.15 mm per face (calculated from the CAD clearances; nothing
has been printed):

| fit | CAD | as printed |
|---|---|---|
| Rib and rail heads in the slots, per side | 0.40 | 0.30 / 0.20 / 0.10 |
| Tooth in notch along the pull, total play | 0.75 | 0.55 / 0.35 / 0.15 if growth acts level on all four faces; 0.43 / 0.10 / -0.22 if it acts square to the two sloped backs. Each 0.1 mm that the bridged lines of a tooth back sag takes 0.2 mm more. Below zero the teeth sit high on the sloped backs by half the shortfall, with no play (section 8, test 1) |
| Hook lip under the flank, free lift at the tail | 0.90 | 0.71 / 0.57 / 0.43 (two 45 degree faces growing square to themselves, plus 0.05 for layer steps) |
| Sled flange in the channel, per side | 0.50 | 0.40 / 0.30 / 0.20 |
| Sled bevel under the guide lip, square to the faces | 0.40 | 0.30 / 0.20 / 0.10 (0.42 / 0.28 / 0.14 of lift) |

### 2.6 Hand steps

These join the frame's steps (frame_seam_judge section 2.6): the frame is closed on the bare sled first and the
grips go in last. "Nose" is the grip's solid end, toward its own palm wall; "tail" is the slotted end, toward the
centre. The paths in steps A3 to A5, B2 to B4 and C3 were swept on the build (`measure2.py`, section 7).

**The fitting rule.** A grip goes on or comes off only while the other grip is at 90 or 85, or is off. The nose
makes the grip 77 mm long, and it needs 78 mm between the sled end and its palm wall. The sled can only make that
room by moving toward the other end, and the other grip's nose stops it after 29.787 mm (at 90), 24.787 (85),
19.787 (80) or 14.787 (75). Room left: 8.574 mm at 90, 3.574 at 85, none at 80 or 75 (measured).

**A. Fit a grip** (after the frame's assemble step 4; this replaces "fit the grips" in its step 5)

1. If the other grip is on, set it to 90 or 85 first (steps B).
2. Push the sled toward the other end until it stops (the bare sled stops on the palm wall; with a grip on, that
   grip's nose stops on its palm wall).
3. Hold the new grip bar up, tail toward the centre, nose 5 to 8 mm higher than the tail. Lower it between the
   sled end and your palm wall until the tail's bottom edge is at the level of the sled's deck, just outboard of
   the sled end.
4. Push it toward the centre, nose still up. The rib and the two rails enter the three slots (their end corners
   are chamfered to lead them in); the hook lips pass under the flanks.
5. Keep sliding to about where the grip will be used, then lower the nose. The three teeth drop into three
   notches and the base lies flat on the sled deck.
6. Slide the sled back to the centre (the centre mark between the frame's start pointers) and set the grip to its
   setting (steps B).

**B. Change a setting** (either grip, at any time, with the other grip anywhere)

1. Hands off both bars.
2. Lift the nose 5 to 8 mm, gently, until the hook stops it. Do not lever past the stop: the nose is a 15 to 1
   lever on the lips. (Clear window measured in CAD: 3.1 to 7.0 degrees, which is 4 to 9 mm at the nose end; at
   7.5 degrees the tail's top edge touches the centre bridge at setting 90.)
3. Slide the grip until the bar's finger face is at the setting tick on the guide wall (the ticks are
   hands_table's; they are true with the sled centred).
4. Lower the nose. Push the bar toward the palm wall until it stops (up to 0.75 mm): that is where it sits under
   a pull.
5. Check: the base lies flat on the deck, and a firm pull on the bar toward the palm wall does not move the grip
   along the sled.

The lock holds against the pull only. Pushed toward the centre, a grip clicks over the notches without being
lifted, 5 mm a click (the teeth ride up the sloped backs), until its tail meets the centre bridge just inside
setting 90. So a longer reach can be set with a push on the nose, and a nudge, or the jolt at the end of a round
on a grip nobody is holding, can also lengthen it. Players check the tick before each round (section 6,
decision 1).

**C. Remove a grip**

1. The other grip at 90 or 85, or off.
2. Push the sled toward the other end until it stops.
3. Lift the nose 5 to 8 mm and slide the grip toward its own palm wall until the tail has left the rails (36 to
   51 mm from its setting).
4. Lift it out.

**D. Open the frame** (before the frame's take-apart step 2)

1. Take off the grip at the end where the sled will park (steps C). The other grip may stay on, at any setting.
2. Push the sled fully to that end. Its bare end stops on the palm wall, and the sled is 1.787 mm clear of the
   seam.
3. Go on with the frame's take-apart steps 3 and 4: squeeze to unclick, lift the half that holds the sled 19 mm,
   slide the sled out of that half. The grip that stayed on comes out with the sled: its base (80 wide) is
   narrower than the upper channel (82.545), and its bar passes between the seam bosses (88 against 94).

**E. Put the sled in** (the frame's assemble step 3)

Either end first, rails up. The sled is the same both ways round. Its bevelled edges go under the guide lips from
the seam end.

### 2.7 Stresses at 1000 N

All are hand formulas (calculated) on sections measured on the build; no finite-element run. The lock rows use the
panel's formula, stress = 6 M / (b t^2), with the pressure spread evenly over the height where the faces overlap and
the thickness t sampled on the meshes every 0.02 mm of height (`measure2.py`); the figure given is the largest
along the root. F is the pull, z_f the height of the finger line (Z 25.8 to 28.3, that is 5.0 to 2.5 mm below the
crimp top), z_t the middle of the tooth band (Z 17.1), z_c the centroid of the section.

| section | load case | stress at 1000 N | layer direction | target | miss |
|---|---|---|---|---|---|
| Grip tooth root (b 60.4) | one tooth alone, grip level (overlap 1.0 mm) | 5.5 MPa, at Z 17.89 (foot of the root fill) | across | 9 | none |
| Grip tooth root | one tooth alone, at the largest rock the hook allows in CAD: 1.06 degrees at setting 90 to 1.50 at 75 (measured); overlap left 0.43 to 0.85 mm | 6.0 to 7.6 MPa (7.6 is the rear tooth at setting 90) | across | 9 | none |
| Sled land root (b 58.0) | one tooth alone, level | 6.3 MPa, at Z 16.2 (top of the foot fill) | across | 9 | none |
| Sled land root | one tooth alone, largest rock | 6.8 to 8.7 MPa (8.7 is the land that the rear tooth bears on at setting 90) | across | 9 | none |
| Sled end land (rib 30 x 4.65, rails 28 x 3.65) | setting 75 only, front tooth alone, largest rock, the load shared between rib and rails by stiffness (b t^3: rib 69 %) | rib 7.4; rails 5.6 MPa | across | 9 | none (9.0 to 10.7 if the rib part carried all of it) |
| Tooth and land | as printed (lip gap 0.43 to 0.71 instead of 0.9), one tooth alone, rocked | tooth 5.7 to 7.1; land 6.5 to 8.1 MPa | across | 9 | none |
| Tooth and land | three teeth, the worst carrying twice its even share (667 N), largest rock | tooth 5.1; land 5.8 MPa | across | 9 | none |
| Tooth and land, outer bound | the whole 1000 N as a line on the far edge of the overlap (tooth tip edge; land top edge). Not reached while the faces touch over their height | tooth 10.3; land 12.3 MPa | across | 9 | 1.3 and 3.3: in this bound the target is met up to 870 N and 730 N |
| Tooth and land, with friction on the faces (not in the panel's formula) | while the grip rocks, its teeth slide up the land faces under load. Friction 0.25 then adds 4 x 0.25 P / (b t) at each root: 3.8 MPa in the tooth (t 4.4) and 4.5 MPa in the land (t 3.85) for P = 1000 N | one tooth alone: 9.2 and 10.8 level, 11.3 and 13.2 at the largest rock. Three teeth, the worst at twice its even share (667 N), largest rock: 7.6 and 8.8 | across | 9 | one tooth alone at the largest rock: 2.3 and 4.2 (the target is then met up to 790 N and 680 N on one tooth). None while the three teeth share to within twice the even share |
| Tooth on land, bearing | one tooth alone: level (58 x 1.0 mm2); rear tooth at setting 90, rocked (58 x 0.43); three teeth rocked, shared (91.6 mm2) | 17.2; 40.1; 10.9 MPa | compression | none set | at 40 MPa the faces would bed in and pass load to the other two teeth |
| Grip body between bar and teeth (local Y -9): A 344.25 mm2, z_c 17.599, I 2552.0 mm4 (measured) | top fibre: F/A + F (z_f - z_c)(20.8 - z_c)/I | 13.2 to 16.3 MPa | in-plane | 17 | none |
| same section, bottom of the legs | F/A - F (z_f - z_c)(z_c - 11.2)/I | -17.7 to -23.9 MPa | in-plane, compression | 17 is a tension target (34 strength) | none in tension; compression 23.9 |
| Grip neck at local Y 7.5: A 343.93, z_c 17.598, I 2551.9 (measured) | at the win stop: F in compression from the stop face (centroid Z 14.7) | -10.2 MPa at the legs, +0.7 at the top | in-plane | 17 | none |
| Crimp bar root (88 x 14 mm) | F at 5.0 to 7.5 mm above the deck: 6 F h / (88 x 14^2) | 1.7 to 2.6 MPa | across | 9 | none |
| Sled at the bottom of a notch: A 759.85, z_c 9.976, I 6651.1, top fibre Z 15.82 (measured) | worst place: the empty notch at Y 25 with the grip at setting 75. M = F (z_t - z_c) + F (z_f - z_t)(55 - 24.96)/32.5 = 15.2 to 17.5 N m; stress = F/A + M (15.82 - z_c)/I | 14.6 to 16.7 MPa | in-plane | 17 | none (0.3 in hand at the top of the finger range) |
| Sled without a notch: A 863.09, z_c 10.781, I 10800.4, top Z 17.6 (measured) | inboard of the hook, full moment F (z_f - z_c) = 15.0 to 17.5 N m | 10.6 to 12.2 MPa | in-plane | 17 | none |
| Hook lip root on its wall (5.0 long, 2.5 high) | uplift R = F (z_f - z_t)/(55 - (hp - 42.5)): 183 to 236 N at setting 90, 268 to 345 N at 75. Per lip R/4, up to 86 N. Bending 6 (R/4)(0.9)/(5.0 x 2.5^2), less the direct push of the 45 degree face | bending alone 11.6 to 14.9 MPa; with the push 6.2 to 10.8 | in-plane | 17 | none |
| Hook lip root, at the win stop | the winner still pulls with F and the other hand is off, so the palm wall pushes back on the stop face. With that push spread evenly over the face (middle Z 14.7) the couple is F (z_f - 14.7) = 11.1 to 13.6 N m, against 8.7 to 11.2 in play. Uplift 234 to 286 N at setting 90, 342 to 418 N at 75; per lip up to 105 N. No friction on the stop face | bending alone 10.1 to 12.4 MPa at setting 90, 14.8 to 18.1 at 75 (with the push about 8 to 13). Inner leg 3.4; rail neck 7.2 (10.3 if only 7 mm of neck works) | in-plane (lip); across (leg, neck) | 17; 9 | 1.1 on the lip, in the bending-alone figure, at setting 75 with the highest finger line: there the target is met up to 940 N. 1.3 on the rail neck in its 7 mm figure. Friction of 0.25 on the stop face alone brings the uplift under 150 N at every setting, and a rocked grip bears high on the stop face, which shortens the couple (calculated; not measured) |
| Hook lip face | 86 N per lip on 5.0 x 1.41 mm2, square to the face | 17.2 MPa | compression | none set | - |
| Inner leg at the roof (6.2 thick) | two lips, 172 N, over 10 mm of leg (5 of lip and 5 of spread: assumed) | 2.8 MPa (5.5 with a factor of 2 for the corner, which has a 0.4 fill) | across | 9 | none |
| Rail neck at the deck (9.6 wide) | a rail is lifted on its inner flank only: 86 N up at 6.5 mm from the neck centre and 86 N sideways 2.5 mm above the deck, over 10 mm of neck (assumed) | 5.9 MPa (8.5 if only 7 mm of neck works) | across | 9 | none |
| Outer legs, groove roofs over them | no hook load: all four lips are on the inner legs | - | - | - | - |

Friction on the tooth faces is in one row only, as marked; every other lock row is without it. Not in these
figures at all: the jolt at the win stop, and what the frame adds by holding the sled down (section 7).

## 3. Clusters

Severity is the one the verification supported where the cluster was verified (K-11, K-12, K-14, K-17, K-19 to
K-22, K-24, K-25), otherwise the one in the cluster list.

| K-id | severity after verification | resolved | how, in one line |
|---|---|---|---|
| K-10 | critical | yes | Each tooth is a strip across a slot, 0.2 mm into both slot walls and into the roof: it starts as a bridge between two legs that stand on the bed, not in mid-air (the grip is one body; the tooth tips are the only flat faces at Z 16.6, measured) |
| K-11 | critical | yes, by the panel's formula | Buttress teeth, 1.2 thick at the tip and 4.4 at the roof, 60.4 wide, three in mesh at every setting: 5.5 MPa level and 7.6 at full rock with one tooth alone at 1000 N (v18: 67 to 100). Outside the panel's formula: with friction 0.25 on the faces one tooth alone at full rock would read 11.3, and 7.6 with the three teeth sharing (section 2.7); the print's sag is in section 7 |
| K-12 | critical | yes, by the panel's formula | Buttress lands, 1.05 thick at the top and 3.85 at the foot, 58 wide across the rib and both rails: 6.3 MPa level and 8.7 at full rock with one tooth alone (v18: 21 to 32). With friction 0.25 on the faces: 13.2 for one tooth alone at full rock, 8.8 with the three teeth sharing (section 2.7) |
| K-13 | major | yes | PF's lip: a 45 degree underside from Z 7.4 at the channel wall to Z 12.4965 at the lip edge, over a bevelled flange with 0.40 mm between them; no support. The frame's edit is in section 5 |
| K-14 | major | yes | Four lip ridges on the two inner legs only, rooted on vertical walls 2.5 high, 1.0 mm under 45 degree flanks, tips 1.1 above the bed: lip root 11.6 to 14.9 MPa in-plane, inner leg 2.8 across layers; outer legs and the roofs over them carry no hook load. One case reads over the target: at the win stop with the other hand off and no friction on the stop face, the lip root is 14.8 to 18.1 at setting 75 (section 2.7) |
| K-15 | major | yes | The seat is the grip's bed face on the deck at Z 11.2. Nothing else touches at rest: 0.6 over the lands, 0.75 under the tooth tips. Plays are set and measured: 0.35 + 0.40 along the pull, 0.40 per side, 0.9 of lift at the tail |
| K-16 | major | yes | The rock is 1.06 to 1.50 degrees in CAD (v18: 1.6 to 2.2) and less as printed. The lock is designed for the rocked state: the worst tooth keeps 0.43 mm of 1.0, three teeth keep 91.6 mm2 between them, and the roots stay under 9 MPa with one tooth alone |
| K-17 | major | yes | The 2 mm goes into taller legs under a 2.6 roof: A 344.25 mm2, I 2552.0 mm4 (v18: 301.5 and 1292). Top fibre 13.2 to 16.3 MPa at the full moment, against 17 |
| K-18 | major | yes | Heads 2.1 and 2.6 mm taller: at the bottom of a notch A 759.85, I 6651.1 (PF: 650.6 and 3485): 14.6 to 16.7 MPa at the worst notch and setting, against 17. The notch bottom is a 108 degree V with a 0.4 fill |
| K-19 | major | yes, for this area's corners | 45 degree fills at the loaded corners: notch foot 0.4, roof corners of the inner legs 0.4, finger-face root 1.0, tooth loaded-face root 0.3 (all that the 0.6 gap leaves after 0.3 for sag). The sloped backs meet their bases at 153 degrees, the lip top meets its wall at 135. The bar now meets the deck square. Seam sockets and thumb wings are other areas' |
| K-20 | minor | partly | The verification found no requirement beyond the 17 / 9 targets. Lock roots are at 5.1 to 5.8 MPa with three teeth sharing (under the reviewer's 6 to 7), but body and sled run at 13 to 16.7 in-plane at a full 1000 N pull, above the reviewer's 12 to 14 |
| K-21 | major | partly | The onset is not raised: by the judge's lever formula a pull 11 to 14 degrees above level starts to lift the nose without friction, 18 to 21 with friction 0.25 on the tooth faces (the same formula gives 12 to 15 and 18 to 20 for v18; the verification's own model gave 15.3 and 23.3). What changes is what follows: the nose stops a lifted grip on the palm wall with the bar still 25 mm from the wall, after 14.8 to 29.8 mm of slide when the sled is centred (off centre: section 6, decision 2). Raising the onset needs a hooked tooth face, which breaks K-11 and K-12: section 6, decision 2 |
| K-22 | major | yes | Clear tilt window in CAD 3.1 to 7.0 degrees (measured). As printed (calculated): the low edge is 3.1 to 4.3 degrees for 0 to 0.4 mm of tooth sag, the high edge 4.9 to 8.1 degrees for a lip gap of 0.43 to 0.71 over the 5 mm flat. A window is left in every case, 0.6 degrees wide in the worst. Moves toward the centre need no tilt |
| K-23 | major | yes | 0.35 + 0.40 = 0.75 mm along the pull in CAD (v18: 0.50): 0.55 / 0.35 / 0.15 as printed with level growth, 0.43 / 0.10 / -0.22 if the growth acts square to the sloped backs (calculated). If it closes, the teeth sit high on the sloped backs with no play, they do not jam; the adjustment is in section 8, test 1 |
| K-24 | major | yes | 0.40 mm per side in CAD on the rail heads and on the rib head (measured): 0.30 / 0.20 / 0.10 as printed |
| K-25 | major | yes | 0.4 x 45 degree relief on every bed edge that is a fit: sled bottom all round, grip bottom all round, both mouths of each slot. The lips start on their walls with their tips 1.1 mm above the bed |
| K-26 | minor | yes | Flanks at 45 degrees (were 36), on the 0.2 grid; nothing on the sled is flatter than 45 degrees (measured) |
| K-27 | minor | yes | With the sled centred the nose reaches the palm wall at hold 79.787, with 20 mm of tail still on the rails; the grip sits flat nowhere between 65.5 and 80 (measured) |
| K-28 | minor | yes | The tail recesses are deleted: the grip tilts about its tail edge on the flat deck |
| K-29 | minor | yes | By construction: the deck is one hull, necks start 0.4 inside the body, teeth, lips and fills overlap their walls by 0.2 to 0.3, the bar's underside starts where the deck chamfer ends; each part is one body (measured). No slicer preview was run |
| K-30 | minor | yes | Centre mark 1.2 wide and 0.4 high: two perimeters, two layers |
| K-31 | minor | yes | Sled: deck 5.8, flanks 6.6 and 8.8, land top 12.2, bridge 13.4, mark 13.8 above its bed face. Grip: 5.4, 7.0, 9.6, 19.6. The lip underside is now a slope that starts at Z 7.4 |
| K-32 | minor | yes | The fitting rule gives 8.574 or 3.574 mm of room (the first grip has a 113.6 mm window); the tail rests on the sled end while the nose is held up; the head ends are chamfered 1.0 in plan; the path was swept clean (measured) |
| K-33 | minor | partly | By the panel's formulas every section is at or under half the low-end strength at 1000 N, and nothing is loaded at rest. Heat (68 to 71 C) stays a rule for the documents |
| K-34 | minor | partly | Teeth are 5.4 mm up inside the slots and the lips are inside them too: a dropped grip lands on its base, bar or nose. A grip can still slide off the rail ends if the frame tumbles |

Not fully resolved: K-21 (major); K-20, K-33, K-34 (minor).

Resolved by the panel's formula, with a stated miss outside it (section 2.7 has the rows):

- K-11 and K-12: with friction 0.25 on the tooth faces, one tooth alone at full rock reads 11.3 and 13.2 MPa; the
  9 target is then met up to 790 N and 680 N on one tooth, and at 1000 N while the three teeth share to within
  twice the even share.
- K-14: at the win stop with the other hand off, and no friction on the stop face, the lip root reads up to
  18.1 MPa in-plane at setting 75; the 17 target is met there up to 940 N.

## 4. Grafts and rejections

**Kept from PF (the base).** The sled body with its bevelled flange; the 45 degree guide lip; the rail and rib
section with 45 degree flanks and a vertical head; three tracks; four hook lips on the inner legs with a lift that
opens toward the front; the seat on the deck; no tail recess; the grip top and crimp top 2 mm higher; the fills in
the roof corners of the inner legs and at the finger-face root; the 0.4 mm bed reliefs.

**Grafted in.**

| from | what | why |
|---|---|---|
| RP | a rack: several equal teeth, all in mesh at every setting, across the rib and both rail heads | bearing width 58 to 60 mm instead of 30, and more than one tooth to share the pull |
| LC | the buttress form: LC's teeth were 1.2 mm at the tip and its lands 1.8 mm at the top, both with sloped backs | the only way to give both roots thickness inside a 5 mm pitch. Taken further here: across the rib and both rails (58 to 60 mm instead of LC's 31), backs at 2.0 to 1 instead of about 1.2 to 1, 1.0 mm of overlap instead of 1.2, and LC's 10 degree rake left out. LC's own figures were 25.6 and 24.6 MPa |
| LC | the habit of measuring the tilt window on the build | section 7 |
| hands_table | the 25 mm stop nose, the 88 mm bar, the rib end at 55.0, the deck chamfer, the centre mark's width | binding on this area |

**The judge's own.** Sloped backs on both tooth and land at 2.0 to 1; three teeth; the notch as a V with a foot
fill; the tooth root fill held 0.3 above the lands; the flanks raised 0.6 mm (lip root 2.5 high); a 5 mm lip flat
with a 6 mm taper; the 3 mm chamfer on the nose's stop face; plan chamfers on the head ends with the top edge
left square; the bar square at the deck; the centre mark 1.2 by 0.4.

**Rejected.**

| idea | why not |
|---|---|
| Two rows of teeth and lands at 10 mm pitch, offset by 5 mm (the lead's first direction) | A tooth is fixed to the grip, and the grip must seat at four places 5 mm apart. So under each tooth its row needs a notch every 5 mm, and at every height in that row tooth + land = 5 mm less the play. A 10 mm row would only work if the grip were turned end for end, or a tooth could be switched off, at alternate settings: not one rigid drop-in part. No gain |
| Four teeth | A fourth tooth 5 mm nearer the tail needs about 4 degrees of tilt to clear (calculated) and keeps the least overlap when the grip rocks. Three teeth meet the target with one alone, so the fourth adds risk, not strength |
| Backs at 45 degrees (the judge's first shape) | The tooth root then reaches 12.1 MPa unless a flare fills the 0.6 mm gap over the land, and such a flare bears on the land top as soon as the bridged tooth sags more than 0 mm. 2.0 to 1 backs need no flare: 5.5 MPa |
| PF's 0.6 mm tooth flare in the 0.6 mm gap | Same fouling. Cut to a 0.3 fill with 0.3 left for sag |
| Rake on the loaded faces (PF 15 degrees, LC 10) | A hooked face holds the grip down at the teeth, and the teeth, not the lips, then take the uplift, up to F tan(rake + friction angle): 445 N at 10 degrees with friction 0.25. That adds about 8 MPa at the roots. It is the reason PF's lock reads 14.7 to 29.2. Left out; see section 6, decision 2 |
| RP's seat on the land tops | The grip's roof is a bridge, so the seat height and the tooth overlap would follow the bridge sag. The deck seat is a printed top face under a bed face |
| RP's rails at X 28 with one flank, and its deck lowered 0.6 mm near the centre | Not needed with the lips on both faces of the inner legs and the tail tilting on a flat deck |
| LC's lock on the rib only | 30 mm of bearing width instead of 58: twice the stress |
| A lip root 1.9 high (PF's flank height) with a 6 mm flat (built second) | 14 to 17 MPa at the top of the finger range (calculated). Raising the flanks 0.6 mm gives a 2.5 root and lets the flat shorten to 5 mm, which also widens the as-printed tilt window |
| Rails run on to Y 55.0 with the rib (built first) | Their ends would press on hands_table's stop strips when the bare sled is parked, and hold it 0.5 mm off the wall (park clearance 1.287, under the frame's 1.5). The rails stay at 54.0 and the teeth sit 1 mm further in, so the end land is still 3.65 thick on the rails |
| Printing a grip on its side or on its tail | Not taken up by any proposal that built it; the layer lines would cross the pull in the base or in the bar. Not studied further by the judge |
| A 10 mm notch pitch | Would change the four settings, which are binding. No longer needed |

## 5. Interfaces

Read for this section: `frame_seam_judge.md` sections 2.2, 2.6 and 5 only, and `hands_table_design.md`. The frame in
the judge's build is a stand-in (`frame_proxy()`: floor, guide walls with the new lips, both palm walls as plain
faces), so every "measured" below is against that stand-in, not against the frame's or hands_table's own build.

### With the frame (frame_seam)

| interface | value in this design | what the other area must match |
|---|---|---|
| Sled length, channel length and park clearance | `sled_length_mm` 110.0, unchanged; end faces at Y -55.0 and 55.0. The rib ends flush with the end face (55.0), the rails 1.0 short of it (54.0); nothing on the bare sled reaches past the end faces. The bare sled stops on the palm wall after 56.787 mm (measured: clean at 56.787, collides at 56.800), which leaves it 1.787 mm clear of the seam. The bottom has a 0.4 x 45 degree relief all round, both end edges included | frame_seam: nothing new. `stop_inner_y_mm` = `palm_front_y_mm` = 111.787 is used as given, and `sled_park_clearance_min_mm` 1.5 holds in CAD. The relief is the one its as-printed figure counts on (1.49 / 1.34 mm, its numbers). hands_table: the palm wall stays rigid and flat where the sled end bears: X -16 to 16 up to Z 17.6 (the rib end is 2.6 mm taller than v18's), and Z 5.4 to 11.2 over the full width |
| Win travel at each setting and the lock margin at the win stop | `win_travel(hp)` = `palm_front_y_mm` - (hp + `stop_nose_local_y_mm`): 29.787 / 24.787 / 19.787 / 14.787 mm at reach 90 / 85 / 80 / 75 (measured: no overlap at the stop, 23.9 mm3 at 0.05 mm past it). Under a pull the winner's grip sits up to 0.35 mm outboard in its notches, so his stop comes up to 0.35 mm sooner. Sled left in the losing half at the stop: 25.213 / 30.213 / 35.213 / 40.213 mm (calculated: 55.0 less the travel). The bar's back face is 25.000 mm from the wall at the stop at all four settings (measured) | frame_seam: nothing; the margin stands whether or not its catch is built. `win_travel` is the function in section 2.4 (b). docs_checks: the stop is at `stop_nose_local_y_mm`; `hold_terminal_face_local_y_mm` (`build.py:256`, `:538`, `:563`) is the bar's back face, 25 mm short of the stop |
| Guide lip and sled flange | Lip underside at 45 degrees from (X 46.369, Z 7.4) on the lower channel wall to (X 41.2725, Z 12.4965) at the lip edge; the lip edge is then 3.5 mm high up to the guide top (Z 16.0). `guide_lip_bottom_z_mm` goes from 9.9 to 7.4 and changes its meaning: it is now where the sloped underside starts, not a flat underside. `channel_lower_width_mm` 92.738, `channel_upper_width_mm` 82.545, `floor_thickness_mm` 5.0 and `guide_top_z_mm` 16.0 do not change. Sled flange: bottom Z 5.4 (0.4 over the floor), vertical edge at X 45.869 up to Z 7.334, then a 45 degree bevel to X 42.0 at the deck (Z 11.2). Clearances: 0.50 per side (measured 0.52 at 0.02 steps); 0.40 square to the sloped faces, which is 0.566 of lift (measured 0.58). No support under the lip | frame_seam, four things. (1) `frame()`: the line in section 2.4 (g). (2) `seam_mouth()`: build the channel section from this polygon (X, Z) wherever it now stacks a lower and an upper box: `[(-lower,floor),(lower,floor),(lower,zw),(upper,zw+lower-upper),(upper,ztop),(-upper,ztop),(-upper,zw+lower-upper),(-lower,zw)]`, with `lower=P['channel_lower_width_mm']/2`, `upper=P['channel_upper_width_mm']/2`, `floor=P['floor_thickness_mm']`, `zw=P['guide_lip_bottom_z_mm']` and `ztop` the height the function already cuts to. For each 0.2 mm slab of the easing, add the slab's offset to `lower` and `upper` and take it off `floor`. The function itself was not read (it is outside the sections this judge may read): this is the polygon and the rule, not a line edit. (3) The 0.5 mm under the lip becomes 0.566 of lift, so the up-and-down play of one half on the sled is 0.966 mm in CAD (0.40 + 0.566; v18 0.90). (4) An uplift U on the sled now pushes each guide wall outward with U/2 as well as up with U/2 (45 degree faces, no friction). With both players pulling 15 degrees above level at 1000 N, U is 518 N: 259 N outward on each wall, spread over 110 mm (calculated). The frame's wall was not checked for it here. The layer grid holds: Z 7.4 is 37 layers |
| Seam boss and channel width | `channel_lower_width_mm` is unchanged, so the boss face stays at X 47.000. The flange edge (X 45.869) is 1.131 mm from the boss face and 0.5 from the channel wall. The bar ends (X 44.0) pass 3.0 mm inside the boss faces; the bar's end underside is at Z 25.0 there, 6.0 above the boss tops (19.0), and the grip deck (20.8) is 1.8 above them (calculated) | Nothing |
| Grip height against palm height | Grip bed face Z 11.2, unchanged. Grip deck `hold_base_top_z_mm` 18.8 to 20.8; crimp top `crimp_top_z_mm` 28.8 to 30.8; the crimp ledge stays 10.0 | The palm crest must rise with the crimp: `palm_actual_max_z_mm` 33.8 to 35.8, so that `crimp_to_palm_height_difference_mm` stays 5.0. The frame's print height becomes 35.8. Any cut box that stops at Z 35 (v18 `build.py:351` and `:352`; the frame's `seam_keep()` if it kept that height) must reach above the crest: use 45. Section 6 lists this as a changed approved feature |
| Crimp width and bar ends | `crimp_width_mm` 78 to 88 (X -44.0 to 44.0). Past the base the underside rises at 45 degrees from (X 39.5, Z 20.5) to (X 44.0, Z 25.0). Lowest pass over the guide wall tops 7.27 mm (calculated: hands_table's measured 4.772, plus 2.0 of height, plus 0.5 because the slope starts 0.5 further in) | Nothing: X -47 to 47 is free above Z 16 |
| Grip drop-in window | The grip is 77.0 long (local -45 to 32) and needs 78 mm (its tail 1 mm past the sled end). Window 113.574 mm with no other grip on and the sled parked at the far end; 86.574 / 81.574 mm with the other grip at 90 / 85, which leaves 8.574 / 3.574 mm (measured: lowered flat from 40 mm up, no overlap); with the other grip at 80 it collides (815.9 mm3) | The frame is closed on the bare sled first. Steps A (section 2.6) replace "fit the grips" in the frame's assemble step 5; steps D come before its take-apart step 2. With one grip left on while the frame is opened, that grip lies 25.2 to 40.2 mm into the other half: its base (80) is inside the upper channel (82.545) and its bar (88) is between the bosses (94), so it lifts out with the sled (calculated; not swept against the real frame) |
| Reach settings | Unchanged: `hold_positions_mm` 50 / 55 / 60 / 65 = reach 90 / 85 / 80 / 75, 5 mm apart. The grip seats flat at these four only (measured: within 0.25 of each; nowhere from 65.5 to 80). Under a pull a grip sits up to 0.35 mm outboard of the nominal centre (v18 0.25) | Nothing; the frame's assert on the settings is untouched |

### With hands_table

Its three asks are carried: the 25 mm stop nose, the 88 mm bar with its ends, and the rib end at 55.0. What differs
from its text is in the right-hand column.

| interface | value in this design | what the other area must match |
|---|---|---|
| Stop nose | Base local Y -45 to 32 (77.0 long); the three slots end at local 8; solid from 8 to 32 (section at local 20: 767.2 mm2, measured; hands_table's was 607.4 under an 18.8 deck). Seated, the nose always lies past the sled end | Nothing. hands_table built with v18's teeth; what depends on the lock (the fifth-seat scan, the fitting path) was measured again on this build (section 7) |
| Stop face (the nose end, local Y 32) | Flat from Z 11.6 to 17.8 between the radius 2 corners (X -38 to 38), a 0.4 relief below and a 3.0 x 45 degree chamfer above, up to the deck at Z 20.8 (hands_table: flat Z 11.2 to 18.0 under a 0.8 chamfer). On a plain wall the contact is 483.9 mm2 (measured, by the 0.1 mm overlap method hands_table used: X -38.62 to 38.62, Z 11.50 to 17.90). With its two strip recesses about 324 mm2 by that method, 314 mm2 of true flat (calculated: less 2 x 14 x 5.7 or 5.6) | Its check of at least 300 mm2 passes with about 8 % in hand; 360.7 is no longer the design figure. The strips (Z 12.2 to 17.2) lie inside the flat band. The recess roof must not start below Z 17.2 |
| What is left of K-35 at the nose end | Above the deck the gap between bar and wall stays 25.000 mm at the stop. The nose's top end edge is the 3 mm chamfer: a fingertip lying on that edge meets a 45 degree face that closes on the wall as a wedge, not a square corner 0.8 mm under the deck. Whether skin is pushed out of that wedge or nipped in it was not tested (section 8, test 9). Left: the open channel in front of the nose, 82.5 mm wide and 14.8 to 29.8 mm long at the start, closes to nothing at the stop between two flat faces 6.2 mm high. A finger pushed more than 3 mm below the deck there is pinched. The grip's shape cannot remove that without giving up the flat stop | The rule in its text stays: nothing goes into the channel between a grip and its wall. The 25 mm figure in its documents is for above the deck only |
| Crimp bar | 88 wide, hands_table's plan radius 3 and top end radius 2. Profile Y -7 to 7, Z 20.5 to 30.8, top radii 2, square at the deck (hands_table: 0.5 radii at the bottom, which left a 0.2 mm crevice along the deck). End undersides as in the frame table. A 1 x 45 degree fill at the root of the finger face | Its `crimp_bar()` and its grip are replaced by the `crimp_bar()` and `cartridge()` in section 2.4 (e); its `chamfer_top_edges` call on the grip is not needed. The finger face is still at local -7, so its ticks at Y 43 / 48 / 53 / 58 are right |
| Deck chamfer | 0.8 mm on the base's top edges, as asked; 3.0 on the nose end's top edge | Nothing |
| Sled rib and rails | Rib end 55.0, flush with the end face. Rails end at 54.0, as in v18. Rib and rail heads are 2.6 and 2.1 mm taller than v18's (top Z 17.6). No fifth seat: the grip sits flat nowhere from hold 65.5 to 80 (measured), and with the sled centred the nose is on the wall at hold 79.787 | The parked bare sled's rails end 0.5 mm short of a strip that stands 0.5 proud (calculated: 54.0 + 56.787 = 110.787 against 111.287), as in its own build. The rib end bears on the rigid wall between the strips up to Z 17.6: keep X -16 to 16 rigid to that height |
| Centre mark and bridge | Centre bridge top stays Z 18.8. Mark X -40.27 to 40.27, 1.2 wide (Y -0.6 to 0.6), 0.4 high: Z 18.8 to 19.2 (hands_table: 18.7 to 19.1, which is 0.3 proud). The grip deck is now 2.0 above the bridge top | The start pointers (top Z 18.8) still line up with the bridge top. Nothing to change |
| Palm block | - | `palm_actual_max_z_mm` 35.8. Its code derives the apex from that parameter (virtual apex 39.457 to 41.457); the wall flat then ends at Z 31.8 instead of 29.8 and the crest stays at Y 115.787. Whether the slope's lower end rises 2 mm at the rear face or the slope grows 2.83 mm longer is hands_table's to settle; it was not built here. Its 0.08 mm layers move from Z 31.4 to 33.8 up to Z 33.4 to 35.8 |
| Tail hook at the win stop | hands_table: stop couple 12.6 F N mm, "no more than in play". Here the stop face's middle is at Z 14.7 and the teeth at Z 17.1, so the stop couple is 11.1 to 13.6 F against 8.7 to 11.2 F in play: it is a case of its own for the hook lips, and the one row over its target in section 2.7 | Nothing to build. If the strips are left out, the plain PETG stop has less friction to hold the nose up: the row in section 2.7 already assumes none |
| Neck between slots and nose (local 7 to 8) | Slots still end at local 8. Section 343.9 mm2 (measured); -10.2 MPa at the legs at the stop (hands_table: 10.8) | Nothing |
| Sweep helper | `cartridge_sweep_y` no longer types -39, 39: section 2.4 (f) | Nothing |
| Fitting rule and hand steps | A grip goes on or off only with the other grip at 90 or 85, or off: section 2.6, steps A to D. The tilt and re-index path of the 77 mm grip was swept once on this build: clear from 3.1 to 7.0 degrees | Its hand steps for fitting, removing and opening should point to steps A to D. Two things its text does not have: the lock holds one way only (section 6, decision 1), so the tick is checked before each round; and a shorter reach is set with the nose lifted (steps B), since the grip does not slide flat toward its palm wall |
| Checks it asks docs_checks for | 25.0 mm gap at every stop: 25.000 (measured, one grip; the other is its mirror). Stop contact: 324 mm2 (calculated). Travel table: as above. Fifth-seat scan: none from 65.5 to 80 | The scan runs to hold 80, not 90: with the sled centred the nose is in the wall past hold 79.787. Past about hold 83.2 the rear tooth is off the rib end (calculated: its face at local -25, 3.2 mm of tooth behind it at the land top) and the grip can lie flat and unlocked; that is on the fitting path (steps A), and it needs the sled pushed toward the other end |

## 6. Changed approved features, and what needs the user's decision

### Changed approved features

| feature | old (v18) | new | why | clusters |
|---|---|---|---|---|
| Height of the crimp and the palm above the table | Grip deck Z 18.8, crimp top Z 28.8, palm crest Z 33.8; frame 33.8 tall | Grip deck Z 20.8, crimp top Z 30.8, palm crest Z 35.8; frame 35.8 tall. The 10 mm crimp ledge, the 5 mm crimp-to-palm difference and the 45 degree palm slope are kept; both hands sit 2 mm higher | The 2 mm is what gives the grip legs, the rib and rail heads and the lock their sections. v18's grip body ran at 23 to 28 MPa and its sled notch section at 21.5 to 28.4 (the clusters' figures); with the 2 mm they are 13.2 to 16.3 and 14.6 to 16.7 | K-17, K-18, K-11, K-12, K-14 |
| The lock holds one way | v18's square teeth held a seated grip both ways along the sled | The buttress rack holds against the pull only. Pushed toward the centre, a grip clicks over the notches, 5 mm a click, until its tail meets the centre bridge just inside setting 90. A grip that is not on a setting seats itself under the pull at the next setting toward its palm wall, after at most 4.25 mm (v18's could sit unlatched on the land tops) | The sloped backs are what make tooth and land thick at their roots inside the 5 mm pitch: 5.5 and 6.3 MPa instead of 67 to 100 and 21 to 32 | K-11, K-12 |
| Carried from hands_table (it lists them; they are built here) | 78 mm bar; 52 mm base; win travel 54.787 / 49.787 / 44.787 / 39.787; a grip dropped in at any time | 88 mm bar with rounded ends; 77 mm base with the stop nose; win travel 29.787 / 24.787 / 19.787 / 14.787; a grip goes on or off only with the other grip at 90 or 85, or off | hands_table's reasons | K-35, K-40, K-41 |

Not changed: two frame halves; the sled and the two grips as separate drop-in parts; four independent settings at
reach 90 / 85 / 80 / 75; no metal, no fasteners; each part inside 256 x 256 x 256 with more than 5 mm to spare
(section 2.5).

### Needs the user's decision

Two real either-or choices. The builder builds the default unless told otherwise.

**Decision 1. One-way lock, or two-way lock.**

- **Default (built and measured here): the one-way buttress rack.** With one tooth alone carrying 1000 N the roots
  are at 5.5 and 6.3 MPa level and 7.6 and 8.7 MPa at the largest rock, against the 9 target. The price: the grip
  is not held against a push toward the centre. A longer reach can be set by pushing the nose; so can a nudge. At
  the end of a hard round a grip nobody is holding can click toward the centre by its own momentum when the sled
  stops, and the winner's grip can jump one notch if the sled runs on against it (calculated: the sled must push
  with about 0.52 of his pull; not measured). Neither can go past setting 90, where the tail meets the centre
  bridge. The rule that goes with it: check both ticks before each round.
- **The other choice: a two-way square rack seated on the land tops (RP's).** A seated grip stays where it is put,
  both ways. With one tooth alone at 1000 N the root is at 13.6 MPa (RP's figure): the target is then met up to
  about 660 N on one tooth, or at 1000 N only while no tooth carries more than twice its even share. The grip's
  seat and the tooth overlap follow the sag of a bridged roof, and a grip between settings sits unlatched on the
  land tops.

Both sets of figures are by the panel's formula. Friction on the tooth faces adds to both, and more to the thinner
roots: about 4 to 4.5 MPa on the buttress roots and about 7 to 8 on a 2.1 to 2.5 mm square root, for one tooth
alone at 1000 N with friction 0.25 (calculated). A small step on the sloped backs, to hold a loose grip against a
nudge, was not designed or measured.

**Decision 2. Vertical tooth faces, or hooked (raked) tooth faces, for a pull angled upward (K-21).**

- **Default (built): vertical loaded faces.** K-11 and K-12 are met. The angle at which an upward pull starts to
  lift the nose is not raised: 11 to 14 degrees above level without friction, 18 to 21 with friction 0.25 on the
  tooth faces (calculated, the judge's lever formula). What limits the harm is the stop nose: a grip that lifts out
  slides until its nose is on the palm wall, with the bar still 25 mm from the wall. With the sled centred that is
  14.8 to 29.8 mm of slide and the tail is still 20 mm on the rails. If the sled is already more than 20.2 mm
  toward the other player (possible only while the other grip is at 90 or 85), the tail leaves the rib and rails
  first and the grip comes off in the hand (calculated).
- **The other choice: about 10 degrees of hook on the loaded faces (LC's; PF had 15).** By the verification's rate
  the start of lift moves up by about 5 to 6 degrees. The teeth then hold the grip down as well as back, with up
  to F tan(rake + friction angle): 445 N at 1000 N. That adds about 8 MPa at the roots, so one tooth alone reads
  13.5 and 14.3 MPa: the 9 target is then met up to about 630 N on one tooth. A hooked face also makes a setting
  harder to change: the grip must move back 0.2 mm before its teeth can lift.

Both defaults put K-11 and K-12 first, because those are the two critical clusters and the brief asks for the
target with one tooth carrying 1000 N.

## 7. Checked, and not checked

### Checked (measured once each on the judge's build)

All with manifold3d on the solids that `jbuild.py` builds. "Overlap" is the volume two solids share; under
0.01 mm3 counts as none. The frame is the stand-in. Scripts and their saved output are in
`v19\review\panel\work\sled_grips_judge\cad\` and one folder up (`measure1_out.txt`, `measure2_out.txt`,
`measure3_out.txt`).

| check | script | result |
|---|---|---|
| Bodies, size, mass | `measure3.py` | sled one body, 91.738 x 110.000 x 13.800 mm, 119.5 g; grip one body, 88.000 x 77.000 x 19.600 mm, 62.3 g (1.27 g/cm3) |
| Seats: the grip flat at seated height, hold 44 to 80 in 0.25 steps | `measure1.py` A | no overlap only at 49.75 to 50.25, 54.75 to 55.25, 59.75 to 60.25, 64.75 to 65.25. At the four settings: 0 with the sled and 0 with the frame stand-in |
| Tooth thickness by height (face at local -20) | `measure1.py` B | 1.224 at Z 16.61; 2.204 at 17.10; 3.204 at 17.60; 4.676 at 18.19 (with the root fill). Width 60.58 by slab volume (60.4 by design) |
| Land thickness by height (outboard of the notch at Y 40) | `measure1.py` B | 5.200 at Z 15.81; 3.850 at 16.20; 3.050 at 16.60; 2.050 at 17.10; 1.070 at 17.59. Width 57.74 by slab volume (58.0 by design). End land: Y 50.35 to 55.0 on the rib, 50.35 to 54.0 on a rail |
| Grip sections | `measure1.py` C | local -9: A 344.25 mm2, z_c 17.599, I 2552.0 mm4. Local 7.5 (neck): 343.93, 17.598, 2551.9. Local 20 (nose): 767.20, 15.997, 5881.6 |
| Sled sections | `measure3.py` | bottom of a notch (Y 24.96 and 39.96): A 759.85, z_c 9.976, I 6651.1, top fibre Z 15.820. No notch (Y 12): 863.09, 10.781, 10800.4 |
| Grip on the sled, plays | `measure1.py` E | lift at the tail to first contact 0.92 (0.02 steps; design 0.9). Side 0.42 (0.40). Along the pull: 0.36 outboard (0.35), 0.41 inboard (0.40) |
| Sled in the channel | `measure1.py` H | lift 0.58 (design 0.566); side 0.52 (0.50); moved 56.787 toward the wall: no overlap; 56.800: overlap |
| Win stop | `measure1.py` I | travel 29.787 / 24.787 / 19.787 / 14.787: overlap 0 at the stop, 23.9 mm3 at 0.05 past it. Bar back face to wall 25.000 at all four. Contact on a plain wall 483.9 mm2, X -38.62 to 38.62, Z 11.50 to 17.90 |
| Lock roots, grip level | `measure2.py` B2 | one tooth alone at 1000 N: tooth 5.48 MPa at Z 17.89, land 6.28 at Z 16.20. At 667 N: 3.66 and 4.19. Line-load bound: 10.31 and 12.31 |
| Loaded rock: tail up about the sled's top end edge until the lips meet the flanks | `measure2.py` F | 1.06 degrees at hold 50, 1.16 at 55, 1.32 at 60, 1.50 at 65. Overlap left on the three teeth: 0.62 / 0.53 / 0.43 at hold 50, 0.85 / 0.72 / 0.59 at 65. One tooth alone at 1000 N in that state: tooth 5.99 to 7.58, land 6.79 to 8.71. With the as-printed lip gap (0.43 to 0.71): tooth 5.72 to 7.07, land 6.53 to 8.07 |
| Fitting: the grip lowered flat from 40 mm up at hold 101 | `measure2.py` G1 | other grip at 90: no overlap, 8.574 mm to the wall. At 85: none, 3.574. At 80: 815.9 mm3 |
| Tilted slide, hold 101 to 50 in 0.25 steps, nose up about the tail's bottom edge | `measure2.py` G2, G4 | overlap with the sled at 2.0, 2.5 and 3.0 degrees (0.34 mm3 at 3.0); none at 3.1, 3.5, 4, 5, 6 and 7.0; at 7.5 the tail's top edge touches the centre bridge at hold 50 (0.0001 mm3), at 8.0 it overlaps (1.26 mm3). No overlap with the frame stand-in at any tilt |
| Lowering the nose from 6 degrees to 0 at each setting | `measure2.py` G3 | no overlap at any of the four |
| Print audit: bed contact, and every downward face flatter than 45 degrees | `measure3.py` | sled: bed contact 9924.6 mm2; no downward face flatter than 45 degrees; 2095.5 mm2 at 45. Grip: bed contact 2768.7 mm2; flat at Z 16.6 (tooth tips) 217.4 mm2; at 26.6 degrees from flat (tooth backs) 646 mm2; flat at Z 18.2 (slot roofs) 2290.2 mm2; 501.5 mm2 at 45 |

The build was changed twice after first measurements (the tooth shape; then the rails back to 54.0 with the teeth
1 mm further in, and the flanks raised 0.6). The figures above are from the final build only.

### Not checked

Nothing was printed and no slicer was run. Every stress is a hand formula on measured sections.

The lock:

- **Friction on the tooth faces.** 0.25 is assumed, not measured. With it, one tooth alone at full rock reads
  11.3 and 13.2 MPa (section 2.7). The panel's formula has no such term, and the three proposals did not count it.
- **How the three teeth share the pull.** "Twice the even share" is an assumption. A pitch error of 0.1 mm between
  teeth can leave one tooth carrying nearly all of it until the faces bed in.
- **Sag of the bridged tooth tips and tooth backs.** It decides the play and whether the grip sits flat. The play
  figures in section 2.5 are calculated from wall growth alone.
- **Sharp-corner effects.** The fills are 0.3 and 0.4 mm; all stresses are nominal, with no factor for the corner.
- **The jolt at the win stop and the one-way lock.** Not calculated beyond one figure: the sled must push with
  about 0.52 of the winner's pull to make his grip jump a notch. How far a loose grip clicks toward the centre
  when the sled stops was not worked out.
- **Wear** of the land tops (1.05 mm) and tooth tips (1.2 mm) from clicking over.
- **Fatigue, heat and drops** (K-20, K-33, K-34): nothing new was calculated.

The hook and the body:

- **The hook lips at the win stop** with the other hand off (the one row over its target): calculated with the
  stop push at mid-face and no friction. The real height of that push was not measured.
- **Levering the nose up past the stop.** The nose is a 15 to 1 lever on the lips; no force was calculated.
- **Assumed lengths:** 10 mm of rail neck and of inner leg working with each lip; the rib taking 69 % of the load
  on the end land.
- **The tilt window as printed** (3.1 to 4.3 degrees at the low edge, 4.9 to 8.1 at the high edge) is calculated.
- **K-21.** The lever formula for the start of lift is the judge's own; the verification used another model.
- **A grip printed on its side or on its tail** was not studied.

The frame and the other areas:

- **The real frame is not in the build.** The stand-in has plain palm walls: no strip recesses, no palm crest, no
  seam bosses, no pointers, no chamfers. The stop contact with the recesses (324 mm2) is calculated.
- **What the frame adds or takes** by holding the sled down under 45 degree lips: the outward push on the guide
  walls (259 N per wall in the case given in section 5) was not checked against the frame's wall.
- **`seam_mouth()`** was not read; the polygon in section 5 was not built into it.
- **The palm block on a 35.8 crest**, and hands_table's strips and pointers beside this grip, were not rebuilt.
- **Opening the frame with one grip left on** was not swept with this grip against the real frame.

The code:

- The functions in section 2.4 ran inside `jbuild.py`. They were not pasted into a copy of `build.py`, and
  `main()`, its checks and the two new sweep helpers were not run.

## 8. First print tests, in order

Tests 1 to 4 need only the sled and one grip, so they come before any frame print. Each line gives what to do, what
passes, and what to change if it fails.

1. **The lock fits (K-10, K-15, K-23).** Print the sled and one grip with the settings in section 2.5. Look at the
   grip's slots first: three tooth strips across each slot, straight, no hanging loops. Seat the grip at each of
   the four settings. Pass: the base lies flat on the deck (a 0.1 mm feeler does not enter under either end), and
   the grip moves 0.15 to 0.75 mm along the sled. Measure the tooth tips from the grip's bed face: 5.4 mm in CAD;
   what is missing is the sag. If the grip rides high or has no play: fix the bridges at the slicer first (slower,
   more fan). If it is still short, take up to 0.2 mm off `v19_tooth_tip_mm` and add the same to
   `v19_fit_back_mm` (the notch follows the tooth tip in `notch_profile_yz`, so the two together thin the tooth and
   leave the land as it is: the tooth root at full rock goes from 7.6 to 8.3 MPa, calculated). Do not raise
   `v19_fit_back_mm` alone: each 0.1 mm thins the land and adds about 5 % to its 8.7.
2. **Changing a setting (K-22).** Lift the nose until the hook stops it (5 to 8 mm), slide the grip through all
   four settings both ways, lower it at each. Pass: it slides without catching and drops in flat every time. Then
   lift the tail straight up: 0.4 to 0.9 mm of lift before the lips catch. If it will not slide with the nose up:
   raise the first value of `v19_lip_free_lift_mm` from 0.9 to 1.0 (0.1 more lift is about 0.1 degree more rock).
3. **The one-way lock (decision 1).** Pull the bar toward the nose by hand at each setting: it holds. Push it toward
   the tail: it clicks, 5 mm a click, and stops at the centre bridge just inside setting 90. Then hold the sled,
   slide it fast by hand and stop it dead, ten times each way, with the grip loose on it. Count the clicks the
   grip makes on its own. This is the evidence for decision 1.
4. **No fifth seat (K-27, K-41).** Try to seat the grip anywhere past setting 75. Pass: it lies flat nowhere while
   its tail is on the rails and its front tooth is short of the sled end.
5. **The sled under the 45 degree lips (K-13).** With the frame's first halves: slide the bare sled in from the
   seam end, close the frame, run the sled end to end. Pass: it slides freely; it lifts 0.1 to 0.6 mm at either
   end; parked, it stands clear of the seam (the frame's test). If it binds under the lips: add 0.1 mm to the
   0.40 clearance on the sled, which is the cheaper reprint: `v19_flange_edge_top_z_mm` 7.334 to 7.19 and
   `v19_flange_bevel_top_x_mm` 42.0 to 41.86 (both by 0.14, so the bevel stays at 45 degrees).
6. **Fitting and opening (K-32, the fitting rule).** Fit the second grip by steps A with the first at 90, then at
   85; confirm it cannot be done at 80. Open the frame by steps D with one grip left on. Pass: each goes as
   written, with no forcing.
7. **Pull test (K-11, K-12, K-17, K-18, K-14).** Frame closed on a table, one bar anchored, the other pulled level
   through a scale or load cell: 250, 500, 750, 1000 N, ten seconds each, at setting 90 and at setting 75. After
   each step look at the tooth roots inside the grip's slots and at the land roots on the sled. Pass: no crack, no
   white line, and the grip still drops in and lies flat afterwards. Then pull at 15 to 20 degrees above level, up
   to 500 N, and note the angle at which the nose starts to lift (K-21, decision 2). If a tooth or a land breaks
   below 1000 N: stop, and report the pull and which root broke. Inside a 5 mm pitch there is no more section to
   give (section 2.1); the next step would be a 10 mm pitch with a second pair of grips whose crimp sits 5 mm
   further out, and that is the user's to open.
8. **Twenty hard wins (K-35, K-45, the hook at the stop).** One player lets go at full pull. After every five:
   are both grips still on their settings (the ratchet); are the stop face, the strips and the four hook lips
   unmarked. Pass: no setting has moved while a hand was on its bar, and nothing is cracked or crushed.
9. **The gap at the stop (K-35).** At each stop a 25 mm block passes between the bar and the palm wall. Then lay
   a soft 12 mm rod (foam, or a rolled cloth; not a finger) over the nose end's top edge and close the stop by
   hand. Note whether the chamfer pushes it up and out or nips it. If it nips: the chamfer is the wrong cure, and
   the rule stays the only guard there (nothing between a grip and its wall).
