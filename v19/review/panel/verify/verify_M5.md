Legend for all three tables: **m** measured on v18's exported mesh by `v19\review\panel\verify\verify_M5.py`; **c** calculated (formula given); **p** measured on my own layered stand-in for a print (K-22, method). Overlap threshold throughout: 0.001 mm3.

## K-22 Changing a reach setting: no collision-free tilt as printed

**Claim as understood.** In CAD a grip tilted about v18's release pivot, half-way between two settings, is free
from 6.5 to 10.25 degrees. With the reviewer's print deviations no angle is free, and the hook's free lift
falls from 1.151 mm to 0.801 (nominal run) and 0.601 (worst run) against the 0.706 that `build.py:404` asks for.

**Method.** Sections `cad`, `tilt`, `printed` of the script; grip B and the sled from `v18\assembly`. Gaps by
caliper on X-Z sections. Hook lift by raising the grip until its overlap with the sled outside |X| 18 passes
the threshold. Tilt exactly as `build.py:405-407` (pivot at local Y -40, Z 15.5), scanned in 0.05 degree steps
at holds 52.5, 57.5 and 62.5, contact located by `min_gap`. As printed: closed forms first, then my stand-in
as the cross-check: 0.2 mm layers cut at mid-height and anchored at each part's own bed, every wall grown by
the XY figure, the bed layers by the foot as well, and a slab of the sag thickness hung under every flat
downward face above the bed. On the grip those are the tooth undersides, the channel roof and the groove
roofs; the sled has four as well (Z 11.001, 133.2 mm2 in all, where the tail recess of `build.py:45` runs
2 mm in under the centre bridge), clear of the grip at hold 57.5. The 36 degree rail flank gets no sag, as the
cluster says of the reviewer's model. Deviations, nominal / worst: XY 0.10 / 0.15 per face, foot 0.20 on
layer 1 / 0.30 on layers 1 and 2, sag 0.20 / 0.40.
Formulas: a corner d ahead of the pivot and h below it reaches height c above the pivot at
t = atan2(h, d) + asin(c / hypot(d, h)); a point d ahead and h below rises d sin t + h (1 - cos t).

| quantity | claimed | measured | unit |
|---|---|---|---|
| **CAD** | | | |
| hook free lift before the lips catch | 1.151 | 1.150 m (flank lines 1.150 c) | mm |
| lift used at 6.711 degrees | 0.706 (6 tan t, `build.py:404`) | 0.731 m (1.150 less the 0.419 still free at 6.711); 0.7306 c = 6 sin t + 4.3 (1 - cos t) | mm |
| hook margin left at 6.711 degrees | 0.44 (P-10) | 0.419 m | mm |
| hook lips: length, and split about the pivot | not stated (`build.py:403` takes 6 each way, 12 in all) | 11.0 m (Y 10.0 to 21.0 at hold 55): 6.0 ahead of the pivot, 5.0 behind | mm |
| free tilt between settings, 0.25 degree grid | 6.5 to 10.25 | 6.50 to 10.25 m, one interval, same at holds 52.5, 57.5, 62.5 | deg |
| lower limit: tooth 2's rear edge leaves the rib top | 6.34 (F-05), 6.3 (M-12) | 6.321 m, 6.321 c | deg |
| upper limit | 10.25 (F-05), 10.4 (C-09), 10.69 (M-13) | 10.368 m at first contact (10.368 c); 10.497 m if 0.001 mm3 of overlap is allowed; 10.693 m if v18's own 0.01 mm3 is allowed | deg |
| what touches at the upper limit | not stated | the front ends of the four hook lips (X 22.0 to 22.886 and 35.114 to 36.0 on each side) under the rail heads, Z 12.35 to 13.0 m | - |
| smallest tooth-to-sled distance at 6.711, between notches | 0.062 | 0.0620 m (tooth 2; tooth 1 0.2375) | mm |
| the same at a notch | 0.332 | 0.3317 m (tooth 2; tooth 1 0.4755) | mm |
| tooth 2's rear edge from the pivot | 9 | 9.000 m | mm |
| 6.711 degrees has in hand | 0.37 | 0.390 c | deg |
| each 0.1 mm of sag under tooth 2 costs | about 0.63 | 0.624 c | deg |
| largest smallest-gap anywhere in the free window | not stated | 0.235 m, at 7.8 degrees | mm |
| groove roof to rail top | 1.101 | 1.100 m (16.6 over 15.5) | mm |
| channel roof to rib top | 1.001 | 1.000 m (16.0 over 15.0) | mm |
| groove walls to rail head sides | 0.301 | 0.300 m | mm |
| lip under the rail head | 0.89 | 0.886 m (lip tip 6.114 from the groove centre, rail head 7.000) | mm |
| **As printed, nominal / worst** | | | |
| hook lift, layer steps only ("sliced") | 1.001 | 1.000 c, 1.0001 p | mm |
| hook lift, nominal / worst | 0.801 / 0.601 | 0.800 / 0.600 c, 0.8001 / 0.6001 p | mm |
| hook lift with the feet removed | 1.001 / 0.801 | 1.000 / 0.800 c, 1.0000 / 0.8000 p | mm |
| tooth 2 into the rib top at 6.711, between settings | 0.15 / 0.35 | 0.148 / 0.353 c and p | mm |
| tooth 1 into the rib top, worst | 0.18 | 0.177 c and p | mm |
| first layer of the groove walls into the rail heads when tilted | 0.10 / 0.30 per side; nominal at X 21.9 to 22.0 and 36.0 to 36.1, Z 13.0 to 15.6 | 0.100 / 0.300 c and p; nominal in the same X and Z bands p | mm |
| overlap at 6.711 degrees between settings | 4.6 / 32.9 | 4.615 / 33.02 p | mm3 |
| of which under tooth 2, nominal | 2.84 | 2.861 p | mm3 |
| overlap at 6.711 degrees tilting out of a setting | 1.78 / 13.9 | 1.780 / 14.15 p | mm3 |
| free tilt, sliced, 0.25 degree grid | 6.5 to 9.25 | 6.50 to 9.25 p (lips catch at 9.095 c; 0.0006 mm3 at 9.25) | deg |
| free tilt, nominal | none | none p | deg |
| free tilt, worst | none | none p | deg |
| free tilt, nominal with the feet removed | 7.75 to 8.75 | 7.75 to 8.75 p (7.651 to 8.902 c) | deg |
| free tilt, worst with the feet removed | none, 19.3 mm3 | none, 19.43 mm3 at 6.711 p | deg |
| release angle to set for 0.2 / 0.4 mm of sag (F-05's fix) | 8.6 / 9.8 | 8.57 / 9.81 c with sag only; 8.65 / 9.95 c with XY growth as well (smallest release as printed 7.651 / 8.950, plus line 401's 1.0) | deg |
| lift the lip needs at 9.8 degrees (F-05's fix) | 1.02 | 1.084 c; 1.110 c with the lip's front end grown 0.15 | mm |

What blocks in each run (model scan at hold 57.5, closed form beside it):

- Nominal: the footed first layer of the plain-slot walls is between the rail heads at every tilt from 2.75
  degrees up (2.51 c), 0.100 mm into each side. The teeth clear the rib only from 7.75 (7.651 c). The lips
  catch from 7.25 (7.227 c): at 7.651 degrees the lip needs 0.849 mm c and has 0.800.
- Nominal with the feet removed: nothing touches from 7.651 to 8.902 degrees c. The upper end is the sagged
  groove roof's tail meeting the rail top (8.902), then the lips (8.959) and the channel roof's tail on the rib
  (8.983). So without the foot a window exists, and the foot closes it twice over. On the hook: once the lip's
  first layer stands more than 0.005 mm proud, layer-step arithmetic gives a lift of 0.800 against the 0.849
  needed at 7.651 degrees c. On the rail heads: once it stands more than 0.100 mm proud (0.300 - 2 x 0.10) c.
- Worst: three blockers that do not need the foot. The groove walls are line to line on the rail heads (0.000).
  The roof tails come down on the rail top and the rib top at 6.638 and 6.683 degrees c, before the teeth clear
  at 8.950. The lips catch at 7.200 degrees c (5.427 with the feet).

Sensitivity of the arithmetic:

- The grip's bed is 5.800 mm above the sled's, exactly 29 layers, so with layer steps the lift moves in 0.2 mm
  quanta. Sideways growth still in hand before the next step down c: 0.2045 mm sliced, 0.0045 nominal with
  the feet removed, 0.077 nominal, 0.150 worst, 0.177 worst with the feet removed. The "1.001 with the feet
  removed" therefore sits 0.005 mm from being 0.801.
- With smooth flanks instead of layer steps c: 1.150 CAD, 1.003 nominal feet removed, 0.930 worst feet
  removed. With a foot, taking the footed layer as a 0.2 mm step under a smooth rail flank: 0.757 nominal,
  0.610 worst. (That step stands 0.100 above the smooth lip flank even at zero foot, which is why this second
  pair is not continuous with the first.)
- Reasoning, not a run (the reviewer's grid of pivot heights is not repeated): with the stated 0.20 mm foot
  the nominal result should not depend on the pivot. Any rigid pose that lifts tooth 1's sagged underside
  (12.8 p) over the rib top (15.0) raises the grip's first layer at the same station by 2.2 mm, to Z 13.4,
  inside the rail head band (13.0 to 15.5).
- The 0.801 / 0.601 are lifts from the CAD seat height. A printed grip rests on tooth 1 (`build.py:153` and
  `:164` put its underside and the notch floor both at Z 13.0). In the nominal run that underside is 0.20
  lower, so from where the grip actually rests the lift left is 0.600 c. This is not in the claim.
- My stand-in returns the foot strips in fragments (21 pieces at 6.711 degrees where the reviewer counts five),
  probably because its layers meet at float-rounded heights. Volumes and positions agree with the claim.

**Verdict: confirmed.** Every starting number is the CAD value to 0.001 mm (the reviewer's figures all end in
1, consistent with a first-overlap probe in 0.001 steps). From the stated deviations the hook lifts and the
free windows reproduce exactly and the overlap volumes within 2 percent. The three upper limits in the
reviews are consistent with one limit, 10.368 degrees: 10.25 is the last 0.25 step below it, 10.4 the first
0.1 step above it, and 10.693 is what v18's own 0.01 mm3 threshold returns.

Two corrections that do not change the verdict. The lift used at 6.711 degrees is 0.731 mm, not 0.706
(`build.py:404` puts the lip at pivot height; it is 4.3 mm below), so the CAD margin is 0.419 mm. And in the
nominal run 0.800 still exceeds 0.706: the lift falls short only because the tooth sag moves the release to
7.651 degrees, where the lip needs 0.849, while the foot on the rail heads blocks independently of the hook.

**Not checked.** The reviewer's grid of pivot heights (argued above, not run); sliding the grip on from the
palm end (hold 85); grip A as printed; whether the deviations themselves are right; no slicer run, no print.

## K-24 Grip grooves on the sled rails have 0.30 mm per side

**Claim as understood.** Each groove wall stands 0.30 mm off the rail head side (0.50 mm for the channel walls
off the rib); the reviewer's deviations turn that into 0.101 nominal and 0.001 worst on the rails, and 0.101 /
-0.099 on the first layer of the channel wall.

**Method.** Section `cad`: X-Z sections of both grips and the sled at Y 15 (hook zone) and Y 40 (plain slot), a
caliper along X at Z 13.1, 14.1 and 15.3 on the rail heads and at Z 12.1 on the rib; sideways travel by sliding
the seated grip in X until it overlaps the sled. As printed c: gap - 2 x XY, less the foot where the grip's bed
layers face the mate; cross-checked with the same caliper on my layered stand-in at Y 40.
The foot faces its mate only on the rib: the grip's bed layers are Z 11.2 to 11.4 (11.6 worst), the rib side
runs Z 10.8 to 15.0, the rail head Z 13.0 to 15.5. Seated, no foot faces a rail head.

| quantity | claimed | measured | unit |
|---|---|---|---|
| groove wall to rail head side, inner and outer, both rails, both grips, hook zone and plain slot | 0.30 to 0.301 | 0.3000 m, smallest and largest of 48 calipers | mm |
| rail head sides / groove walls | X 22.0 and 36.0 / 21.7 and 36.3 | X 22.000 and 36.000 / 21.700 and 36.300 m | mm |
| channel wall to rib side | 0.501 | 0.5000 m, 8 calipers (rib X 15.0, walls 15.5) | mm |
| sideways travel of the seated grip, each way | 0.30 | 0.300 m, both grips | mm |
| groove wall to rail head side as printed, nominal / worst | 0.101 / 0.001 | 0.100 / 0.000 c and p | mm |
| channel wall to rib side above the first layer | 0.301 / 0.201 | 0.300 / 0.200 c and p | mm |
| channel wall to rib side on the first layer | 0.101 / -0.099 | 0.100 / -0.100 c and p (worst: both bed layers) | mm |
| groove roof over rail top (G-06) | 16.6 over 15.5, 1.1 of air, 14.6 mm bridge | 16.600 over 15.500, 1.100 m; groove 14.600 wide m | mm |

Clearance used up, by the same arithmetic c: 2 x XY = 0.20 / 0.30 on any pair of walls; 2 x XY + foot =
0.40 / 0.60 where a bed layer faces its mate (the rib when seated, the rail heads once the grip is tilted,
K-22).

**Verdict: confirmed.** The CAD gaps are 0.300 and 0.500 on every caliper and the stated deviations give
exactly the claimed 0.100 / 0.000 and 0.100 / -0.100.

**Not checked.** The worst-run first touch at hold 99 while sliding in flat; whether the 36 degree flanks
print fat (G-06, K-26); whether 0.10 or 0.15 mm per face is right; nothing printed.

## K-25 No mating face that starts on the bed has elephant-foot relief

**Claim as understood.** None of the mating edges that sit on the bed (frame seam faces, seam teeth and
sockets, sled bottom edge, grip underside edges) has a chamfer or radius, so a first-layer foot of 0.2 mm (0.3
on two layers) comes straight off every fit; Bambu's default profiles already trim 0.075 mm (A1) or 0.15 mm
(X1C).

**Method.** Section `bed`: on each of the five print meshes, every edge on the boundary of the bed face (Z 0,
normal down) is classed by the Z component n of the normal of the face that adjoins it: n = 0 square wall,
n < 0 relieved (chamfer or radius), n > 0 an acute edge that widens toward the bed. Edges are assigned to
features by their assembly coordinates. Seam butt gap by pushing half A toward half B until they overlap;
flange gap by caliper on sections of frame B and the sled at Y 40 (clear of the seam boss, which ends at
Y 18) and Y 10. Section `bambu`: `elefant_foot_compensation` resolved through `inherits` in the installed
process profiles (vendor file 02.08.00.05). First-layer figures c: gap - 2 x XY - foot for each footed face.

| quantity | claimed | measured | unit |
|---|---|---|---|
| frame seam faces at the bed, relieved length | none | 0 of 120.0 (half A) and 0 of 119.3 (half B); all square, 90.00 degrees m | mm |
| seam tooth (A) and socket (B) outlines at the bed, relieved | none | 0 of 58.8 and 0 of 60.4; all square m | mm |
| sled bottom edge, relieved | none | 0 of 398.3 (flange sides 208.0, ends 171.5, corners 18.8); all square m | mm |
| grip stop face, outer sides, tail face, relieved | none | 0 of 15.8, 108.6 and 20.5; all square m (each grip) | mm |
| grip channel mouth and plain-slot groove mouths, relieved | none | 0 of 104.0 and 164.0; all square m | mm |
| grip hook lip edge | no relief | 44.0 acute at 36.25 degrees (a knife edge that widens toward the bed), 4.7 square, 0 relieved m | mm |
| relieved bed edges anywhere on the five parts | not stated | only 508.4 per frame half, all on the thumb walls, braces and their roots (not mating) m | mm |
| bed plane of each part in assembly Z | 0 frames, 5.4 sled, 11.2 grips | 0.000, 5.400, 11.200 m | mm |
| Bambu first-layer compensation, 0.20 mm Standard, A1 | 0.075 | 0.075 (set in the A1 profile) m | mm |
| the same, X1C and P1S | 0.15 | 0.15 (inherited from `fdm_process_single_0.20`; the X1C profile lists the P1S 0.4 nozzle) m | mm |
| seam butt faces, CAD | 0.001 | 0.000 m | mm |
| seam butt faces on the first layer, nominal / worst | -0.599 / -0.899 | -0.600 / -0.900 c | mm |
| seam butt faces above it | -0.199 / -0.299 | -0.200 / -0.300 c | mm |
| the feet alone hold the halves apart | 0.4 / 0.6 | 0.400 / 0.600 c | mm |
| sled flange to channel wall away from the boss, CAD | 0.501 | 0.500 m at Z 5.5, 7.5 and 9.3 (0.131 m beside the seam boss) | mm |
| the same on the sled's first layer, nominal / worst | 0.101 / -0.099 | 0.100 / -0.100 c | mm |
| the same above it | 0.301 / 0.201 | 0.300 / 0.200 c | mm |
| grip channel wall to rib, first layer (above) | 0.101 / -0.099 (0.301 / 0.201) | 0.100 / -0.100 (0.300 / 0.200) c and p, see K-24 | mm |
| groove walls on the rail heads when tilted | -0.10 / -0.30 | -0.100 / -0.300 c and p, see K-22 | mm |
| hook lift (with the feet removed) | 0.801 / 0.601 (1.001 / 0.801) | 0.800 / 0.600 (1.000 / 0.800) c and p, see K-22 | mm |

Each foot against its mate: both frame halves start at Z 0, so both seam faces carry a foot on the same
layers (hence 2 x foot). The sled's bed layers (Z 5.4 to 5.6, 5.8 worst) face the channel wall, which the
caliper finds at X 46.369 from Z 5.5 up; the frame's own bed layers are at Z 0, below it, so only one foot
counts there. The Bambu process profiles also give layer height 0.2 and first layer height 0.2, and no
filament profile (Generic PETG included) sets the compensation.

**Verdict: confirmed.** No listed mating edge is relieved on any print mesh (the hook lip is the opposite of
relieved), the profile values are 0.075 and 0.15 as claimed, and both re-derived first-layer figures come out
at the claimed values.

**Not checked.** The size of the foot after the slicer's compensation (no print, no slicer run, the G-code
was not read); the parked-sled and win-travel figures; frame fits other than the two re-derived.
