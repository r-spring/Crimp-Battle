# sled_grips, designer: print first (sled_grips_print_first)

Status: complete. CAD numbers are measured on the exported meshes of the edited build copy
(`v19\review\panel\work\sled_grips_print_first\cad\build.py`). Stresses are hand calculations with the formulas
given in section 7. Section 10 lists what was not checked. Appendix A holds the exact build.py edits.

Late decisions: the panel kept the grip deck at Z 18.8 and the crimp top at Z 28.8, and the hands_table design added a
stop nose, an 88 mm crimp bar and a rib flush to Y 55.0. Section 8b says what my grip and sled can carry. In short,
everything fits, but keeping the 18.8 deck undoes my K-17 fix (the +2 mm grip body).

## 1. Concept

All five parts still print flat, underside on the bed, with no supports. Every grip and sled feature grows from the
bed, or is a bridge anchored at both ends, or is a face at 45 degrees or steeper.
- **Index:** one tooth row at grip-local Y -15 spans the rib and both rail heads (three tracks, 58 mm of land
  instead of 30). Each tooth runs wall to wall, so its tip prints as a bridge. Faces are raked 15 degrees so the pull
  draws the tooth down; 45 degree flares at both roots. Notches sit at Y 35/40/45/50.
- **Hook:** four lip ridges, all on the two inner legs: one under a rib flank, one under a rail's inner flank. Their
  wedge forces cancel, so no leg or roof bends. The rib becomes a 45 degree dovetail like the rails. The catching tips
  sit 0.6 mm above the bed. Free lift tapers from 0.8 mm (tail end) to 1.6 mm (front end).
- **Seat and tilt:** the grip sits on the deck (Z 11.2), and the tooth tip clears the notch floor by 0.6. The tilt
  pivots on the grip's tail edge, so the tail recess is gone.
- **Body:** grip top +2 mm (crimp 30.8, palm crest 35.8). **Frame:** guide-lip underside at 45 degrees, sled flange
  bevelled parallel. **Fits:** 0.40 per side on rib and rails, 0.35 / 0.40 on the tooth faces, 0.4 x 45 degree bed reliefs.

## 2. Parameters

| name | v18 | v19 | why | clusters |
|---|---|---|---|---|
| `hold_base_top_z_mm` (grip top) | 18.8 | 20.8 | deeper grip section: I 1292 to 2612 mm4 | K-17 |
| `crimp_top_z_mm` | 28.8 | 30.8 | follows the grip top; crimp height 10, width 78 kept | K-17 |
| `palm_actual_max_z_mm` (palm crest) | 33.8 | 35.8 | keeps the approved 5 mm crimp-to-palm difference | K-17 |
| `v19_tooth_local_y_mm` | two teeth, 30 x 2.0 each | one row at -15, three tracks | 58 mm of land; tips bridged wall to wall | K-10, K-11 |
| `v19_tooth_width_mm` | 2.0 | 2.1 | tooth and land balanced inside the 5 mm pitch (land 2.15) | K-11, K-12 |
| `v19_tooth_rake_deg` | 0 | 15 | pull draws the tooth down; upward-pull threshold raised | K-21 |
| `v19_fit_loaded_mm` / `v19_fit_back_mm` | 0.25 / 0.25 | 0.35 / 0.40 | as-printed clearance with 0.05 to 0.15 wall growth | K-23 |
| `v19_rib_top_z_mm` (rib and rail tops) | 15.0 / 15.5 | 15.6 | 1.2 mm engagement; on the 0.2 grid | K-16, K-31 |
| `v19_tooth_tip_z_mm` | tooth tip on the notch floor | 14.4 | 0.6 above the floor: room for bridge sag | K-10, K-15 |
| `v19_notch_floor_z_mm` | = tooth tip (0 clearance) | 13.8 | as above | K-15 |
| `v19_roof_z_mm` (channel and groove roofs) | 16.0 / 16.6 | 16.2 | 0.6 above the rib for roof-bridge sag; on the grid | K-31 |
| `v19_flare_mm` (tooth root) | 0 | 0.6 x 45 deg | blunts the root, widens the critical section | K-11, K-19 |
| `v19_land_flare_mm` (notch floor) | 0 | 0.5 x 45 deg | same for the lands | K-12, K-19 |
| `v19_notch_y_mm` | v18 positions | 35, 40, 45, 50 | one notch per setting for the tooth at local -15 | K-11 |
| `v19_rail_neck_half_mm` | 4.0 | 4.8 | 45 degree flank | K-26 |
| `v19_rail_flank_z_mm` | 10.8 to 13.0 (36 deg) | 11.4 to 13.6 (45 deg) | prints without support; lips catch on it | K-26, K-14 |
| `v19_rib_neck_half_mm` | rib is a box | 12.8 (dovetail, flanks Z 11.4 to 13.6) | rib flanks take the channel-wall lips | K-14 |
| `v19_groove_half_mm` | 7.3 | 7.4 | 0.40 per side on the rail heads | K-24 |
| `v19_channel_half_mm` | 15.5 | 15.4 | 0.40 per side on the rib head | K-24 |
| `v19_hook_y_mm` | -45 to -34 (11.0 long) | -45 to -30 | lip ridges, longer | K-14 |
| `v19_lip_tip_half_mm` | first-layer wedge | 6.0 from the rail centre (14.0 on the rib) | 1.0 mm catch under each head | K-14 |
| `v19_lip_free_lift_mm` | 1.150 | 0.8 (Y -45) to 1.6 (Y -30) | small loaded rock, room to tilt | K-16, K-22 |
| `v19_deck_top_z_mm` | 11.0 | 11.2 | the grip seats on the deck | K-15 |
| `v19_bed_relief_mm` | 0 | 0.4 x 45 deg | 0.15 mm residual first-layer foot | K-25 |
| `v19_lip_wall_z_mm` (frame guide lip) | flat underside at Z 9.9 | 45 deg underside from Z 7.4 | no flat overhang | K-13 |
| `v19_flange_edge_top_z_mm`, `v19_flange_bevel_top_x_mm` | flange Z 5.4 to 9.4, deck 81.545 wide | edge to Z 7.334, 45 deg bevel to X 42.0 at Z 11.2 | parallel to the lip, 0.40 normal clearance | K-13 |
| inner-leg roof chamfers | none | 0.4 x 45 deg | hook load path corners | K-19 |
| crimp finger-face root | sharp | 1.0 x 45 deg chamfer | crimp root corner | K-19 |
| centre mark | 0.7 wide, 0.3 proud, top 19.1 | 1.2 wide, 0.4 proud, top 19.2 | prints as 3 lines and 2 layers | K-30, K-31 |
| tail recess | present | deleted | the tilt pivots on the tail edge | K-28, K-29 |
| `main()` split boxes, Z top | 35 | 45 | the raised palm crest is not clipped | interface |

## 3. New and changed features

Grip coordinates are local (Y outboard positive, crimp centre at 0, tail end -45, front end +7); Z is world height.
Sled coordinates are world, B half (A mirrored).

**Grip (adjustable_crimp_a/b)**
- Body X +/-40, Y -45 to 7, Z 11.2 to 20.8, corner radius 2. The outer bottom edge has a 0.4 x 45 degree bed relief.
- Channel X +/-15.4 and grooves X 21.6 to 36.4 (mirrored), cut through the full length, roofs at Z 16.2. The mouths
  have 0.4 x 45 degree bed reliefs from Y -30 to 8 (the lips own the bed edge behind -30).
- **Tooth row** at Y -15 (centre of the faces at Z 15.0). Width 2.1, tip at Z 14.4. Both faces are raked 15 degrees
  (a parallelogram: the loaded +Y face undercuts, the back face tapers the same way). 0.6 x 45 degree flares run from
  Z 15.6 to the roof. Three tracks run wall to wall: X +/-15.4 (30.8 long) and X +/-21.6 to +/-36.4 (14.8 long each).
- **Lips (4)** from Y -45 to -30, all on the inner legs:
  - on the channel walls (X +/-15.4, tips at +/-14.0), under the rib flanks;
  - on the inner groove walls (X +/-21.6, tips at +/-23.0), under the rails' inner flanks.
  - The top face is 45 degrees, parallel to its flank, 0.8 mm vertical free lift at Y -45 and 1.6 mm at Y -30.
  - At Y -45 the tip is at Z 11.8 (0.6 above the bed). The bottom face runs at 45 degrees down to the bed.
  - The outer legs (X 36.4 to 40) carry no lip.
- 0.4 x 45 degree chamfers at the four inner-leg roof corners (X +/-15.4 and +/-21.6, Z 16.2), Y -44.6 to 6.6.
- Crimp X +/-39, Y -7 to 7, Z 20.5 to 30.8 (v18 fillets 0.5 / 0.5 / 2 / 2). 1.0 x 45 degree chamfer at the
  finger-face root (Y -8 to -7).
- Removed: the two v18 teeth, the v18 hook cuts and the forward hook slots.

**Sled (low_captured_sled)**
- Body is a hull, 91.738 x 110, corner radius 3:
  - 0.4 x 45 degree bed relief (Z 5.4 to 5.8);
  - flange edge X +/-45.869 vertical to Z 7.334;
  - 45 degree bevel to X +/-42.0 at the deck top, Z 11.2.
- Rails at X +/-29, Y 4 to 54 per half. Neck +/-4.8 (Z 10.8 to 11.4), 45 degree flanks to +/-7.0 at Z 13.6, head
  vertical to Z 15.6.
- **Rib** X +/-15, Y 4 to 54 per half, now a dovetail. Neck +/-12.8 (Z 10.8 to 11.4), 45 degree flanks to +/-15.0
  at Z 13.6, head to Z 15.6.
- **Notches** centred at Y 35/40/45/50, cut through the rib and both rail heads (X +/-37):
  - faces raked 15 degrees;
  - at Z 15.0 the outboard (loaded) wall is 1.40 from the notch centre and the back wall 1.45;
  - floor at Z 13.8 with 0.5 x 45 degree floor flares;
  - lands 2.15 wide (3.05 at the floor).
- 1.0 x 45 degree lead-in on the top edge of the rib and rail outer ends (Y 53 to 54).
- Centre mark X +/-18, Y +/-0.6, Z 18.7 to 19.2. Tail recess deleted. Centre bridge (Y +/-4, Z 10.8 to 18.8) unchanged.

**Frame (compact_frame_a/b)**
- Guide lips: the underside is a 45 degree face from the wall (X +/-46.369, Z 7.4) to the lip edge
  (X +/-41.2725, Z 12.4965). The lip top is unchanged.
- The palm crest is at Z 35.8 through `palm_actual_max_z_mm`. The palm shape follows the parameter.
- `main()`: the split boxes reach Z 45, so the 35.8 crest is kept.

## 4. Clusters

Stresses are at 1000 N, written "friction 0.25 / frictionless" where the 15 degree rake matters.

| K-id | severity | resolved | how | depends on in-doubt claim |
|---|---|---|---|---|
| K-10 | critical | yes | Each track's tooth tip is a bridge anchored at both walls (print Z 3.2; spans 30.8 and 14.8). The overhang audit finds only these bridges and the roof bridges; no supports. | Bridge sag 0.2 to 0.4 mm is estimated. The design allows 0.4 (0.6 to the floor, 0.05 to the floor flare). |
| K-11 | critical | partly | One row with b = 58, t 2.1 and 0.6 flares. Tooth root 14.7 / 23.9 MPa across layers (v18 67 to 100). Holds to about 750 to 1220 N at 18 MPa, against v18's 180 to 410 N. The 9 MPa target is not met; see 11b. | Friction on the raked face; z_f = 28 not needed here. |
| K-12 | critical | partly | Land 2.15 wide with b = 58, 0.5 floor flares. The rocked arm is 0.86, not 1.4 to 1.8. Seated 16.3 / 25.4 MPa, rocked 19.9 / 29.2 across layers. Cracks at about 620 to 1100 N, against v18's 310 to 600 N. Target not met; see 11b. | Friction on the raked face; the rock is measured (0.92 deg at setting 50). |
| K-13 | major | yes | The frame guide-lip underside is 45 degrees from Z 7.4. The sled flange is bevelled parallel with 0.40 normal clearance. The audit does not flag the lip. Measured free lift 0.58. | none |
| K-14 | major | yes | Lip ridges, rooted in-plane on vertical walls, with tips 0.6 above the bed. All four sit on the inner legs, one per face, so wedge forces and moments cancel. Inner leg 3.0 MPa across layers; lip root 13.0 MPa in-plane. Outer legs and groove roofs carry no hook load. | Effective lip and leg lengths (7.5 and 10 mm) are assumed. |
| K-15 | major | yes | The grip seats on the deck (measured down-gap 0.002, contact). The tooth tip is 0.6 above the floor. Play: outboard 0.352, inboard 0.402, lift 0.803, side 0.402. | none |
| K-16 | major | yes | Loaded rock 0.919 deg (setting 50) and 1.314 deg (65), measured. The tooth keeps 0.879 and 1.085 of 1.2 mm. Bearing 14.4 to 19.6 MPa, in-plane compression. | none |
| K-17 | major | yes (tension), but undone by the 18.8 deck decision (8b) | Grip top +2 mm: A 465.4 mm2, I 2612 mm4. Top tension 15.4 MPa at setting 65, 10.5 at setting 50. Leg-bottom compression 23.2 MPa (under 34; over 17 if the target applies to compression). With the deck kept at 18.8: about 22.5 MPa at setting 65 (v18 level). | z_f = 28 assumed. |
| K-18 | major | partly | Sled section at a notch: A 650.6, I 3485, 0.5 floor flares. 16.3 / 17.1 / 18.1 / 19.3 MPa at settings 50 / 55 / 60 / 65, at the empty innermost notch (Y 35); v18 21.5 to 28.4. Over 17 at settings 60 and 65. | z_f = 28 assumed. |
| K-19 | major | yes | 45 degree chamfers on the four loaded corners: tooth roots 0.6, notch floors 0.5, inner-leg roof corners 0.4 (the hook path now), crimp root 1.0. A chamfer prints cleanly where a 0.5 radius gives one step. | none |
| K-20 | major (overstated) | partly | Sections at or under target are covered by the verdict. The index sections reach the verified fatigue line (about 5.7 MPa across layers for 2 x 10^4 rounds) at about 200 to 390 N per round. | Friction; how hard players pull. |
| K-21 | major | partly | The 15 degree rake raises the frictionless lift-out threshold from 16 deg (same grip with a 0 deg rake) to 25 deg, or 33 deg with friction 0.25; calculated. v18 verified: 17 to 28 deg (24 to 34). A released grip still slides to the palm wall. Pull-angle test in section 12. | Real pull angles were not measured. |
| K-22 | major | yes | Tilt about the tail edge. CAD: free from 2.5 to 6.0 deg between settings (0 to 6.0 when seated). As printed (calculated): about 2.7 to 4.7 deg typical, 3.1 to 3.9 worst. "Lift to the stop" always clears the tooth. | Verified print deviations; tooth sag 0.4 worst. |
| K-23 | major | yes | 0.35 loaded / 0.40 back. Both faces start above the bed (grip print Z 3.2; sled Z 13.8), so no first-layer foot. 0.05 to 0.25 left after growth. | none |
| K-24 | major | yes | 0.40 per side on rail heads and rib head; measured side play 0.402. The bed-level wall edges face the necks 2.6 mm away. | none |
| K-25 | major | yes | 0.4 x 45 degree reliefs on the grip outer bottom edge, the channel and groove mouths (Y -30 to 8) and the sled bottom edge. The lips start 0.6 off the bed at their tips. | none |
| K-26 | minor | yes | Rail flanks (and the new rib flanks) at 45 degrees; the audit finds nothing flatter on the sled. | none |
| K-27 | minor | partly | The land outboard of the Y 50 notch stops a flat grip at reach 75. A grip tilted past 2.5 deg still passes, which removal needs. | as K-21 |
| K-28 | minor | yes | Tail recess deleted. | none |
| K-29 | minor | partly | Sled body rebuilt as one hull (no deck-edge fins). The rib and rails are embedded 0.4 in the deck (no foot ledge). Grip and frame gaps of 0.04 to 0.27 were not re-measured. | none |
| K-30 | minor | yes | Mark 1.2 wide, 0.4 proud. | none |
| K-31 | minor | yes | Rail top 15.6, mark top 19.2, roofs 16.2, tooth tip 14.4 (print 3.2), lip tips 11.8 (print 0.6). The guide lip is a 45 degree face. | none |
| K-32 | minor | partly | 1.0 mm lead-ins on the rib and rail ends, 0.4 bed relief on the grip. The 56.8 mm window is unchanged; lowering and removal paths measured clear. | none |
| K-33 | minor | partly | Lower stresses than v18. Instructions line: keep the device out of hot cars (over 60 C). Not checked. | none |
| K-34 | minor | partly | No first-layer knife edges remain. The tooth is a 58 mm strip and the lips are wall-rooted. Not checked. | none |

## 5. Printing

All parts use a Bambu printer with a 0.4 mm nozzle, Generic PETG, 0.2 mm layers, no supports and textured or smooth
PEI. Grips and sled print at 100 % infill (the section stresses assume solid parts); the frame keeps v18's settings.
No brim. On an A1, if a corner lifts, add 3 mm brim ears on the sled corners.

| part | orientation | bed contact | steepest down-facing faces | bridges | size, margin to 256 bed |
|---|---|---|---|---|---|
| grip x 2 | underside down (Z 11.2 on the bed) | body footprint less the 0.4 relief, plus the lip roots | lip bottoms, tooth and roof flares, roof chamfers: all 45 deg | tooth tips at print Z 3.2: 2.1 wide, spans 30.8 (channel) and 14.8 (grooves), 126.8 mm2. Roofs at print Z 5.0: spans 30.8 and 14.8, 2890 mm2 | 80 x 52 x 19.6 |
| sled | underside down (Z 5.4 on the bed) | full footprint less the 0.4 relief | flange bevel, rail and rib flanks: 45 deg | none | 91.74 x 110 x 13.8 |
| frame A / B | as v18 | as v18 | guide-lip underside 45 deg | as v18 | 234 x 139 x 35.8 and 234 x 133 x 35.8; 11 mm to each X edge |

- Every load path crosses layers only where a flat print forces it:
  - the tooth and land bending (K-11, K-12; see 11b);
  - the inner-leg tension (3 MPa);
  - the crimp root (2.8 MPa).
- Everything else runs along the layers: grip body, sled section, lips, bearing.
- Overhang audit (faces flatter than 45 degrees above the first layer, on the print meshes):
  - grip: only the bridges above, plus slivers of 0.0 mm2 at print Z 9.36 to 9.44 where the crimp fillet meets the
    grip top;
  - sled: none;
  - frame: only v18's thumb-wall bottom rounds (print Z 0.02 to 0.54), which are not in this area.
- Slicer: let Bambu Studio use its bridge settings on the tooth tips. Thick bridges and slow bridge fan are the
  defaults. Check in the preview that the tooth-tip bridges run in X, wall to wall.

## 6. Hand steps (only those this design changes)

1. **Change a reach setting:**
   - Hold the crimp and lift the crimp end until it stops. It rises about 4 to 5 mm at the crimp; the lips meet the
     flanks.
   - Slide 5 mm per setting and lower it. The tooth drops into the notch under the grip's weight.
   - About 0.75 mm of fore-and-aft play when unloaded is normal.
2. **Remove a grip** (only the grip on the parking side; frame closed):
   - Set reach 75. Lift the crimp end to the stop.
   - Slide outboard about 7 mm until the tooth passes the end of the rib. Lower it flat.
   - Slide it to the palm end and lift it straight up.
3. **Fit a grip:**
   - Lower it flat at the palm end, tail toward the centre. Slide inboard: the lips run under the rib and rail flanks.
   - When the tooth meets the rib end, lift the crimp end to the stop, slide to the wanted setting and lower.

## 7. Stresses at 1000 N

Symbols:
- F = 1000 N pull. b = 58 mm (land width: rib 30 + rail heads 2 x 14). t = tooth width; w = land width.
- z_t = 15.0, the face contact centroid when seated. z_f = 28, the finger line, taken 2.8 below the crimp top
  (assumed). hp = hold-centre setting; y_h = hp - 45.
- Raked-face vertical force on the tooth: V = F tan 15 = 268 N frictionless, or F(sin15 - mu cos15)/(cos15 + mu sin15)
  = 17 N with mu = 0.25. It adds tension on the loaded side of both the tooth root and the land root.
- e = horizontal offset from the contact point to the centroid of the critical section.
- Hook uplift R = F(z_f - z_t)/(55 - y_h) = 260, 289, 325, 371 N at settings 50 / 55 / 60 / 65.

| section | formula | value (mu 0.25 / frictionless) | direction | target | met |
|---|---|---|---|---|---|
| tooth root at the flare base, Z 15.6 (t 2.1) | 6[F a + V e]/(b t^2) + V/(b t); a 0.6, e 1.211 | 14.7 / 23.9 MPa | across layers | 9 | no |
| tooth at the roof, Z 16.2 (3.3 wide) | same, a 1.2 | 11.7 / 15.9 MPa | across layers | 9 | no |
| land at the flare top, Z 14.3, seated (w 2.15) | 6[F a + V e]/(b w^2) + V/(b w); a 0.7, e 1.263 | 16.3 / 25.4 MPa | across layers | 9 | no |
| land, rocked (setting 50; tooth lifted 0.321, contact 14.72 to 15.6) | same, a 0.86, e 1.306 | 19.9 / 29.2 MPa | across layers | 9 | no |
| land at the floor, Z 13.85 (w 3.05), seated | same, a 1.15 | 13.1 / 18.1 MPa | across layers | 9 | no |
| face bearing | F/(b h); h 1.2 seated, 0.879 rocked | 14.4 seated / 19.6 rocked MPa | compression along layers | 34 (compressive strength higher) | yes |
| sled at the empty innermost notch Y 35 (A 650.6, I 3485, z_c 9.139, top 13.8) | F/A + M(13.8 - z_c)/I; M = F(z_t - z_c) + R(55 - 35) | 16.3 / 17.1 / 18.1 / 19.3 MPa (settings 50 / 55 / 60 / 65) | in-plane | 17 | 50, 55 only |
| sled between notches Y 30 (A 755.0, I 6295, z_c 9.908, top 15.6), setting 65 | same, M = F(z_t - z_c) + R(55 - 30) | 14.3 MPa | in-plane | 17 | yes |
| grip body at local -10 (A 465.4, I 2612, z_c 17.499, Z 11.2 to 20.8), setting 65 | top: F/A + F(z_f - z_c)(20.8 - z_c)/I | 15.4 MPa tension | in-plane | 17 | yes |
| same, bottom of the legs | F/A - F(z_f - z_c)(z_c - 11.2)/I | -23.2 MPa | in-plane | 17 (34 strength) | tension target yes; compression 23.2 |
| same, setting 50 (front contact R at local +5) | M = F(z_f - z_c) - 15 R | 10.5 MPa | in-plane | 17 | yes |
| grip body at local -25, setting 65 | M = F(z_f - z_t) - 15 R; M(20.8 - z_c)/I | 9.4 MPa | in-plane | 17 | yes |
| lip ridge root (on its wall), setting 65 | R/4 = 93 N per lip; 6(R/4)(0.7)/(L h^2), L 7.5 assumed, h 2.0 | 13.0 MPa; shear 6.2 | in-plane | 17 | yes |
| inner leg root, Z 16.2 (6.2 thick) | 2(R/4)/(L t_leg), L 10 assumed; wedge forces and moments cancel | 3.0 MPa (6 with Kt 2) | across layers | 9 | yes |
| outer legs, groove roofs | no lip, no hook load | 0 | - | - | yes |
| crimp root, Z 20.8 (78 x 14) | 6F(z_f - 20.8)/(78 x 14^2) | 2.8 MPa | across layers | 9 | yes |

At 18 MPa across layers the index holds:
- with friction 0.25: about 900 N (land, rocked) to 1220 N (tooth);
- frictionless: about 620 N (land, rocked) to 750 N (tooth).

The rocked land sets the limit: the index meets 9 MPa only up to about 310 N (frictionless) or 450 N (friction 0.25).

## 8. Interfaces

| interface | v18 | v19 here | affects | checked |
|---|---|---|---|---|
| sled length, channel, park | 110; channel and stops as v18 | unchanged | frame_seam | overlap 0.0 mm3 centred and parked |
| frame guide lip | flat underside Z 9.9 (5.1 mm overhang) | 45 deg underside, (X 46.369, Z 7.4) to (X 41.2725, Z 12.4965); top unchanged | frame_seam | audit clean; free lift 0.58 |
| sled flange | 91.738 wide, Z 5.4 to 9.4; deck 81.545 wide to Z 11.0 | edge X 45.869 vertical to Z 7.334; 45 deg bevel to X 42.0 at Z 11.2; 0.4 bed relief | frame_seam | normal clearance 0.40 by construction |
| seam boss vs flange | boss inner face X 46.0 | unchanged here. It limits side play to 0.131 to 0.14 at the seam, while the lip wall gives 0.5. frame_seam should keep the boss at X 46.27 or more, or accept 0.13. | frame_seam (K-02) | side play 0.14 measured at sled +40 |
| grip height vs palm height | grip 18.8, crimp 28.8, palm 33.8 | 20.8, 30.8, 35.8; 5 mm difference and 10 mm crimp kept | hands_table (palm and thumb-face heights, the crimp-palm pocket) | frame height 35.8 measured |
| frame split in `main()` | boxes to Z 35 | boxes to Z 45 | builder | frame A and B print 35.8 tall |
| drop-in window | 56.8 for a 52 grip | unchanged; rib and rail ends get 1 mm top lead-ins | hands_table | lowering at hold 101 and removal 65 to 101: 0.0 mm3 |
| win travel and reach settings | hp 50/55/60/65 = reach 90/85/80/75 | unchanged; notches at Y 35/40/45/50 | - | seated overlap 0.0 at all four |
| centre bridge vs grip tail | bridge Y +/-4; tail at hp - 45, 5 or more | unchanged | - | - |
| sled deck top | 11.0 | 11.2 | frame_seam, if it references the deck | - |
| rib profile | box +/-15 to Z 15.0 | dovetail, neck +/-12.8, 45 deg flanks Z 11.4 to 13.6, head +/-15 to Z 15.6 | - | audit clean |
| rail profile | neck +/-4, 36 deg flank Z 10.8 to 13.0, top 15.5 | neck +/-4.8, 45 deg flank Z 11.4 to 13.6, top 15.6 | - | audit clean |

## 8b. Decided after this design started (panel lead): can this grip and sled carry them?

Nothing below was rebuilt or measured. The numbers are calculated from the measured sections.

| decision | carried? | what changes, and the cost |
|---|---|---|
| (a) sled length 110.0; palm-wall stop at Y 111.787; parks 1.787 clear of the seam | yes | Nothing. My sled is 110.0 long and its end faces are where v18's are. Only the bottom edge (0.4 relief) and the flange (bevel) changed. |
| (a) seam boss inner face X +/-47.0 | yes | My flange edge is at X +/-45.869, so the boss clears it by 1.131 and no longer limits side play. The guide walls (X +/-46.369) give 0.50 per side. My measured 0.14 was against v18's boss at X 46.0. |
| (a) guide lip and sled flange are this area's to change | yes | As drawn: 45 degree lip underside from Z 7.4, flange edge to Z 7.334 with a 45 degree bevel, 0.40 normal clearance. The frame builder takes the `frame()` hunk of Appendix A. |
| (a) grip deck Z 18.8, crimp top Z 28.8 kept | yes, but K-17 reopens | Set `hold_base_top_z_mm` and `v19_grip_top_z_mm` to 18.8, `crimp_top_z_mm` to 28.8 and `palm_actual_max_z_mm` back to 33.8. Nothing else of mine moves: the index, lips, roofs and flares all sit at or below Z 16.5, inside the slab. The slab above the roofs thins from 4.6 to 2.6 mm: A about 305 mm2, I about 1267 mm4, z_c about 16.3 (the measured section less its top 2 mm). With z_f 26, setting 65 gives top tension about 22.5 MPa and leg compression about 35.7 MPa, back to v18's level: K-17 is open at settings 60 and 65. Side effects: hook uplift 15 % lower (220 to 314 N); the sled notch section 17.8 MPa at setting 65 (K-18 nearly met); the upward-pull threshold about 2.5 degrees lower (23 deg frictionless, about 31 with friction 0.25). No other part of the grip can give back the 2 mm without shrinking the index or the hook. Rows 1 and 2 of 11a lapse. |
| (a) reach settings 90 / 85 / 80 / 75 | yes | Unchanged: hp 50 / 55 / 60 / 65, notches at Y 35 / 40 / 45 / 50. |
| (b) stop nose: base local Y -45 to +32, Z 11.2 to 18.8, slots ending at local Y 8 | yes | My channel and grooves already end at local Y 8. The nose is solid from the bed and prints without support. Extend the base hull in `cartridge()` to length 77 (centre local -6.5) so the nose keeps the 0.4 x 45 degree bed relief. The tooth row (-15) and lips (-45 to -30) are untouched. Under the loaded rock the nose's far end drops about 0.4 mm (setting 50, beyond the sled end), so frame features below Z 11.2 there need 0.5 mm. When the nose stops on the palm wall, the index still carries the smaller pull through its loaded faces, as in play. Only an impact (the sled's momentum after the nose stops) pushes the back faces, and my back faces are raked 15 degrees the same way, so the sled could hop a notch. A vertical back face (rake on the loaded face only) would hold it, at about +15 % on the tooth or land stress; not drawn. |
| (b) crimp bar 88 mm with rounded ends | yes, with a print condition | The bar overhangs each side of the 80 mm base by 4 mm. That overhang needs a 45 degree underside from the base side (X +/-40, Z 14.5) to the bar end (X +/-44, Z 18.5), or a wider base. The base cannot pass X +/-40.8 below the guide-lip top (lip edge X +/-41.27 here), so the chamfer works only if the lip top stays below Z 14.5 (not checked). Run the 1.0 mm finger-face root chamfer across the full bar. |
| (b) sled rib ends at 55.0, flush with the sled end | yes; the "fifth seat" differs here | Rib prism Y 4 to 55 per half, lead-in at Y 54 to 55; my last land then runs 51.4 to 55.0. In this geometry the false seat is not v18's. A grip let go between reach 75 and the rib end (hp about 65 to 71) rests tilted about 2.3 degrees on its tooth tip on the last land. Between settings that rest drops into the next notch under a pull; here the grip slides off the end and runs to the stop nose. That player's pull then goes into the palm wall instead of the sled. The flush rib does not remove this; the stop nose limits it. A hump on the last land that sends the tooth back into the Y 50 notch would remove it, but it costs removal margin (tilt over 3.1 deg with a 16.0 hump); not drawn. Beyond the rib end (hp 71 or more) the grip sits flat and unlocked; it gets there only by being tilted over the last land, as in removal. |

## 9. Checked

All results come from the exported meshes of the build copy (`V19_EXPORT_ONLY=1 python build.py`). Each number was
checked once with the scripts in `work\sled_grips_print_first\`: `measure_lock.py`, `measure_rest.py`,
`measure_flares.py` and `measure_corners.py`, with JSON results beside them.

- **Seated, all four settings:**
  - overlap 0.0 mm3;
  - down-gap 0.002 (the grip sits on the deck);
  - outboard 0.352, inboard 0.402, lift to the lips 0.803, side 0.402;
  - after the 0.6 tooth flares and the roof chamfers: overlap still 0.0, lift 0.81 and side 0.41 (0.01 steps).
- **Loaded rock** (tail up about the sled end, Y 55, Z 11.2):
  - setting 50: 0.919 deg, tooth lift 0.321, 0.879 of 1.2 engaged;
  - setting 65: 1.314 deg, 0.115, 1.085.
- **Release scan** (front up about the tail edge, 0 to 9 deg in 0.25 steps): seated setting 55 is free to 6.0;
  between settings (57.5) it is free from 2.5 to 6.0.
- **Paths, all 0.0 mm3:**
  - tilted slide at 4 deg from hp 50 to 65 (re-run after the chamfers);
  - removal tilted from 65 to 72;
  - flat from 72 to 101;
  - lowering at 101 from 0 to 30 mm.
- **Sled in the frame:** overlap 0.0 centred and parked; free lift 0.58; side play 0.14 at sled +40 (the seam boss).
- **Sections:**
  - grip at local -10 and -25: A 465.4, z_c 17.499, I 2612, Z 11.2 to 20.8;
  - sled at notch Y 35 and 50: A 650.6, z_c 9.139, I 3485, top 13.8;
  - sled at Y 30 and 37.5: A 755.0, z_c 9.908, I 6295, top 15.6.
- **Land width on the rib** between notches 40 and 45: 2.15 at Z 14.3; 3.05 at Z 13.85.
- **Print sizes:**
  - frame A 234 x 139 x 35.8; frame B 234 x 133 x 35.8;
  - sled 91.74 x 110 x 13.8;
  - grip 80 x 52 x 19.6.
- **Overhang audit:** as in section 5.
- **Exact build.py edits:** Appendix A, a unified diff from v18 `cad\build.py` to the build copy (also saved as
  `work\sled_grips_print_first\build_v19.diff`).

## 10. Not checked

- No part was sliced or printed. Tooth-tip and roof bridge sag (0.2 to 0.4 mm) is an estimate.
- All stresses are hand calculations; there was no FEA. The assumed inputs are:
  - friction on the raked faces (0 or 0.25);
  - the finger line z_f = 28;
  - the effective lengths of the lip (7.5) and the inner leg (10);
  - Kt for the chamfered corners.
- The as-printed release window (2.7 to 4.7 deg typical, 3.1 to 3.9 worst) is calculated from the verified
  deviations, not simulated on an as-printed mesh.
- The upward-pull thresholds (25 / 33 deg, and 16 / 25 deg at a 0 deg rake) come from a quasi-static moment
  model, not a measurement.
- These were not re-run after the roof chamfers, because the chamfers sit above Z 15.8 and away from all contacts:
  the loaded rock, the release scan, removal and lowering.
- Frame guide-lip strength, and the outward wedge force the 45 degree lip puts on the frame walls.
- v18's own check section in `main()` (fasteners, model screens) was skipped with `V19_EXPORT_ONLY`.
- The K-29 grip and frame gaps of 0.04 to 0.27 mm; the 0.0 mm2 slivers at the crimp fillet.
- Creep, heat and drop (K-33, K-34).
- Fit against the other designers' changes (frame_seam boss, hands_table palm).

## 11a. Changed approved features

| feature | old | new | why | cluster |
|---|---|---|---|---|
| crimp height above the table | crimp top Z 28.8 | Z 30.8; the 10 mm ledge and 78 mm width are unchanged | the grip body under it is 2 mm deeper: I 1292 to 2612 mm4, top tension 15.4 MPa at setting 65 | K-17 |
| palm crest height | Z 33.8 | Z 35.8; shape unchanged | keeps the approved 5 mm crimp-to-palm difference | K-17 |
| crimp finger-face root | sharp corner | 1.0 x 45 deg chamfer (the face stays flat over its upper 9 mm) | the crimp root is one of the four loaded corners | K-19 |

The first two rows lapse under the panel's later decision to keep the grip deck at 18.8 and the crimp top at 28.8
(section 8b). The chamfer row stands.

## 11b. Needs the user's decision

1. **Index strength in a flat print** (K-11, K-12).
   - At the fixed 5 mm pitch with 58 mm of land, the tooth and land roots run 15 to 29 MPa across layers at 1000 N,
     against the 9 MPa target.
   - No flat-printed tooth reaches the target: tooth and land share the 5 mm. Even a 1.1 mm tooth leaves the rocked
     land at 9.3 MPa (friction 0.25) and the tooth itself near 50 MPa.
   - Choices:
     - (a) Build as drawn and pull-test to 1000 N before two people play. The index holds about 620 to 1220 N at
       PETG's 18 MPa, 1.5 to 3 times v18.
     - (b) Lower the design pull for the index to about 500 N.
     - (c) Print the grips on their side, so the tooth bends along the layers. This is a different grip, not drawn
       here, and the sled lands would still bend across layers.
   - **Default: (a).**
2. **Rake of the index faces** (K-21 against K-11, K-12).
   - 15 degrees holds a loaded grip against an upward pull to about 25 deg frictionless (33 deg with friction 0.25).
     If the faces are slippery it adds up to 60 % to the index stresses (the frictionless column in section 7).
   - 0 degrees gives the lowest index stresses (tooth 14.1, land 15.7 seated / 19.2 rocked) but lets go at about
     16 deg (25 deg with friction).
   - **Default: 15 degrees.** The coupon test in section 12 decides.

## 12. Risks and first-print tests

1. **Tooth-tip bridges** (30.8 mm in the channel, 14.8 in the grooves).
   - Print one grip and measure the tip height at mid-span.
   - Sag up to 0.4 is allowed: the tip keeps 0.2 above the floor and 0.05 from the floor flare.
   - If it sags more, lower `v19_notch_floor_z_mm` to 13.6 (floor flare to 0.4).
2. **Lock as printed.**
   - At each setting the grip drops in under its own weight.
   - Lifting the crimp end to the stop always clears the tooth (calculated window 2.7 to 4.7 deg, worst 3.1 to 3.9).
   - The grip slides with no bind on the lips.
3. **Index strength coupon.**
   - Print two coupons, each 20 mm of tooth row against 20 mm of land, one with a 15 degree rake and one with 0.
   - Pull each to failure. Scale by 58 / 20 and compare with section 7.
   - Then pull the assembled sled and grip to 1000 N.
4. **Upward-pull release.** Pull the crimp at 20, 25, 30 and 35 deg above level at 300 to 500 N and note where the
   grip lifts out (K-21).
5. **Sled in the frame.**
   - The sled runs the full travel with free lift of 0.4 to 0.6 and no bind on the 45 degree lips.
   - Watch the seam, where the boss leaves 0.13 (frame_seam).
6. **Lip roots.**
   - The first layer under the lips stays clear of the rail and rib necks (2.6 mm away).
   - The tail lifts about 0.8 before the lips catch.

## Appendix A. Exact build.py edits (v18 `cad\build.py` to `work\sled_grips_print_first\cad\build.py`, unified diff, no context lines)

```diff
@@ -20 +20 @@ P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
-       hold_base_width_mm=80.0,hold_base_length_mm=52.0,hold_base_bottom_z_mm=11.2,hold_base_top_z_mm=18.8,
+       hold_base_width_mm=80.0,hold_base_length_mm=52.0,hold_base_bottom_z_mm=11.2,hold_base_top_z_mm=20.8,
@@ -22 +22 @@ P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
-       crimp_width_mm=78.0,crimp_depth_mm=14.0,crimp_height_mm=10.0,crimp_top_z_mm=28.8,
+       crimp_width_mm=78.0,crimp_depth_mm=14.0,crimp_height_mm=10.0,crimp_top_z_mm=30.8,
@@ -64 +64,17 @@ P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
-       palm_actual_max_z_mm=33.8,crimp_to_palm_height_difference_mm=5.0)
+       palm_actual_max_z_mm=35.8,crimp_to_palm_height_difference_mm=5.0,
+       # ---- v19 sled_grips_print_first ----
+       # Index: one tooth row at local Y -15 spanning the rib and both rail heads (three tracks).
+       v19_tooth_local_y_mm=-15.0,v19_tooth_width_mm=2.1,v19_tooth_rake_deg=15.0,
+       v19_fit_loaded_mm=0.35,v19_fit_back_mm=0.40,
+       v19_rib_top_z_mm=15.6,v19_notch_floor_z_mm=13.8,v19_tooth_tip_z_mm=14.4,v19_roof_z_mm=16.2,
+       v19_flare_mm=0.6,v19_land_flare_mm=0.5,
+       v19_notch_y_mm=[35,40,45,50],
+       # Rails: 45 degree flanks, head half width 7.0, groove walls 0.40 clear.
+       v19_rail_neck_half_mm=4.8,v19_rail_flank_z_mm=[11.4,13.6],v19_groove_half_mm=7.4,v19_channel_half_mm=15.4,
+       v19_rib_neck_half_mm=12.8,
+       # Hook: four lip ridges on the two inner legs (under the rib flanks and the rails' inner flanks), tapered free lift.
+       v19_hook_y_mm=[-45.0,-30.0],v19_lip_tip_half_mm=6.0,v19_lip_free_lift_mm=[0.8,1.6],
+       # Grip seats on the deck; grip top 2 mm higher.
+       v19_deck_top_z_mm=11.2,v19_grip_top_z_mm=20.8,v19_bed_relief_mm=0.4,
+       # Frame guide lip: 45 degree underside from the wall at Z 7.4; sled flange bevel parallel, 0.4 normal clearance.
+       v19_lip_wall_z_mm=7.4,v19_flange_edge_top_z_mm=7.334,v19_flange_bevel_top_x_mm=42.0)
@@ -111 +127,3 @@ def frame():
-        lip=box(upper,outer,-guide_end,guide_end,P['guide_lip_bottom_z_mm'],P['guide_top_z_mm'])
+        # v19: 45 degree lip underside from the wall (X lower, Z 7.4) up to the lip edge (X upper).
+        zw=P['v19_lip_wall_z_mm'];zt=zw+(lower-upper)
+        lip=prism_y([(upper,zt),(upper,P['guide_top_z_mm']),(outer,P['guide_top_z_mm']),(outer,zw),(lower,zw)],-guide_end,guide_end)
@@ -147,0 +166,11 @@ def hook_female_profile(x):
+V19_TRACKS=lambda:[(-P['v19_channel_half_mm'],P['v19_channel_half_mm'])]+[(c-P['v19_groove_half_mm'],c+P['v19_groove_half_mm']) for c in (-29.0,29.0)]
+def _face_y(y_mid,z):
+    """Y of a raked face at height z, given its Y at the overlap mid-height (Z 15.0). +Y is outboard."""
+    return y_mid-(z-15.0)*math.tan(math.radians(P['v19_tooth_rake_deg']))
+def tooth_profile_yz(yc):
+    """One index tooth in (local Y, Z). Loaded face = +Y face, raked so the pull draws it down; back face
+    tapered the same way (a parallelogram); 45 degree flares from Z roof-flare (15.6, the rib top) up to the roof."""
+    t=P['v19_tooth_width_mm'];tip=P['v19_tooth_tip_z_mm'];roof=P['v19_roof_z_mm'];f=P['v19_flare_mm']
+    zf=roof-f
+    yl=lambda z:_face_y(yc+t/2,z);yb=lambda z:_face_y(yc-t/2,z)
+    return [(yb(tip),tip),(yl(tip),tip),(yl(zf),zf),(yl(zf)+f,roof+0.3),(yb(zf)-f,roof+0.3),(yb(zf),zf)]
@@ -149,5 +178,3 @@ def index_teeth():
-    """The grip's teeth, in cartridge-local coordinates."""
-    w=P['index_tooth_width_mm']/2;hx=P['index_tooth_half_x_mm']
-    rib=P['index_rib_top_z_mm'];roof=P['index_channel_roof_z_mm']
-    # Each tooth runs from its engaged depth in the rib up to the channel roof it hangs from.
-    return [box(-hx,hx,y-w,y+w,rib-h,roof) for y,h in zip(P['index_teeth_local_y_mm'],P['index_tooth_heights_mm'])]
+    """The grip's tooth row, in cartridge-local coordinates: one wall-to-wall tooth per track."""
+    prof=tooth_profile_yz(P['v19_tooth_local_y_mm'])
+    return [prism_x(prof,x0,x1) for x0,x1 in V19_TRACKS()]
@@ -156,4 +183,2 @@ def tail_recess():
-    """Deck recesses that let a tilted grip's tail swing down. Deck only: no rail or rib material."""
-    y0,y1=P['tail_recess_y_mm']
-    return [box(min(sx*b0,sx*b1),max(sx*b0,sx*b1),y0,y1,P['tail_recess_floor_z_mm'],P['sled_deck_top_z_mm']+0.001)
-            for b0,b1 in P['tail_recess_x_bands_mm'] for sx in (-1,1)]
+    """v19: no tail recess. The tilt pivots on the grip's tail edge, which stays on the deck."""
+    return []
@@ -160,0 +186,6 @@ def tail_recess():
+def notch_profile_yz(yc):
+    """Notch (space) in (sled Y, Z) for the +Y half around tooth centre yc: loaded wall on the +Y side."""
+    t=P['v19_tooth_width_mm'];fl=P['v19_fit_loaded_mm'];fb=P['v19_fit_back_mm'];fz=P['v19_notch_floor_z_mm']
+    lf=P['v19_land_flare_mm'];top=P['v19_rib_top_z_mm']+1.0;zl=fz+lf
+    yo=lambda z:_face_y(yc+t/2+fl,z);yi=lambda z:_face_y(yc-t/2-fb,z)
+    return [(yi(top),top),(yo(top),top),(yo(zl),zl),(yo(zl)-lf,fz),(yi(zl)+lf,fz),(yi(zl),zl)]
@@ -162,3 +193,2 @@ def index_notches():
-    """The rib notches, in sled coordinates for the +Y half."""
-    w=P['index_tooth_width_mm']/2+P['index_tooth_fit_mm'];hx=P['index_tooth_half_x_mm']+0.5
-    return [box(-hx,hx,y-w,y+w,P['index_notch_floor_z_mm'],P['index_rib_top_z_mm']+1.5) for y in P['index_positions_mm']]
+    """The notches through the rib and both rail heads, in sled coordinates for the +Y half."""
+    return [prism_x(notch_profile_yz(y),-37.0,37.0) for y in P['v19_notch_y_mm']]
@@ -167 +197,2 @@ def male_rail_profile(x):
-    return [(x-4,10.8),(x+4,10.8),(x+7,13.0),(x+7,15.5),(x-7,15.5),(x-7,13.0)]
+    n=P['v19_rail_neck_half_mm'];z0,z1=P['v19_rail_flank_z_mm'];top=P['v19_rib_top_z_mm']
+    return [(x-n,10.8),(x+n,10.8),(x+n,z0),(x+7,z1),(x+7,top),(x-7,top),(x-7,z1),(x-n,z0)]
@@ -171,0 +203,11 @@ def female_rail_profile(x):
+def rib_profile():
+    """v19: dovetail rib, head half width 15.0, neck half width 12.8, 45 degree flanks from Z 11.4 to 13.6;
+    the lips on the channel walls catch under these flanks."""
+    n=P['v19_rib_neck_half_mm'];z0,z1=P['v19_rail_flank_z_mm'];top=P['v19_rib_top_z_mm']
+    return [(-n,10.8),(n,10.8),(n,z0),(15.0,z1),(15.0,top),(-15.0,top),(-15.0,z1),(-n,z0)]
+def sled_body():
+    """v19 base: 0.4 mm bed relief, flange edge vertical to Z 7.334, 45 degree bevel up to the deck top."""
+    L=P['sled_length_mm'];r=P['v19_bed_relief_mm'];W=91.738;e=P['v19_flange_edge_top_z_mm']
+    dt=P['v19_deck_top_z_mm'];wt=2*P['v19_flange_bevel_top_x_mm']
+    s=lambda w,l,rad,z:rr(w,l,rad,z,z+0.001)
+    return Manifold.batch_hull([s(W-2*r,L-2*r,3-r,5.4),s(W,L,3,5.4+r),s(W,L,3,e),s(wt,L,3,dt-0.001)])
@@ -173 +215,2 @@ def sled():
-    bits=[rr(91.738,P['sled_length_mm'],3,5.4,9.4),rr(81.545,P['sled_length_mm'],3,9.1,11)]
+    bits=[sled_body()]
+    top=P['v19_rib_top_z_mm']
@@ -176 +219 @@ def sled():
-        bits.append(end(box(-15,15,4,54,10.8,P['index_rib_top_z_mm']),sign))
+        bits.append(end(prism_y(rib_profile(),4,54),sign))
@@ -179,2 +222,2 @@ def sled():
-    # Raised centre mark avoids cutting a notch into the structural bridge.
-    bits.append(box(-18,18,-.35,.35,18.7,19.1))
+    # Raised centre mark, 1.2 mm wide and 0.4 mm proud, top on the layer grid.
+    bits.append(box(-18,18,-.6,.6,18.7,19.2))
@@ -181,0 +225,3 @@ def sled():
+    # 1.0 mm x 45 degree lead-in on the top edge of the rail and rib outer ends.
+    lead=prism_x([(53.0,top+0.01),(54.01,top+0.01),(54.01,top-1.01)],-40,40)
+    for sign in (-1,1):m-=end(lead,sign)
@@ -188,0 +235,26 @@ def sled():
+def lip_section(xc,side,lift,g=None,tp=None,n=None):
+    """Lip ridge section in (X, Z) on the wall at xc+side*g; tip at xc+side*tp, top face 45 deg, parallel to the
+    flank (neck half width n) and 'lift' mm below it; bottom face 45 deg, cut off at the bed (Z 11.2).
+    Defaults: a rail groove (g 7.4, tip 6.0, neck 4.8)."""
+    g=P['v19_groove_half_mm'] if g is None else g;tp=P['v19_lip_tip_half_mm'] if tp is None else tp
+    n=P['v19_rail_neck_half_mm'] if n is None else n;z0=P['v19_rail_flank_z_mm'][0]
+    zt=z0+(tp-n)-lift;bed=P['hold_base_bottom_z_mm']
+    wall=xc+side*g;tip=xc+side*tp
+    top=(wall,zt+(g-tp))
+    if zt>=bed:
+        lo=max(bed,zt-(g-tp));xb=tip+side*(zt-lo)
+        pts=[(xb,lo),(wall,lo),top,(tip,zt)]
+    else:
+        xb=tip+side*(bed-zt);pts=[(xb,bed),(wall,bed),top]
+    return [(float(a),float(b)) for a,b in pts]
+def hook_lips():
+    """v19: four lips, all on the two inner legs. Each inner leg has one lip on its channel face (under a rib
+    flank) and one on its groove face (under the rail's inner flank), so their wedge forces cancel in the leg.
+    The outer legs carry no lip."""
+    y0,y1=P['v19_hook_y_mm'];l0,l1=P['v19_lip_free_lift_mm'];out=[]
+    ch=P['v19_channel_half_mm'];rn=P['v19_rib_neck_half_mm']
+    specs=[(0.0,s,ch,ch-1.4,rn) for s in (-1,1)]+[(xc,-1 if xc>0 else 1,None,None,None) for xc in (-29.0,29.0)]
+    for xc,side,g,tp,n in specs:
+        a=prism_y(lip_section(xc,side,l0,g,tp,n),y0,y0+0.01);b=prism_y(lip_section(xc,side,l1,g,tp,n),y1-0.01,y1)
+        out.append(Manifold.batch_hull([a,b]))
+    return out
@@ -190,8 +262,15 @@ def cartridge():
-    m=rr(80,P['hold_base_length_mm'],2,11.2,18.8,y=-19)
-    h0,h1=P['hook_local_y0_mm'],P['hook_local_y1_mm']
-    for x in (-29,29):
-        # Undercut lips over the tail hook only; a plain slot forward of it so the grip can tilt up.
-        m-=prism_y(hook_female_profile(x),h0,h1)
-        m-=box(x-7.3,x+7.3,h1,8,9.8-P['hook_lip_drop_mm'],P['hook_roof_z_mm'])
-    # Central channel clears the rib with room to swing; the teeth hang from its roof.
-    m-=box(-15.5,15.5,-46,8,10,P['index_channel_roof_z_mm'])
+    r=P['v19_bed_relief_mm'];b0=P['hold_base_bottom_z_mm'];top=P['v19_grip_top_z_mm'];roof=P['v19_roof_z_mm']
+    s=lambda w,l,rad,z:rr(w,l,rad,z,z+0.001,y=-19)
+    m=Manifold.batch_hull([s(80-2*r,52-2*r,2-r,b0),s(80,52,2,b0+r),s(80,52,2,top-0.001)])
+    ch=P['v19_channel_half_mm'];g=P['v19_groove_half_mm']
+    # Plain channel and plain grooves, full length, with 0.4 mm x 45 degree relief at the bed.
+    for i,(x0,x1) in enumerate([(-ch,ch)]+[(c-g,c+g) for c in (-29.0,29.0)]):
+        m-=box(x0,x1,-46,8,10,roof)
+        # Groove mouths are relieved only forward of the hook lips (the lips own the bed edge there).
+        m-=prism_y([(x0-r,b0-0.01),(x1+r,b0-0.01),(x1,b0+r),(x0,b0+r)],P['v19_hook_y_mm'][1],8)
+    for t in hook_lips():m+=t
+    # 0.4 mm x 45 degree chamfers where the two inner legs meet the channel and groove roofs (they carry the hook load).
+    for sx in (-1,1):
+        for xw,d in ((ch,-1),(29.0-g,1)):
+            tri=[(sx*(xw+d*0.4),roof+0.01),(sx*(xw-d*0.01),roof+0.01),(sx*(xw-d*0.01),roof-0.4)]
+            m+=prism_y(tri,-44.6,6.6)  # inside the body's 0.4 end reliefs: no protrusion past the ends
@@ -199 +278 @@ def cartridge():
-    profile=fillet_pts([(-7,18.5),(7,18.5),(7,28.8),(-7,28.8)],[.5,.5,2,2],n=12)
+    profile=fillet_pts([(-7,top-0.3),(7,top-0.3),(7,P['crimp_top_z_mm']),(-7,P['crimp_top_z_mm'])],[.5,.5,2,2],n=12)
@@ -200,0 +280,2 @@ def cartridge():
+    # 1.0 mm x 45 degree fillet chamfer at the finger-face root.
+    m+=prism_x([(-8.0,top-0.01),(-6.99,top-0.01),(-6.99,top+1.0)],-39,39)
@@ -351,2 +432,2 @@ def main():
-    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,35))+(whole^teeth)
-    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,35))-sockets
+    a=(whole^box(-clip_x,clip_x,-clip_y,0,-1,45))+(whole^teeth)
+    b=(whole^box(-clip_x,clip_x,0,clip_y,-1,45))-sockets
@@ -396,0 +478,3 @@ def main():
+    import os
+    if os.environ.get('V19_EXPORT_ONLY'):
+        print('V19_EXPORT_ONLY: parts exported, v18 check section skipped.',flush=True);return
```
