## K-11 Grip tooth roots bend across the layer line

**Claim as understood.** Each grip tooth is a 30 x 2 mm fin hanging from the channel roof at Z 16.0, held only at its
root (S = 20 mm3). The tall tooth bears on the notch wall over Z 13 to 15, 2.0 mm below the root, so the root sees
67 MPa with two thirds of 1000 N, 100 MPa with all of it and 75 MPa if the short tooth takes it all (arm 1.5 mm). The
root is a layer plane when the grip prints flat, so at 18 to 35 MPa the lock lets go at 270 to 525 N.

**Method.** `verify_M1.py` (written from scratch; `python v19\review\panel\verify\verify_M1.py`) reads
`v18\assembly\adjustable_crimp_a.stl`, `adjustable_crimp_b.stl`, `low_captured_sled.stl` and their `v18\print\`
copies in place. Sections: `Manifold.slice` at Z 12.5, 13.5, 14.5 and 15.9. Plane heights: the horizontal faces
inside the channel, grouped by Z. Bearing bands: the grip is slid toward its palm by the measured fit plus 0.0625 mm
and intersected with the sled; sliver volume / 0.0625 is the band area and the sliver centroid is the height of a
uniform-pressure resultant. Print pose: every vertex of the print STL matched to the assembly STL moved by one
translation. Formula: root bending of a short cantilever, sigma = 6 F a / (b t^2) = F a / S, with b the fin length
across (X), t the fin thickness along the pull (Y) and a the distance from the root plane to the load line; shear =
F / (b t). In the tables (m) is measured on the STL by `verify_M1.py` and (c) is calculated in the same script from
the measured values. Grips A and B give the same numbers, A mirrored in Y.

| quantity | claimed | measured | unit |
|---|---|---|---|
| tooth roots in the section at Z 15.9 | two of 30 x 2, 120 in total, at Y 24 to 26 and Y 34 to 36 (grip B) | two rectangles of 30.0 x 2.0, 60.0 each, 120.0 in total, at Y 24.0 to 26.0 and Y 34.0 to 36.0 (m) | mm, mm2 |
| which root is the tall tooth | local Y -20, tip Z 13.0 | the Y 34 to 36 root (local Y -20) is the only one in the section at Z 13.5 (m) | - |
| fin ends against the channel walls | not stated | fin X -15.0 to 15.0, walls at X -15.5 and 15.5: 0.5 clear at each end, so each fin is held only at its root (m) | mm |
| tooth tips | Z 13.0 and Z 14.0 | Z 13.0 and Z 14.0, each a down-facing face of 60.0 mm2 (m) | mm |
| channel roof | Z 16.0 | Z 16.0, a down-facing face of 1492 mm2 = 31 x 52 - 120 (m) | mm |
| sled rib top; gap under the roof | Z 15.0; 1.0 | Z 15.0; 1.0 (m) | mm |
| fit between tooth and notch wall | 0.25 per face | 0.25 on both faces of both teeth; no overlap after a 0.1875 slide (m) | mm |
| bearing band of the tall tooth | Z 13 to 15, resultant 2.0 below the root | Z 13.0 to 15.0, X -15.0 to 15.0, 60.0 mm2, centroid Z 14.0: 2.0 below the root (m) | mm |
| bearing band of the short tooth | arm 1.5 | Z 14.0 to 15.0, X -15.0 to 15.0, 30.0 mm2, centroid Z 14.5: 1.5 below the root (m) | mm |
| what else touches after the slide | not stated | nothing: the two bands are the only overlap (m) | - |
| share of the bearing area on the tall tooth | two thirds | 60.0 / 90.0 = 0.667 (c) | - |
| root section modulus S | 20 | 30.0 x 2.0^2 / 6 = 20.0 (c) | mm3 |
| root bending, 667 N on the tall tooth | 67 | 66.7 (c) | MPa |
| root bending, 1000 N on the tall tooth | 100 | 100.0 (c) | MPa |
| root bending, 1000 N on the short tooth | 75 | 75.0 (c) | MPa |
| root shear at 1000 N | 8 to 17 | 8.3 over both roots, 16.7 over one (c) | MPa |
| bearing at 1000 N over both bands | 11 | 11.1 (c) | MPa |
| force on the tall tooth at 18 to 35 MPa | 180 to 350 | 180 to 350 (c) | N |
| pull at which the lock lets go | 270 to 525 | 270 to 525 with two thirds on the tall tooth; 180 to 350 if the tall tooth carries it all; 240 to 467 if the short tooth does (c) | N |
| deflection of the tall tooth at 500 N | about 0.07 | 0.061: bending 0.033 plus shear 0.028, with E 2000 MPa and Poisson 0.38 assumed and root rotation left out (c) | mm |
| root plane in the print | a layer plane when the grip prints flat | print STL = assembly STL moved by (0, -36, -11.2) on B and (0, 36, -11.2) on A, largest vertex mismatch 0.000002: no rotation. The root plane is horizontal at print Z 4.8 = 24 layers of 0.2 (m) | mm |
| tooth tips in the print | not stated in the cluster | print Z 1.8 and 2.8, with nothing under them: the section at Z 12.5 is empty inside the channel. v18's print note at build.py:557 says the teeth "print as the first layers"; they do not touch the bed (m) | mm |
| root corner | sharp (a fillet is a proposed fix) | square: the outline cut at X = 1 has only vertical and horizontal edges between tip and roof (m) | - |

Root stress per 100 N on a tooth: 10.0 MPa (tall), 7.5 MPa (short) (c). At 250 to 400 N of pull the tall tooth's
root is at 16.7 to 26.7 MPa with a two-thirds share and 25 to 40 MPa if it carries it all (c). The brief's 9 MPa
target is reached at 90 N on the tall tooth, which is 135 N of pull at a two-thirds share (c).

The two clusters share one number. For any load line the tooth arm plus the land arm is 3.0 mm, the measured roof
Z 16.0 minus notch floor Z 13.0, so what lowers one root stress raises the other (c, per 100 N on the tall tooth):

| load line Z | tooth arm | land arm | tooth root | land root | unit |
|---|---|---|---|---|---|
| 13.0, notch floor | 3.0 | 0.0 | 15.0 | 0.0 | mm, MPa per 100 N |
| 14.0, mid band (uniform pressure, the claim) | 2.0 | 1.0 | 10.0 | 3.2 | mm, MPa per 100 N |
| 14.83, both roots equal | 1.17 | 1.83 | 5.85 | 5.85 | mm, MPa per 100 N |
| 15.0, rib top | 1.0 | 2.0 | 5.0 | 6.4 | mm, MPa per 100 N |

Lower bounds at 1000 N of pull, friction left out (c): with mid-band load lines the split that equalises the two
tooth roots (429 N tall, 571 N short) leaves both at 42.9 MPa; with an equal split and both loads at the rib top
(arm 1.0 mm, the roof-to-rib gap) the tooth root is at 25.0 MPa; with an equal split and the most favourable load
line the worse of tooth root and land root is 29.3 MPa.

**Verdict: confirmed.** Every geometric input measures exactly as claimed on both grips, and 66.7, 100 and 75 MPa
follow from them; no load split and no load line inside the band brings the root under 25 MPa at 1000 N, against
18 MPa across layers.

Two remarks on the claim's own arithmetic. The 270 to 525 N figure uses the two-thirds share; the same claim argues
that one tooth carries everything, which gives 180 to 350 N. The two-thirds share is the ratio of the two bearing
areas, an assumption about pressure: in the CAD both teeth have the same 0.25 mm gap and touch together, so the fit
does not decide the share, the pitch error of the printed parts does.

`build.py` reports only the bearing area (90 mm2) and the root shear area (120 mm2) at build.py:579 to 580; neither
it nor `structural_screen.py` has a root bending term (read, not run).

**Not checked.** No load test and no FEA: these are nominal beam stresses on a fin whose arm equals its thickness,
with no stress concentration at the square root corner. Friction between grip and sled, which takes some pull off
the teeth. The loaded pose (the tail lifts until the hook catches, which raises and tilts the teeth). The pitch
error of a printed part. The across-layer strength of a root printed on the first roof layer.

## K-12 Sled notch lands bend across the layer line

**Claim as understood.** The lands between the rib notches are 2.5 mm thick, 30 mm long and 2 mm tall, free
cantilevers off the notch floor at Z 13.0, which is a layer plane in a flat-printed sled. With 667 N from the tall
tooth acting at Z 14 the land root sees 21 MPa, with 1000 N 32 MPa, shear 9 to 13 MPa, against 18 to 23 MPa across
layers.

**Method.** Same script and files. Sections of `v18\assembly\low_captured_sled.stl` at Z 12.9, 13.5 and 14.0,
clipped to the rib (X -15.25 to 15.25, from 0.05 mm outboard of the centre bridge to past the rib end) and split
into connected regions, at both ends of the sled; each region compared with the unclipped section to see whether it
stands alone. Floor and top heights from the up-facing faces inside the notched length. Load line from the bearing
bands of K-11. The land each tooth bears on at the four settings: the grip's tooth positions shifted by setting minus
55, then the first rib piece on the palm side of each tooth. Formula as in K-11 with b the land length across (X),
t the land thickness along the pull (Y) and a the height of the load line above the notch floor. Both ends of the
sled give the same numbers.

| quantity | claimed | measured | unit |
|---|---|---|---|
| lands in the section at Z 14 | 2.5 thick, 30 long, at Y 21.25 to 23.75 and every 5 to 41.25 to 43.75, both ends | five at each end, at 21.25 to 23.75, 26.25 to 28.75, 31.25 to 33.75, 36.25 to 38.75 and 41.25 to 43.75; each a 30.0 x 2.5 rectangle of 75.0 mm2; the same at Z 13.5 (m) | mm, mm2 |
| notches | 2.5 wide, 5 pitch, Y 20 to 45 | six at each end, 2.5 wide, centred on 20, 25, 30, 35, 40 and 45 (m) | mm |
| notch floor | Z 13.0 | Z 13.0: up-facing faces of 450 mm2 = 6 x 75 at each end (m) | mm |
| rib top; land height | Z 15.0; 2.0 | Z 15.0: land tops of 375 mm2 = 5 x 75 at each end; 2.0 (m) | mm |
| notches cut the whole rib width, lands free | yes | yes: each land is a separate region of the section across the whole rib, X -15.0 to 15.0, joined to nothing at Z 13.5 or Z 14.0; at Z 12.9 the rib is one piece out to Y 54.0 (m) | - |
| rib beyond the last notch | not stated | a block from Y 46.25 to 54.0, 7.75 thick (m) | mm |
| notch-floor corners | sharp 90 degree steps | square: the outline cut at X = 1 has only vertical and horizontal edges (m) | - |
| floor plane in the print | a layer plane, the sled prints flat | print STL = assembly STL moved by (0, 0, -5.4), largest vertex mismatch 0.0000005: no rotation. The floor is horizontal at print Z 7.6 = 38 layers of 0.2 (m) | mm |
| land root section modulus | 30 x 2.5^2 / 6 | 30.0 x 2.5^2 / 6 = 31.25 (c) | mm3 |
| load line of the tall tooth above the floor | 1.0 (Z 14) | 1.0: band Z 13.0 to 15.0, centroid Z 14.0 (m) | mm |
| root bending, 667 N from the tall tooth | 21 | 21.3 (c) | MPa |
| root bending, 1000 N from the tall tooth | 32 | 32.0 (c) | MPa |
| root bending of the land under the short tooth | not stated | load line 1.5 above the floor (band Z 14.0 to 15.0): 16.0 with its one third (333 N), 48.0 if it takes 1000 N (c) | MPa |
| shear | 9 to 13 | 8.9 (667 N) to 13.3 (1000 N) over 75.0 mm2 (c) | MPa |
| ratio to the across-layer strength | 1.2 to 1.8, against 18 to 23 | 1.19 to 1.78 against 18; 0.93 to 1.39 against 23 (c) | - |
| at the 2000 N proof | fails | 42.7 with two thirds on the tall tooth, 64.0 with all of it (c) | MPa |
| what the tall tooth bears on | a 2.5 land | a 2.5 land at settings 50, 55 and 60 (reach 90, 85, 80); the 7.75 block at setting 65 (reach 75), whose root sees 2.2 at 667 N and 3.3 at 1000 N (m, c) | mm, MPa |
| what the short tooth bears on | not stated | a 2.5 land at all four settings (m) | mm |
| setting 65 (reach 75) at 1000 N, two thirds on the tall tooth | a land at 21, at or above 18 to 23 | the tall tooth's block is at 2.2; the only loaded land is the short tooth's, at 16.0, under 18. A land reaches 18 there only if the short tooth carries more than 375 N (479 N for 23) (c) | MPa, N |
| root bending against load-line height, 667 N | 21 at Z 14 | 0 at Z 13.0, 21.3 at Z 14.0, 42.7 at Z 15.0 (c) | MPa |

Root stress per 100 N on a tooth: 3.2 MPa for the land under the tall tooth, 4.8 MPa for the land under the short
tooth (c). At 250 to 400 N of pull the land under the tall tooth is at 5.3 to 8.5 MPa with a two-thirds share and
8.0 to 12.8 MPa if that tooth carries it all; the land under the short tooth is at 12.0 to 19.2 MPa if the short
tooth carries it all (c). The land under the tall tooth reaches 18 MPa at 563 N on the tooth: 844 N of pull at a
two-thirds share, 563 N if the tall tooth carries it all. The land under the short tooth reaches 18 MPa at 375 N if
that tooth carries it all. The brief's 9 MPa target is reached at 281 N on the tall tooth (c).

**Verdict: partly.** The defect stands: the geometry is exactly as claimed and 21.3 and 32.0 MPa reproduce. But the
range is wider than the claim: the land under the short tooth has a 1.5 mm arm and sees 48 MPa, not 32, if that
tooth seats first, and at the 75 mm reach setting the tall tooth bears on the 7.75 mm end block, not on a land.

At that setting, with the claim's two-thirds share, the only loaded land is the short tooth's, at 16.0 MPa. That is
under 18 MPa, so the claimed effect follows there only if the short tooth carries more than 375 N (479 N against
23 MPa). At settings 50, 55 and 60 the claim holds as written.

The 21 MPa also rests on the load acting at mid band. It scales with the height of the load line, from 0 at the
floor to 42.7 MPa at the rib top for the same 667 N (table in K-11).

**Not checked.** No load test and no FEA: these are nominal beam stresses on a land whose arm is 0.4 to 0.6 of its
thickness, with no stress concentration at the square floor corner. Where in the band the load really acts.
Friction, the loaded pose and print deviations. The across-layer strength at a sharp notch-floor corner. Whether
standing the sled up is really ruled out.

## Run note

The script ran twice. The first run measured everything, but its arithmetic block took a zero-volume sliver (the
tall tooth's tip lying in the plane of the notch floor on grip B) for the second bearing band. The sliver is now
kept apart, and the second run gave the same measurements. Raw numbers: `v19\review\panel\work\verify_M1\verify_M1_raw.json`
(scratch, not committed).
