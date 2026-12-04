## K-14 Tail hook: first-layer wedges, leg and roof bending under uplift

**Claim as understood.** Each grip's tail is held down by four undercut lips that are the grip's first layers. At
1000 N the pull's couple lifts the tail with 245 to 740 N, which peels the lips (7 to 17 MPa across layers) and
bends the 3.7 mm outer leg (11.5 to 25 MPa across layers) and the 2.2 mm groove roof (32 to 39 MPa in-plane).

**Method.** `verify_M2.py`, on `v18/assembly/adjustable_crimp_b.stl`, `v18/print/adjustable_crimp_b.stl` and
`v18/assembly/low_captured_sled.stl`. Lip, leg, roof and rail sizes: rays through the meshes, face normals, and
the lip cut out as a solid. Catch lift: bisection on the boolean overlap of the lifted grip and the sled.
Loaded pose: for a front-down tilt the grip without its lips is lowered until it rests on the sled; the pose is
the largest tilt at which the lips still clear the rail flanks. The contacts are read from the overlap when
that pose is pushed 0.02 mm down, then 0.02 mm up. Rigid parts, grip and sled only.

Formulas (calculated, inputs measured): couple M = F (z_f - z_t), z_t = 14.0 (half way between notch floor 13.0
and rib top 15.0), z_f = 23.8 to 28.8 as in the claim, so 9.8 to 14.8 N.m. Uplift R = M / L, L from the front
contact to the hook contact. Per lip V = R / 4, flank angle a = 36.254 degrees, normal force V / cos a, wedge
force V tan a. Bearing on the flank = R / A_plan, A_plan = 4 x overlap x length = 39.0 mm2 (the same number as
the uplift over the catch area, which is what the claimed "peel" is). Second peel formula: linear stress on the
layer plane at print Z 0.6 under lip and leg (4.07 x 11.0 mm), load eccentric by 2.44 mm. Leg root, plane
Z 16.6, t = 3.7: V / (b t) + 6 V (e + h tan a) / (b t^2), e = 2.593 (contact centre to leg centre line),
h = 5.075 (contact centre up to the root). Roof at the corner, t = 2.2: V tan a / (b t) + 6 V (e_r + h_r tan a)
/ (b t^2), e_r = 0.743, h_r = 6.175. b is the length that resists (assumed).

| quantity | claimed | measured | unit |
|---|---|---|---|
| lip length (four lips, world Y 10.0 to 21.0 at setting 55) | 11.0 or 12 | 11.0 (measured: faces, and volume 5.677 mm3 / section) | mm |
| lip section, width x height | 1.186 to 1.19 x 0.87 | 1.186 x 0.870 (measured) | mm |
| lip tip and root from the rail centre | 6.114, 7.300 | 6.114, 7.300 (measured) | mm |
| lip Z | 11.20 to 12.07 | 11.20 to 12.07 (measured) | mm |
| lip width at print Z 0.1 / 0.3 / 0.5 / 0.7 / 0.9 | 1.05 / 0.78 / 0.50 / 0.23 / 0 | 1.050 / 0.777 / 0.505 / 0.232 / 0 (measured, print STL) | mm |
| overlap of lip under rail head (rail half width 7.0) | 0.886 to 0.89 | 0.886 (measured) | mm |
| sideways float, and overlap with the grip to one side | 0.3, 0.59 | 0.300, 0.586 (measured) | mm |
| lift before the lips catch | 1.15 | 1.150 (measured, bisection) | mm |
| flank angle above horizontal, lip and rail | 36.3 | 36.25 on both, parallel (measured) | deg |
| contact strip after the catch, along the flank | 1.10 | 1.099 (measured) | mm |
| contact strip height on the rail; on the grip | Z 12.35 to 13.0; print Z 0 to 0.65 | Z 12.35 to 13.00; print Z 0 to 0.65 (measured) | mm |
| flank contact area, four lips | 52.8 (4 x 12 x 1.10) | 48.4 (4 x 11.0 x 1.099) (calculated) | mm2 |
| plan catch area | 39.0 | 39.0 (calculated); 38.7 from the overlap volume at 0.01 mm (measured) | mm2 |
| outer leg | X 36.2 to 40.0, 3.7 to 3.8 thick | X 36.3 to 40.0, 3.70 thick (measured) | mm |
| outer leg hangs below Z 16.6 | 5.4 | 5.40 (measured) | mm |
| roof over each groove | 2.2 (Z 16.6 to 18.8) | 2.20 (Z 16.6 to 18.8) (measured) | mm |
| front bearing in the loaded pose, settings 50 to 65 | tooth-1 bottom or deck end | the sled's top end edge, Y 55.0, Z 11.0, at all four (measured) | |
| distance from front bearing to hook contact | 35 to 40 (deck), 20 (tooth 1) | 50.0 / 45.0 / 40.0 / 35.0 to the lip's tail end, where the lips touch (measured) | mm |
| tooth 1 engaged in the loaded pose (of 2.0) | 1.52 to 1.85 | 1.55 / 1.63 / 1.73 / 1.85 (measured) | mm |
| uplift R at 1000 N, deck case | 245 to 370 | 196 to 423 with the measured arm; 220 to 502 if the lips bore over their whole length (calculated) | N |
| uplift R if the front bore on tooth 1 | 490 to 740 | 377 to 759 (arm 26.0 to 19.5) (calculated) | N |
| bearing at R = 615 | 14.5 | 15.8 (calculated) | MPa |
| wedge force per flank, R 300 to 740 | 55 to 136 | 55 to 136 (calculated) | N |
| peel, R 300 to 740 | 7 to 17 | 7.7 to 19.0 (R / 39.0); 7.6 to 18.8 (second formula) (calculated) | MPa |
| leg root, R = 615, b = 22 | 11.5 | 11.4 with the wedge force's moment only; 21.2 with the whole lip force (calculated) | MPa |
| leg root, R = 740, b = 12 | 25 | 25.1 wedge only; 46.8 whole force (calculated) | MPa |
| roof, R = 615 and 740, b = 22 | 32 and 39 | 32.2 and 38.8 wedge only; 48.0 and 57.8 whole force (calculated) | MPa |

Loaded pose by setting (measured, except the last column):

| setting | tilt, deg | lips touch at local Y | gap, lip to flank, at the lip's front end | tooth 1 above the notch floor | deck gap that would put the front on tooth 1 instead (calculated; now 0.20) |
|---|---|---|---|---|---|
| 50 | 1.548 | -44.98 to -44.22 | 0.297 | 0.447 | 1.06 |
| 55 | 1.720 | -44.97 to -44.29 | 0.330 | 0.369 | 0.84 |
| 60 | 1.935 | -44.97 to -44.36 | 0.371 | 0.271 | 0.62 |
| 65 | 2.212 | -44.97 to -44.43 | 0.424 | 0.146 | 0.40 |

Uplift and stress at 1000 N in the deck case (calculated; fingers from Z 23.8 to 28.8):

| setting | R, measured arm (lips bear at the tail end) | R, arm to lip centre (assumes full-length bearing) | peel floor, R / 39.0 | leg root, b = 21 | roof, b = 21 |
|---|---|---|---|---|---|
| 50 | 196 to 296 | 220 to 333 | 5.6 to 8.5 | 8.0 to 12.0 | 18.0 to 27.2 |
| 55 | 218 to 329 | 248 to 375 | 6.4 to 9.6 | 9.0 to 13.6 | 20.3 to 30.6 |
| 60 | 245 to 370 | 284 to 429 | 7.3 to 11.0 | 10.3 to 15.5 | 23.2 to 35.1 |
| 65 | 280 to 423 | 332 to 502 | 8.5 to 12.9 | 12.0 to 18.1 | 27.2 to 41.0 |

The last three columns use the full-length R. b = 21 is the 11.0 mm lip plus 10 mm, the claim's 22 scaled to
the real lip. With no spread (b = 11.0) leg and roof are 1.91 times higher (leg to 34.6, roof to 78.3 MPa at
setting 65): an elastic bound past the material's strength, not a prediction.

**Which uplift case applies.** The deck case, at all four settings. The grip's underside lands on the sled's end
edge and tooth 1 is 0.15 to 0.45 mm off the notch floor when the lips catch. The front stays on tooth 1 only if
the gap under the grip at the sled's end is at least 1.06 / 0.84 / 0.62 / 0.40 mm at settings 50 / 55 / 60 / 65,
against 0.20 mm now; so only setting 65 is within reach of a tooth that prints 0.2 mm long.

**Does the deck case still exceed 9 MPa across layers.** Peel: R / 39.0 is a floor, because in the rigid pose the
lips bear on a line at their tail end with 0.30 to 0.42 mm of gap at their front end, not on 39 mm2. That floor
is under 9 MPa at setting 50, reaches 9 at setting 55 only with the fingers at the very top (Z above 27.9), and
is over 9 at setting 60 with the fingers above Z 26.1 and at setting 65 above Z 24.4 (R above 351 N). Leg root
with the whole lip force and b = 21: 9.0 MPa or more at settings 55 to 65, and at setting 50 once the fingers
are above Z 25.1 (8.0 at mid face). By the wedge-only moment it is 4.3 to 9.7 MPa, over 9 only at setting 65
with the fingers at the top.

**Verdict: partly.** The geometry is as claimed except the lip length, which is 11.0 mm, not 12. The uplift is
the deck case at every setting, 196 to 502 N by setting rather than 245 to 740 N, and the claimed leg and roof
stresses are reproduced only by a moment from the wedge force alone; with the whole lip force they are 1.86 and
1.49 times higher for the same R and b, which about cancels the lower R.

**Not checked.** Frame absent from the pose; the grip was not pressed along Y onto the notch walls; friction
ignored; no deformation, so how far the bearing spreads along the lip is not computed; b is assumed; the slicer
figures (0.08 cm3 of support, 0.075 and 0.15 mm compensation) were not re-run; only grip B was measured.

## K-54 Hook engagement: 12.0 reported, 11.0 in the mesh, no check measures the lip

**Claim as understood.** `build.py` reports 12.0 mm of hook engagement from parameters while the lips in the mesh
are 11.0 mm long, because `hook_local_y0_mm` (-46) starts 1 mm outside the body (`hold_tail_inner_y_mm` -45,
`build.py:190`); no check measures the lip.

**Method.** `verify_M2.py`. Lip length from the Y extent of the four inclined lip faces on the assembly and print
STLs, and again as the volume of each lip solid over its section area. Catch lift by bisection. The build's own
numbers read from `v18/checks.json`; `build.py:400` to 404, 479 to 488, 524 to 526 and 573 read.

| quantity | claimed | measured | unit |
|---|---|---|---|
| lip faces along Y at setting 55, assembly STL | 10.0 to 21.0, 11.0 long (C-07); 12 (M-07, S-03) | 10.0 to 21.0, 11.0 long, all four (measured) | mm |
| lip faces along Y, print STL | 11.0 | -26.0 to -15.0, 11.0 long (measured) | mm |
| lip length from volume / section | 11.0 | 11.00 (5.677 mm3 / 0.516 mm2) (measured) | mm |
| grip body ends at local Y | -45 | -45.0 (measured) | mm |
| lip section | 1.186 wide (6.114 to 7.300), 0.87 tall (Z 11.20 to 12.07) | 1.186 (6.114 to 7.300), 0.870 (Z 11.20 to 12.07) (measured) | mm |
| sideways overlap with the rail flank | 0.886 | 0.886 (measured) | mm |
| projected catch area | 39.0 | 39.0 (calculated: 4 x 0.886 x 11.0) | mm2 |
| lift before the lips catch | 1.15 | 1.150 (measured, bisection) | mm |
| `dovetail_engagement_checks` engagement_mm, eight rows | 12.0 | 12.0, all pass (read from checks.json) | mm |
| measured_catch_lift_mm in checks.json | 1.2 | 1.2, eight rows (read) | mm |
| `cartridge_uplift_upper_bound` | 0.61, a literal | 0.61, typed at `build.py:573` (read) | mm |
| `hook_lift_needed_mm` | 0.706 = 6 tan 6.711 deg | 0.706; pivot local Y -40; lip front end 6.0 ahead of it, tail end 5.0 behind, lip centre -39.5 (read; measured) | mm |

**Verdict: confirmed.** The lips are 11.0 mm long in both STLs; 12.0 is `build.py:524` to 526 subtracting
parameters, which no lip geometry can change.

One correction to the wording: `build.py:479` to 488 does lift the grip solid against the sled, so the build
looks at the lips once, but only for whether something catches. A lip 0.06 mm long would give the same 1.2
reading (calculated: 0.01 mm3 threshold over 0.886 x 0.05 mm x 4 lips). Length, section, overlap and area are
never measured. The 0.706 does not depend on the 11 or 12: the lip's front end is where the parameters put it.

**Not checked.** No build copy was run with the lip altered to watch the check stay at 12.0; that rests on
reading the three lines. Grip A not measured.

## K-17 Grip body section between the teeth and the crimp

**Claim as understood.** Between tooth 1 and the crimp the grip is an 80 x 7.6 mm slab hollowed by the channel
and two grooves (A 301.5 mm2, I 1292 mm4). At 1000 N it carries 10.0 to 12.5 N.m plus the pull: +23 to +28 MPa
on top at the crimp root and -36 to -46 MPa at the leg bottoms, full at settings 60 and 65, 35 to 50 percent
less at setting 50.

**Method.** `verify_M2.py`. Cross-sections of the grip solid at world Y 43 and 30 (local -12 and -25); area,
centroid and second moment by the shoelace sums over the contour. Leg and roof thicknesses by rays. Stress = F / A +/- M c / I with
F = 1000 N in tension through the section. M = F (z_f - z_c) - V max(0, y_V - s): the pull's moment about the
centroid less that of the front reaction V (= R of K-14, at the sled's end, local y_V = 55 - setting) when it
lies ahead of the section at local s. Crimp and sled-end positions by rays.

| quantity | claimed | measured | unit |
|---|---|---|---|
| area at local Y -12 and -25 | 301.5 | 301.52, both (measured) | mm2 |
| centroid Z | 16.27 | 16.266 (measured) | mm |
| I about the horizontal centroidal axis | 1292 | 1291.8 (measured) | mm4 |
| top, bottom Z | 18.8, 11.2 | 18.80, 11.20 (measured) | mm |
| legs | 6.2 and 3.7 | 6.20 and 3.70 (measured) | mm |
| roof over the channel, over the grooves | 2.8, 2.2 | 2.80, 2.20 (measured) | mm |
| moment, fingers at Z 26.3 to 28.8 | 10.0 to 12.5 | 10.03 to 12.53 (calculated) | N.m |
| top surface at M 10.0 to 12.5 | +23 to +28 | +22.9 to +27.8, of which +3.3 is F / A (calculated) | MPa |
| leg bottoms at M 10.0 to 12.5 | -36 to -46 | -35.9 to -45.7 (calculated) | MPa |
| crimp bar against the sled end (Y 55.0), setting 60 | overhangs | Y 53 to 67: 12 of its 14 mm past the end, finger face 2 mm inboard (measured) | mm |
| crimp bar, setting 65 | overhangs | Y 58 to 72: all of it past the end, finger face 3 mm beyond (measured) | mm |
| deck below the grip at setting 50 | 0.2 | 0.20 (grip underside Z 11.20, deck Z 11.00 at Y 50) (measured) | mm |
| share of the full moment at the crimp root (local -7), settings 65 / 60 / 55 / 50 | full at 60 and 65; 35 to 50 percent less at 50 | 100 / 93 to 94 / 78 to 82 / 67 to 72 percent (calculated) | |
| the same at local -12, setting 50 | 35 to 50 percent less | 53 to 60 percent, so 40 to 47 percent less (calculated) | |
| stresses at the crimp root, setting 50 | 35 to 50 percent less | +16.5 to +20.9 top, -23.0 to -31.9 bottom (calculated) | MPa |
| top 2 mm thicker: I, top, bottom | 2651, +18.8, -29.4 | 2650.6, +18.8, -29.4 (calculated from the measured section) | mm4, MPa |

**Verdict: confirmed.** The section properties match to four figures and the stresses follow from them; the
overhang at 60 and 65 and the 0.2 mm gap at 50 are as stated. At setting 50 the relief at the crimp root itself
is 28 to 33 percent; the claimed 35 to 50 holds 5 mm further back.

The result moves with the finger height: K-14 lets the fingers go down to Z 23.8, where this section sees
+18.1 and -26.2 MPa (calculated).

**Not checked.** Beam theory on a stub 12 mm long and 7.6 mm deep, so no local stress at the crimp root corner;
which finger height is right; compressive strength; the pose assumptions listed under K-14; grip A.

## K-19 Sharp internal corners at stressed sections

**Claim as understood.** Nine kinds of internal corner on the grip, sled and frame are plain boolean corners
with no radius: tooth roots, notch floors, groove and channel roof corners, crimp root, rail foot, seam sockets,
seam tooth roots, guide lip underside, thumb wing junctions. The rail neck carries 1.5 to 3.6 MPa across layers.

**Method.** `verify_M2.py`. On the merged assembly meshes of grip B, sled and both frame halves, every straight
concave crease on each named line: its position, length, and the air angle between its two faces (180 degrees minus the angle
between their normals). A corner counts as sharp when one crease the full length of the feature joins the two
flat faces directly. Room for the proposed radii: each radius built as a solid in the corner and its smallest gap
to the mating part taken with `min_gap`, or the first travel at which they overlap by bisection.

| quantity | claimed | measured | unit |
|---|---|---|---|
| grip tooth roots at Z 16 | sharp | 4 creases x 30.0 at local Y -31, -29, -21, -19, 90.0 deg; tooth ends at X +/-15 also 90.0 (measured) | mm, deg |
| sled notch floor corners at Z 13 | sharp | 12 creases x 30.0 per half, 90.0 deg (measured) | mm, deg |
| groove roof to leg, X +/-21.7 and +/-36.3, Z 16.6 | sharp | 4 creases x 52.0, 90.0 deg (measured) | mm, deg |
| channel roof corners, X +/-15.5, Z 16 | sharp | 2 creases x 52.0, 90.0 deg (measured) | mm, deg |
| crimp inner-face root | local Y -7, Z 18.8, sharp | local Y -6.958, Z 18.8, 78.0 long, 63.7 deg on the faceted mesh: a 0.04 mm undercut, because the bar's 0.5 mm bottom round starts at Z 18.5 (`build.py:199`) (measured) | mm, deg |
| rail foot at Z 11 | 36 deg acute wedge | 4 creases x 50.0 per half at 4.273 from the rail centre, 36.25 deg (measured) | mm, deg |
| seam socket inner corners, half B | Y 6.2, sharp | X +/-49.8 and +/-66.2, Y 6.2, 19.0 tall, 64.0 deg (measured) | mm, deg |
| seam tooth root corners, half A | Y 0, sharp | X +/-53.0 and +/-63.0, Y 0, 19.0 tall, 63.4 deg (measured) | mm, deg |
| guide lip underside to side wall | X +/-46.37, Z 9.9, sharp | X +/-46.369 for Y 17.2 to 110.3, and X +/-46.0 (seam boss face) for Y 0 to 16; 90.0 deg (measured, half B) | mm, deg |
| thumb wing junctions in plan | sharp | 7 vertical creases per wing, 10 to 11 tall: 90 deg at (57, 66), (57, 86), (57, 123); 135 deg at (58.9, 86), (63, 75.9), (110.1, 123); 45 deg at (95.9, 123), brace to thumb wall (measured, half B, +X wing) | mm, deg |
| rail neck tension across layers | 1.5 to 3.6 | 1.6 to 3.9 at R 300 to 740 (two rails x 8.55 x 11.0 mm); 1.0 to 2.7 at the deck-case R of K-14 (calculated) | MPa |
| room: 0.8 radius in the groove roof corner against the rail top corner | more than 0.25 clear | 0.424 seated; 0.222 in the build's release pose (6.711 deg, grip centred); it touches with the grip fully to one side (corner now 0.30 across, 1.10 up) (measured) | mm |
| room: 0.5 radius at the rail foot against the seated lip | more than 1 clear | foot to lip tip 1.84 across, 0.20 up; but a 0.5 radius in a 36.25 deg corner runs 1.53 along each face and the deck beside the foot is a 0.227 ledge (`tail_recess_x_bands_mm`); on a full deck it would end 0.37 from the lip (measured; 1.53 calculated) | mm |
| room: 0.8 radius under the guide lip against the sled flange's top corner | stays clear | 0.376 in the CAD position, 0.510 with the sled on the floor; the corner meets the radius after 0.44 of lift or side shift, before the 0.50 flat-to-flat clearances close (measured) | mm |

**Verdict: confirmed.** Every listed corner is one full-length crease between two flat faces. Four are acute (rail
foot 36 deg, brace to thumb wall 45, seam tooth root 63, socket 64); the crimp root is square apart from a
0.04 mm undercut. Two of the proposed radii do not have the room stated: 0.8 mm in the groove roof leaves 0.22 mm, not more than 0.25,
in the release pose, and 0.5 mm at the rail foot needs 1.53 mm of flat where there is a 0.23 mm ledge.

Near the seam the guide-lip corner sits on the boss face at X 46.0, where a 0.8 radius would leave 0.07 mm to
the flange corner (calculated). On the loads measured for K-14 and K-17: the K-14 corner moment puts its tension
at the groove roof to leg corner at the tail; the crimp root crease lies across the K-17 top tension; the
channel roof corners and the groove corners forward of the hook run along that stress, not across it.

**Not checked.** The 0.2 mm printed bead radius and the 2 to 3 times stress multiplier; stresses at the seam and
thumb wing corners; only grip B, the +Y half of the sled, one half of each frame feature and one wing measured.

## By-products outside these clusters (flagged, not pursued)

- In the loaded pose tooth 2 is engaged only 0.28 / 0.33 / 0.39 / 0.47 mm of its 1.0 mm at settings 50 to 65
  (measured).
- The seam boss face at X +/-46.0 (`seam_boss_x_mm`) stands 0.369 mm inside the channel wall at +/-46.369 for
  Y 0 to 16 on each half, leaving the sled flange (half width 45.869) 0.131 mm a side there (calculated from
  measured positions).
- Beside each outer tail recess the sled deck is left as a strip from X 40.700 to 40.7725, 0.07 mm wide
  (measured).
