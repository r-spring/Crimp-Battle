# sled_grips, least change (designer: sled_grips_least_change)

Status: complete. Tags: (measured) = taken from the build copy's meshes; (build) = the build copy's own checks;
(calculated) = a formula in section 7 with measured or stated inputs; (estimate) = scaled from a verified v18 figure, needs
the test named. Build copy: `v19\review\panel\work\sled_grips_least_change\cad\build.py`, exit 0 with the final values.

## 1. Concept

v18's lock is kept: tail hook under the sled's dovetail rails, drop-in teeth in a notched centre rib, reach 90 / 85 / 80 / 75
mm (hold centres 50 / 55 / 60 / 65, 5 mm pitch), sled captured under the frame's guide lips, five parts printed flat, no
fasteners. Every change is a number or a small feature on an existing part:
- Two equal 1.2 mm teeth side by side at local Y -20 and -15, wall to wall (31 mm bridges), buttress section, loaded faces
  raked 10 degrees; notches move to Y 30 to 50.
- The grip rests on its legs on a deck raised 0.2 mm; tooth tips sit 0.8 mm above the notch floors.
- Fits opened for PETG, 0.4 mm bed-side reliefs, corner fills, a crimp root radius; guide lip underside on 45 degrees.
- The 5 mm pitch caps the lock: 25.6 MPa (tooth) and 24.6 MPa (land) across layers at 1000 N on one tooth, against 9.

## 2. Parameters

| Parameter | v18 | v19 | Why | Clusters |
|---|---|---|---|---|
| `index_teeth_local_y_mm` | [-20, -30] | [-20, -15] | both teeth near the front bearing, so the loaded rock lifts them less; equal share | K-11, K-16, K-22 |
| `index_tooth_heights_mm` | [2.0, 1.0] | [1.2, 1.2] | short root arm; tip at Z 13.8, 0.8 mm over the floor for bridge sag | K-11, K-10, K-15 |
| `index_tooth_half_x_mm` | 15.0 | 15.5 | tooth fused to both channel walls: a bridge held at both ends | K-10 |
| `index_tooth_fit_mm` | 0.25 | 0.40 | 0.8 mm play along the pull, survives as-printed growth | K-23 |
| `index_tooth_tip_width_mm` (new) | 2.0 (box) | 1.2 | buttress tooth: 1.3 mm at Z 13.9, 2.4 at the rib top (measured at rake 0), 45 degree flares into the roof | K-11 |
| `index_land_top_width_mm` (new) | 2.5 (box) | 1.8 | buttress land: 1.9 at Z 14.9, 4.3 at Z 13.05 (measured at rake 0) | K-12 |
| `notch_root_chamfer_mm` (new) | 0 | 0.6 | 45 degree chamfer at the foot of the loaded wall | K-12, K-19 |
| `index_rake_deg` (new) | 0 | 10.0 | loaded tooth and notch faces lean 10 degrees so the pull holds the tooth down | K-21, K-14, K-16 |
| `index_rake_pivot_z_mm` (new) | - | 14.4 | the raked faces lean about the contact mid-band; the 0.4 mm clearances stay | K-21 |
| `index_positions_mm` | [20, 25, 30, 35, 40, 45] | [30, 35, 40, 45, 50] | follows the teeth; Y 19 to 29 stays unnotched where the sled carries its full moment | K-18, K-11 |
| `sled_deck_top_z_mm` | 11.0 | 11.2 | the grip's legs rest on the deck, not on a tooth tip | K-15 |
| `tail_recess_y_mm` | [2, 46] | [4.5, 37.0] | clear of the centre bridge (Y 4); the deck carries the legs from Y 37 at every setting | K-28, K-15 |
| `tail_recess_x_bands_mm` | [[15.05, 24.5], [33.5, 40.7]] | [[15.0, 24.5], [33.5, 41.0]] | no 0.05 mm ledge, no sliver | K-29 |
| `groove_half_width_mm` (new) | 7.30 (in profile) | 7.40 | 0.40 mm per side on the rail heads; the hook lip points do not move | K-24 |
| `dovetail_top_z_mm` | 15.5 | 15.6 | rail top on the 0.2 mm layer grid | K-31 |
| `guide_lip_bottom_z_mm` | 9.9 | 10.0 | lip underside on the grid; sled vertical capture 0.6 mm (measured) | K-31, K-13 |
| `lip_chamfer_x_mm` (new) | - | 43.07 | lip underside is a 45 degree face from X 43.07 out to the channel wall | K-13 |
| `flange_chamfer_gap_mm` (new) | - | 0.5 | flange top corner chamfered 45 degrees, 0.5 mm normal gap to the lip face | K-13 |
| `bed_relief_mm` (new) | 0 | 0.4 | 0.4 mm x 45 degrees on bed-side mating edges of sled and grips | K-25 |
| `groove_roof_chamfer_mm` (new) | 0 | 0.6 (0.3 in the hook zone) | fills the groove roof corners | K-19, K-14 |
| `crimp_root_radius_mm` (new) | 0 | 1.5 | radius where the crimp face meets the grip body top | K-17, K-19 |
| `centreline_width_mm` | 0.7 | 1.2 | three perimeters | K-30 |
| `centreline_raised_height_mm` | 0.3 | 0.4 | two layers; top at Z 19.2 on the grid | K-30, K-31 |
| release tilt (`release_deg`) | 6.711 | 5.655 | shallower teeth clear sooner: atan2(h + 0.4, abs(y - pivot) - 0.35) + 1 degree | K-22 |

Unchanged: the hook (free lift 1.151 mm in CAD), hold centres, crimp top Z 28.8, rib top Z 15.0, channel roof Z 16.0,
sled length and width, grip 80 x 52 mm. Every part keeps its v18 footprint, so the 256 mm bed fit with 5 mm margins holds.

## 3. New and changed features

1. Grip teeth (`index_teeth()`): two prisms X -15.5 to 15.5 at local Y -20 and -15. Tip Z 13.8; loaded (outboard) face
   raked 10 degrees about Z 14.4 up to Z 15.2, then a 45 degree flare into the roof; back face 45 degrees from the tip.
2. Sled notches (`index_notches()`): five at Y 30 to 50, floor Z 13.0, loaded wall raked 10 degrees (the land overhangs the
   notch above Z 14.4), 0.6 mm root chamfer, back face 45 degrees. End block beyond notch 50: 2.75 mm (measured).
3. Grip seat: deck at Z 11.2; the tail recess runs Y 4.5 to 37.0, so the legs bear on the deck from Y 37 to 55.
4. Grooves (`hook_female_profile`, `cartridge`, `cartridge_sweep_y`): walls at +/-7.40 about each rail centre above the lip.
5. Bed reliefs: sled base is a hull of the plan shrunk 0.4 mm at Z 5.4 and the full plan from Z 5.8 (`sled_base`); grip base
   a hull of 79.2 x 51.2 at Z 11.2 and 80 x 52 from Z 11.6; 0.4 mm mouth reliefs on the grooves and the channel. The hook
   lips are not relieved: a relief would take from their 0.89 mm overlap.
6. Groove roof-corner fills: 0.3 mm from the tail (local -45) to the end of the hook zone, 0.6 mm from there to the terminal
   face (local +7). The 0.3 mm in the hook zone is what clears the rail's top corner at full tilt.
7. Crimp root radius 1.5 mm along the crimp face (local -7), X -39 to 39.
8. Guide lip (`frame()`): a 45 degree gusset under each lip from X 43.07 at Z 10.0 to the channel wall at Z 6.70; the lip
   keeps a 1.8 mm flat at Z 10.0 at its tip. Sled flange (`flange_chamfer_cut`, used in `sled()` and `sled_sweep_y()`):
   top outer corner chamfered 45 degrees, parallel to the gusset at 0.5 mm; vertical flange face X 45.869 from Z 5.8 to 6.49.
9. Centre mark on the centre bridge: 1.2 x 0.4 mm, Z 18.8 to 19.2.
10. Release tilt in the build: 5.655 degrees; the build records 0.594 mm of hook lift needed (build).

## 4. Clusters

| K | Severity | Resolved | How | In-doubt dependency |
|---|---|---|---|---|
| K-10 | critical | yes (calculated) | each tooth is a 31 mm bridge fused to both channel walls, tip 1.3 mm wide at Z 13.8, 0.8 mm above the notch floor for sag | sag of a 31 mm bridge taken as 0.4 mm or less; test 3 |
| K-11 | critical | no, miss stated | buttress tooth 1.2 mm deep: 25.6 MPa across layers at 1000 N on one tooth (17.1 at a 2/3 share) against 9; v18 67 to 100. At 18 MPa it lets go at about 700 N on one tooth (1050 N shared) | load share between the two teeth; across-layer strength 18 to 35 MPa |
| K-12 | critical | no, miss stated | buttress land 1.8 mm at the top, about 4.1 at the floor, 0.6 mm root chamfer: 24.6 MPa across layers at 1000 N (top-edge contact) against 9; v18 21 to 32 | same as K-11 |
| K-13 | major | mostly | 45 degree gusset under the lip, flange chamfered parallel at 0.5 mm; the lip tip keeps a 1.8 mm horizontal ledge at Z 10.0 (the capture face); capture 0.6 mm (measured) | droop of the 1.8 mm ledge (not checked); frame_seam owns the lip |
| K-14 | major | partly | rake lowers the hook uplift to 121 to 353 N at 1000 N (v18 218 to 410); leg 3.6 mm (was 3.7); 0.3 mm roof fills. Outer leg root 4.4 to 23.5 MPa across layers (9); roof corner 9.5 to 50.6 MPa in-plane (17) | effective length 12 to 22 mm bracketed by the skeptic; rake force taken frictionless |
| K-15 | major | yes (measured) | lowered 0.05 mm the grip meets the deck only (Y 37 to 55, Z 11.15 to 11.2), not the teeth; centre of mass 1.68 mm inside the support at setting 50. Play stays 0.8 mm along and 1.15 mm up, needed for the release | - |
| K-16 | major | partly | equal teeth near the front bearing; the rock (as for vertical faces) lifts them 0.13 to 0.64 mm, leaving 37.5 to 60 mm2 on both teeth (v18 51 to 70), bearing 16.7 to 26.7 MPa in-plane (17) | whether the raked wall stops the rock (not computed) |
| K-17 | major | partly | crimp root radius 1.5; body at local -12: top 13.1 to 23.2 MPa (17), legs -16.5 to -37.0 MPa (v18 +23 to +28 and -36 to -46); over 17 at settings 55 to 65 | S-04's +2 mm is decision 12.2 |
| K-18 | major | partly | notches moved out to Y 30 to 50, 0.6 mm root chamfer, sled printed solid: 14.9 to 20.0 MPa (v18 21.5 to 28.4); over 17 at settings 55 to 65 with the finger line above Z 25, by up to 18 percent | finger line Z 23.8 to 26.3 from the skeptic |
| K-19 | major | mostly | tooth roots (45 degree flares), notch floors (0.6 chamfer), groove roofs (0.6 / 0.3 fills), crimp root (r 1.5), lip root (45 degree gusset); rail foot unchanged; seam sockets and thumb wings belong to frame_seam and hands_table | rail foot not checked |
| K-20 | minor | partly | lock sections still above the 6 to 7 MPa across-layer fatigue estimate; the tooth root runs at a quarter to a third of v18's stress, the land about as v18 | fatigue allowables are estimates |
| K-21 | major | partly | 10 degree rake: release at about 26 degrees above level frictionless, 32 with tooth friction 0.25 (pad Z 24.78), level with v18's 25.2 / 31.5 (rake 0 would give about 21 / 28); rule: forearm on the table; E-03 pull test (test 2) | thresholds are estimates; pull direction not measured |
| K-22 | major | yes (measured, calculated) | release tilt 5.655 degrees; free window 3.5 to 10.4 degrees at hold 57.5 (measured at rake 0; the rake-10 build passes its tilted reindex); as printed 0.44 to 0.50 mm of lift used at 4.07 to 4.66 degrees against 0.80 mm (0.64 worst) | as-printed loss model taken from v18's simulation |
| K-23 | major | yes (calculated) | 0.40 mm per face: after the as-printed loss of 0.20 to 0.30 mm, 0.20 to 0.10 mm stays; 45 degree back faces lead in | same loss model |
| K-24 | major | yes (calculated) | grooves 0.40 mm per side: 0.20 to 0.10 mm after the same loss (v18 0.30 to 0.00) | same loss model |
| K-25 | major | yes, except the hook lips | 0.4 mm reliefs on the sled bottom edge, grip base, groove and channel mouths; hook lips not relieved (overlap); frames: frame_seam | - |
| K-26 | minor | accepted | flank kept at 36 degrees; its droop comes off the hook's free lift, which keeps 0.30 mm margin (0.14 worst) at the release | - |
| K-27 | minor | partly | no stop built; hand step: never leave a grip between notches or outboard of the 65 setting | - |
| K-28 | minor | yes | tail recess starts at Y 4.5, clear of the centre bridge at Y 4 | - |
| K-29 | minor | partly | 0.05 mm ledge and band slivers removed; deck-edge fins and small grip gaps not re-measured; all meshes watertight (build) | - |
| K-30 | minor | yes | centre mark 1.2 mm wide, 0.4 mm high | - |
| K-31 | minor | yes | rail top 15.6, lip underside 10.0, centre mark top 19.2: all on the 0.2 mm grid | - |
| K-32 | minor | partly | no lead-in built; hand step: lower the grip flat at the palm end, hook end first | - |
| K-33 | minor | partly | lock stresses well below v18's but above half strength at 1000 N; store away from heat over 50 C | creep data not measured |
| K-34 | minor | partly | store grips off the sled; teeth are now fused at both ends and the reliefs dull the first-layer edges; hook lips unchanged | - |

## 5. Printing

- All five parts flat, underside on the bed, as exported. No supports anywhere. 0.4 mm nozzle, 0.2 mm layers, PETG.
- Sled and grips at 100 percent infill: the sections in section 7 assume solid parts (this also answers K-18's print note).
- Grip: each tooth is a 31 mm bridge across the channel, tip 2.6 mm above the bed; 0.4 mm of sag is allowed. The raked face
  recedes as it rises (no overhang); the flares and back faces are 45 degrees. Groove roofs bridge as in v18.
- Sled: notch walls lean 10 degrees (80 degrees from horizontal); back faces recede at 45 degrees; the flange chamfer faces up.
- Bed reliefs are 0.4 mm at 45 degrees. First-layer compensation: 0 on the grips (it would cut the hook lip overlap by
  0.075 to 0.15 mm); 0 to 0.15 mm on the sled.
- Frame lip (frame_seam's part): the 45 degree gusset prints unsupported; the 1.8 mm flat at the lip tip is a short horizontal
  ledge, outside the 45 degree rule (not checked; its droop comes off the 0.6 mm capture).

## 6. Hand steps changed

1. Change reach: lift the front of the grip about 5 degrees (teeth clear at 3.5, the hook stops it near 10.4), slide 5 mm,
   lower. v18 needed 6.7. If it will not lift, push it toward the sled centre first, through its 0.8 mm of play (the raked faces hold under a pull).
2. Check the seat: the grip sits flat on its legs and moves about 0.8 mm along the rails.
3. Squeeze with the forearm on the table and pull level (K-21).
4. Never leave a grip between notches or outboard of the 65 setting (K-27). Drop it in at the palm end flat, hook end first
   (K-32).
5. Store the grips off the sled (K-34).

## 7. Stresses

1000 N on the crimp. Targets: 17 MPa in-plane, 9 MPa across layers. z_f = finger line, Z 23.8 to 26.3; z_t = tooth contact,
Z 14.4 (mid-band) or 14.75 (top edge); hp = hold centre; y_s = section Y; y_t = hp - 17.5 (mid tooth).

| Section | Formula | Inputs | v18 | v19 | Target | Status |
|---|---|---|---|---|---|---|
| Tooth root, across layers, one tooth | 6 F d / (b W(z)^2), max over z | b 31, W(z) from the profile, d = z - z_t | 67 to 100 | 25.6 at Z 15.2 (mid-band); 15.5 top edge; 22.9 at rake 0 | 9 | miss x2.8; x1.9 at a 2/3 share |
| Land root, across layers, one land | 6 F d / (b W(z)^2), max over z | b 30, d = z_t - z | 21 to 32 | 24.6 at Z 13.6 (top edge); 17.1 mid-band; 22.5 at rake 0 | 9 | miss x2.7; x1.8 at a 2/3 share |
| Tooth / land shear | F / (b W) | root widths | - | about 7.7 / 10.9 | 9 | land over by 21 percent on one tooth |
| Tooth bearing, in-plane | F / (30 e) | e = engaged depth; 1.2 nominal; 0.56 to 1.07 after the rock | 90 mm2 doc, 51 to 70 rocked | 13.9 shared, 27.8 one tooth nominal; 16.7 to 26.7 shared rocked | 17 | rocked: over at every setting with the CAD free lift (18.2 to 26.7); as printed, under only at 65 |
| Sled Y 19, unnotched, setting 65 (full moment) | F/A + F (z_f - cz) / S | A 699.9, cz 9.767, I 5763, top 15.6, S 988 (measured) | - | 15.6 to 18.1 | 17 | over by up to 6 percent |
| Sled notch-30 floor, Y 30.35 | F/A + M/S, M = F (z_t - cz) + F (z_f - z_t)(55 - y_s)/(100 - hp) | A 639.9, cz 9.37, I 4567, S 733 (measured) | 21.5 to 28.4 | 65: 17.5 to 20.0; 60: 16.4 to 18.5; 55: 15.6 to 17.4; 50: 14.9 to 16.6 | 17 | over at 55 to 65, up to 18 percent |
| Sled Y 45.35 / 50.35 | same | A 673.5, cz 9.436, I 4626, S 750 (measured) | - | 11.6 to 12.5 (setting 65) | 17 | under |
| Grip body, local -12, top | F/A + M/S_top | A 299.4, cz 16.294, I 1259, top 18.8, S_top 502 (measured); M from the skeptic's K-17 moments | +23 to +28 | 65: 18.3 to 23.2; 60: 17.3 to 21.8; 55: 14.9 to 19.1; 50: 13.1 to 16.9 | 17 | miss up to x1.36 |
| Grip body, local -12, legs | F/A - M/S_bot | bottom 11.2, S_bot 247 (measured) | -36 to -46 | -16.5 to -37.0 | 17 (no compression allowance given) | over in compression |
| Hook uplift R | F [(z_f - z_t) - tan(r)(55 - y_t)] / (95 - hp) | r 10 degrees, frictionless | 218 to 410 N | 50: 121 to 176; 55: 158 to 220; 60: 206 to 277; 65: 269 to 353 N | - | - |
| Outer leg root, across layers | 0.76 R / L x (3.7/3.6)^2 | L 12 to 22 mm (skeptic) | 7.5 to 26 | 4.4 to 23.5 | 9 | miss x2.6 at setting 65, L 12 |
| Groove roof corner, in-plane | 1.72 R / L | same | 17 to 59 | 9.5 to 50.6 | 17 | miss x3.0 at setting 65, L 12 |

Release under an upward pull (K-21), up / pull at the finger face, pad Z 24.78 (estimate: the skeptic's verified v18 path
figures, onset 0.27 to release 0.47 frictionless and 0.43 to 0.61 at friction 0.25, scaled by v19's clearing tilt 3.5 / 6.3
degrees; the rake adds 0.571 tan r at release, from the skeptic's 20 degree figures):

| Case | Frictionless | Tooth friction 0.25 |
|---|---|---|
| v18 (verified) | 0.47 (25.2 deg) | 0.61 (31.5 deg) |
| v19 rake 0 | 0.38 (20.8 deg) | 0.53 (27.9 deg) |
| v19 rake 10 (built) | 0.48 (25.6 deg) | 0.63 (32.2 deg) |
| v19 rake 15 | 0.53 (28.0 deg) | 0.68 (34.2 deg) |

Lock stresses by rake (`lock_stress.py`, calculated, one tooth): rake 0: tooth 22.9, land 22.5; rake 10: 25.6, 24.6;
rake 15: 27.2, 25.8.

## 8. Interfaces

| Interface | With | This design | Needs from the other area |
|---|---|---|---|
| Guide lip and sled flange | frame_seam | lip underside Z 10.0; 45 degree gusset from X 43.07 to the wall (Z 6.70 at X 46.369); 1.8 mm flat at the tip; flange chamfer parallel at 0.5 mm; capture 0.6 mm | build the lip as in `frame()` of the build copy; chamfer the lip ends at the seam |
| Seam vertical step | frame_seam | the sled's capture is 0.6 mm; a step s at the seam leaves 0.6 - s on the low side | keep s under 0.3 mm (not checked) |
| Seam boss and channel width | frame_seam, docs_checks | flange edge unchanged at X 45.869; only Z 5.8 to 6.49 of it is vertical now | keep 0.4 mm or more to the boss face |
| Sled length, park clearance, win travel | frame_seam, hands_table | unchanged; sled end (the grip's front bearing) at Y 55 | - |
| Grip height and palm height | hands_table | crimp top Z 28.8 unchanged; S-04's +2 mm not built | decision 12.2 |
| Pocket, reach settings | hands_table | hold centres 50 to 65 and terminal face (hold + 7) unchanged | - |
| Drop-in window | frame_seam, hands_table | unchanged 56.8 mm; hand step only | - |
| Bed-side mating faces | frame_seam, hands_table | sled and grips relieved 0.4 mm; hook lips not | frames add their own reliefs |
| Index pitch and flank angle | hands_table | 5 mm: tooth 1.3 to 2.4 mm, land 1.8 to 4.1, fit 0.4 per face; loaded faces raked 10 degrees | pull taken as level to 25 degrees in their load cases |
| Hook free lift and release tilt | docs_checks | free lift 1.151 mm CAD; release 5.655 degrees, 0.594 mm needed (build); window 3.5 to 10.4 degrees | record these in the docs and checks |
| Hook lip overlap and groove float | docs_checks | 0.89 mm per side centred; 0.40 mm groove float can take one side to 0.79 (calculated) | - |
| Win-stop contact face | hands_table | grip base loses its lowest 0.4 mm to the relief, about 32 mm2 of the 271.1 mm2 base contact (calculated) | count it in the stop area |
| Slicer settings | frame_seam, hands_table | grips: no first-layer compensation; sled: 0 to 0.15 mm; sled and grips 100 percent infill | - |
| Clearance asserts | docs_checks | tooth 0.40 per face, grooves 0.40 per side, capture 0.60, lip to flange 0.5 normal | add clearance checks at these values (the build tests overlap only) |

## 9. Checked, and the exact build.py edits

Each run or calculation was done once.

- Build copy at rake 0: exit 0, all motion, sweep, path and retention checks clear, max overlap 7e-15 mm3 (build).
- Build copy at rake 10 (final): exit 0; retention failures 0; max motion overlap 6.7e-15 mm3; fixed, sweep and path
  overlaps 0; all print meshes watertight; release 5.655 degrees, 0.594 mm of hook lift needed, nominal tooth bearing
  74.4 mm2 (build).
- Meshes at rake 0 (`measure_v19.py`, saved in `measure_v19.json`): the sled and grip sections in section 7; tooth tip
  Z 13.8; tooth gaps 2.6 mm at Z 15.0 and 3.7 at Z 13.9 (teeth 2.4 and 1.3); lands 1.9 at Z 14.9 and 4.3 at Z 13.05, end
  block 2.75; the seat (14.8 mm3 overlap only on the deck, Y 37 to 55); grip centre of mass local -11.32; free tilt window
  3.5 to 10.4 degrees; sled lift 0 mm3 at 0.6 mm, 9.4 mm3 at 0.65 mm. The rake does not change the sections, seat or lift.
- `lock_stress.py` at rake 0, 10 and 15 (calculated).
- Hand calculations in section 7 from these inputs.

Exact edits: the full diff against v18's `build.py` is `v19\review\panel\work\sled_grips_least_change\build_v18_to_v19.diff`
(22 hunks, 95 lines added, 30 removed). By function:

- `P`: the values in section 2, plus `index_tooth_tip_width_mm=1.2`, `index_land_top_width_mm=1.8`,
  `notch_root_chamfer_mm=0.6`, `index_rake_deg=10.0`, `index_rake_pivot_z_mm=14.4`, `lip_chamfer_x_mm=43.07`,
  `flange_chamfer_gap_mm=0.5`, `bed_relief_mm=0.4`, `groove_half_width_mm=7.40`, `groove_roof_chamfer_mm=0.6`,
  `crimp_root_radius_mm=1.5`.
- `frame()`, after the lip box:
  ```python
  xc=P['lip_chamfer_x_mm'];zl=P['guide_lip_bottom_z_mm'];zw=zl-(lower-xc)
  lip=lip+prism_y([(xc,zl+0.01),(lower+0.01,zl+0.01),(lower+0.01,zw-0.01)],-guide_end,guide_end)
  ```
- `hook_female_profile`:
  ```python
  return [(x-3.454545,9.8-d),(x+3.454545,9.8-d),(x+7.3,12.62-d),(x+g,12.62-d),(x+g,r),(x-g,r),(x-g,12.62-d),(x-7.3,12.62-d)]
  ```
- `index_teeth()`, loop body:
  ```python
  t=math.tan(math.radians(P['index_rake_deg']));z0=P['index_rake_pivot_z_mm']
  for y,h in zip(P['index_teeth_local_y_mm'],P['index_tooth_heights_mm']):
      front=y+1.25-f;tip=rib-h;back_tip=front-wt
      f_tip=front+(z0-tip)*t;f_top=front+(z0-rib-0.2)*t
      prof=[(back_tip,tip),(f_tip,tip),(f_top,rib+0.2),(f_top+(top-rib-0.2),top),(back_tip-(top-tip),top)]
      out.append(prism_x(prof,-hx,hx))
  ```
- `index_notches()`, loop body:
  ```python
  for n in P['index_positions_mm']:
      wall=n+1.25;back_rib=n-3.75+lt;back_fl=back_rib+(rib-fl)
      w_ch=wall+(z0-fl-ch)*t;w_top=wall+(z0-top)*t
      prof=[(back_fl,fl),(w_ch-ch,fl),(w_ch,fl+ch),(w_top,top),(back_rib-(top-rib),top)]
      out.append(prism_x(prof,-hx,hx))
  ```
- `male_rail_profile`: top from `P['dovetail_top_z_mm']`.
- New `flange_chamfer_cut(length,y0)`: triangle (xc-(9.4-k)-0.01, 9.41), (46.6, 9.41), (46.6, k-(46.6-xc)) with
  k = zl - 0.5 sqrt(2), both sides. New `sled_base(length,y)`: hull of `rr(w-2e, L-2e, 3-e, 5.4, 5.41, y)` and
  `rr(w, L, 3, 5.4+e, 9.4, y)`.
- `sled()` and `sled_sweep_y()`: `sled_base`, deck to 11.2, centre mark `box(-18,18,-hw,hw,18.7,18.8+0.4)`, minus
  `flange_chamfer_cut(L+2,-L/2-1)`.
- `cartridge()`: base hull of `rr(79.2,51.2,1.6,11.2,11.21,y=-19)` and `rr(80,52,2,11.6,18.8,y=-19)`; plain slot at +/-g;
  groove-mouth reliefs (h1 to 8) and channel-mouth relief (-46 to 8); roof-corner fills 0.3 mm from -45 to h1 and 0.6 mm
  from h1 to `hold_terminal_face_local_y_mm`; crimp root fillet
  `box(-39,39,-7-rf,-6.9,18.79,18.8+rf)-cyl_x(2*rf,-40,40,y=-7-rf,z=18.8+rf)`.
- `cartridge_sweep_y()`: slot at +/-g.
- `release_deg`: `max(math.degrees(math.atan2(h+0.4,abs(y-pivot_local)-0.35)))+1.0`.

## 10. Not checked

- No print, pull test or FEA. Every stress is a beam formula.
- K-21 thresholds for v19 are estimates scaled from the skeptic's v18 figures, not solved from contact positions.
- At rake 10 only the build's checks ran; tooth and land widths at rake 10 are from the profile formulas, and the tilt window
  was measured at rake 0.
- Whether the raked faces stop the loaded rock; the K-16 bearing figures assume the rock of vertical faces.
- The 2/3 load share between the teeth; bridge sag of the 31 mm teeth; droop of the lip's 1.8 mm ledge.
- The as-printed simulation was not rerun for v19's fits; K-22 to K-24 margins use v18's losses.
- Hook leg and roof (K-14): the skeptic's formulas with v19's uplift, no new slice.
- Deck-edge fins and small gaps (K-29), fatigue (K-20), creep and heat (K-33), drop (K-34).
- Lead-ins at the rail and rib ends (K-32) and a stop outboard of 65 (K-27) are not built.

## 11. Changed approved features

| Feature | Old | New | Why | Cluster |
|---|---|---|---|---|
| Teeth | 2.0 and 1.0 mm boxes at local -20 / -30, 90 mm2 documented bearing | two 1.2 mm buttress teeth at -20 / -15, raked 10 degrees, wall to wall, 74.4 mm2 nominal | print, root arm, release angle | K-10, K-11, K-16, K-21 |
| Notches | six, Y 20 to 45, vertical walls | five, Y 30 to 50, raked walls, root chamfer | sled section, land strength | K-12, K-18 |
| Grip seat | on tooth 1's tip, underside 0.2 mm off the deck | on its legs on the deck at Z 11.2 | stable seat | K-15 |
| Crimp face root | sharp, flat face from Z 19.0 | 1.5 mm radius, flat face from Z 20.3; crimp top Z 28.8 unchanged | body stress | K-17, K-19 |
| Guide lip (frame halves) | flat 5.1 mm at Z 9.9 | 45 degree gusset plus 1.8 mm flat at Z 10.0; sled flange chamfered | printable lip | K-13 |
| Release tilt | 6.711 degrees | 5.655 degrees | shallower teeth | K-22 |

## 12. Needs the user's decision

1. Rake on the loaded tooth and notch faces. Default: 10 degrees (built). Either 0 degrees (tooth and land 10 to 12 percent
   less stressed, but the grip lets go under an upward pull about 4 degrees sooner than v18) or 15 degrees (2.5 degrees more
   margin on the pull, 6 percent more stress; at 0.4 mm fit the tilted release then grazes the overhang). The pull test
   (test 2) on the first print tells whether 10 is enough.
2. S-04's +2 mm on the grip roof and palm (K-17, K-14). Default: not built. Building it would bring the body section near
   17 MPa (not computed), but moves the crimp to Z 30.8 and the palm with it (hands_table), and the 2 mm higher finger line
   adds about 2 MPa to the sled sections and 20 percent to the hook uplift.

## 13. Risks and first-print tests

1. Lock strength (K-11, K-12): the biggest risk. Load one grip at setting 65 in steps to 1000 N (hanging weight or crane
   scale), 10 s each step; watch the tooth roots and land roots. A crack below 700 N means the across-layer strength is under
   18 MPa.
2. Upward pull (K-21): E-03's test. One grip on the sled, pull the bar at 0, 15 and 30 degrees above level to 300 N. Pass:
   no lift at 15 degrees. If it lifts at 30, set `index_rake_deg` to 15.
3. Tooth bridges (K-10, K-15): the grip sits flat on its legs; tooth tips at least 2.2 mm above the grip underside.
4. Reach change (K-22): at each setting the grip lifts out at about 5 degrees and drops in 5 mm along by hand, no force.
5. Fits (K-23 to K-25): the grip slides on the rails without binding; about 0.8 mm of play along the rails.
6. Hook (K-14): during test 1, look for whitening at the outer leg root and groove roof corners.
7. Bearing (K-16): after test 1, look for crushed loaded faces on the teeth and lands.
8. Sled capture (K-13): the frame's lip prints clean; the sled lifts no more than 0.6 mm under the lips.
