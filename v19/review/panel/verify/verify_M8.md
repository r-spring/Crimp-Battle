## K-49 Instructions cannot be followed with a grip on; must both grips come off?

**Claim as understood.** With a grip on, the written order (`model.json` lines 656, 659, 660; `build.py:549-551`) fails: the sled will not park and the other half is blocked.
Disputed: must both grips come off (C-15, G-04, F-10), or only the parking-end grip if the half that holds the sled is the one moved (M-03)?

**Method.** Measured with `verify_M8.py` (sections k49, k49gap) on the assembly STLs: overlap volume of each moving
body against each fixed body, both parking sides, all four settings; park = bisected travel of the bare sled to
its backup stop. (1) As written, both grips on. (2) Parking-end grip off, sled parked: the half that holds the
sled lifted 0 to 40 mm in 0.25 mm steps with sled and grip, the slides of sled and grip to park, and the smallest
distance at every lift. (3) The same state, empty half lifted. Closing, and dropping the empty half, are the poses of (2) reversed.

| quantity | claimed | measured | unit |
|---|---|---|---|
| park travel of the bare sled | 55.287 | 55.2868 (both halves) | mm |
| grip meets the palm wall at sled travel, settings 50 / 55 / 60 / 65 | 54.787 / 49.787 / 44.787 / 39.787 | 54.7868 / 49.7868 / 44.7868 / 39.7868 | mm |
| sled stops short of park | 0.5 / 5.5 / 10.5 / 15.5 | 0.5000 / 5.5000 / 10.5000 / 15.5000 | mm |
| first blocked sample on a 0.25 mm grid | 55.0 / 50.0 / 45.0 / 40.0 | 0.0 mm3 one sample earlier, 202.4 mm3 at each of those samples | mm |
| overlap if pushed on to park | 489 / 5,867 / 11,064 / 13,558 (M-03); 13,217 at 65 (G-04) | 489.24 / 5,867.37 / 11,064.27 / 13,217.08 (M-03's 13,558 does not reproduce; G-04's 13,217 does) | mm3 |
| sled end across the seam with the sled at the grip stop | 0.213 to 15.2 | 0.2132 / 5.2132 / 10.2132 / 15.2132 | mm |
| far grip past the seam plane, both grips at 50, sled at the grip stop | 2.21 | 2.2132 (2.000 beyond the sled end, calculated from mesh bounds; 17.000 at 65) | mm |
| far grip past the seam plane, sled fully parked, far grip at 50 / 55 / 60 / 65 | 1.7 to 16.7 | 1.7132 / 6.7132 / 11.7132 / 16.7132 | mm |
| both grips on, other half lifted: first blocked | 0.5 | contact at 0.4000; first 0.25 mm sample 0.5 (all 16 setting pairs) | mm |
| both grips on, other half lifted: worst overlap | 2,839 (M-03) | 2,838.97 at settings 50 with 55; 868.5 (50 with 50) to 9,164.8 (65 with 65) over the 16 pairs | mm3 |
| both grips at 50, other half lowered: overlap; first contact above seated | 867.8; 28.5 | 868.47 (at 16.75 mm); 28.80 | mm3; mm |
| one grip left on, half that holds the sled lifted with it | 0.000 over 867 samples | 0.000 at all 966 lift samples per parking side (halves, sled, grip at 4 settings); 0.000 over all 4,396 samples per side with the slides (largest raw value 1.1e-13) | mm3 |
| smallest distance to the other half during that lift | not stated | sled 0.2868 (from 0.5 mm of lift: the park clearance); grip 1.2853 at setting 50, 1.2725 at 55 to 65 | mm |
| one grip left on, empty half lifted instead: first blocked | 6.25 | contact at 6.2000 (calculated 11.2 - 5.0 = 6.2); first 0.25 mm sample 6.25; blocked up to 28.75 | mm |
| one grip left on, empty half lifted instead: worst overlap | 2,642 | 671.4 / 2,641.9 / 4,612.4 / 5,970.4 at settings 50 / 55 / 60 / 65 | mm3 |
| the two halves alone, either one lifted 0 to 40 mm | sockets cut right through | 0.000 in both directions, both pairings | mm3 |

What blocks what (measured, both parking sides):

| grips on the sled | sled reaches park | lift the half that holds the sled | lift the empty half |
|---|---|---|---|
| both | no, 0.5 to 15.5 mm short | blocked from 0.5 mm by the sled flange under the other half's lips (measured at setting 50, where least sled is left: 0.99 mm2 of flange, see K-52) | blocked from 0.4 mm (all 16 setting pairs) |
| only the grip at the end away from the parking half | yes | clean, 0.000 mm3 | blocked from 6.2 mm |
| none | yes | clean | clean |

**Verdict: confirmed.** The written order fails as claimed, and M-03's reading is the right one: only the parking-end grip must come off, provided the half that holds the sled is the one moved; "both grips off" is needed only when the empty half is moved from above.

**Not checked.** Taking the parking-end grip out, or dropping the second grip in, through the top of the closed
frame (common to both readings; `build.py` tests that slide against the sled only, see K-52). Whether a hand keeps
the sled within its 0.287 mm of park while a half is carried (K-04). Lifts that are not straight. Printed parts.

## K-50 All 531 interference rows are overlap = 0 tests

**Claim as understood.** Every interference row in `checks.json` is the volume of a boolean intersection compared
with zero, so it passes for any gap at all; gaps of 0.09 to 0.29 mm pass as clear.

**Method.** Read `build.py:240-242`, `412-414`, `438`, `603-607`, `632`; counted rows and fields in `v18\checks.json`.
Measured with `verify_M8.py` (section k50) on the STLs: smallest distance (`min_gap`) and free play by bisection;
half A clipped to Y > 0.5 for the tooth so the touching seam faces do not mask it. Calculated from the flank
vertices: x gap at the tooth tip corner = 63.1756 + 0.48780 * 6 - 66 = 0.1024, normal gap = 0.1024 * cos(atan 0.48780)
= 0.0921. One edited build (mut1, see K-51) moved the seam boss face 0.1 mm inward.

| quantity | claimed | measured | unit |
|---|---|---|---|
| rows: collision_tests / continuous_sweep_tests / fastener_and_adjustment_paths / fixed_part_intersections | 232 / 54 / 244 / 1 = 531 | 232 / 54 / 244 / 1 = 531 | rows |
| rows recording exactly 0.0 | 531 | 531 | rows |
| `overlap()`, `build.py:240-242` | volume of a boolean intersection | `max(0, (a^b).volume())`; every row stores only `overlap_mm3`; the four maxima are asserted below 0.01 at line 632 | |
| fields in those rows that record a distance | none | none (kind, a_mm, b_mm, travel_mm, player, setting_mm, from_mm, to_mm, lift_mm, position_mm, tilted, a, b, overlap_mm3) | |
| sled flange to seam boss, sled centred | 0.131 / 0.130 (0.5 typed) | 0.1310 smallest distance to either half; 0.1310 sideways play each way | mm |
| sled sideways play against the frame more than 20.5 mm from the seam | 0.4995 (M-04) | 0.5000 | mm |
| seam tooth to socket, smallest distance | 0.092 (0.09 normal to the face) | 0.0921 | mm |
| seam tooth to socket, x gap at the seam plane / at the tooth's tip corner | 0.176 / 0.102 | 0.1756 / 0.1024 | mm |
| parked sled end to the seam plane | 0.287 | 0.2868 (parked in A or in B) | mm |
| seam faces of the two halves | 0.000 | 0.000 | mm |
| edited build, seam boss face at 45.9 (`seam_boss_x_mm`, `build.py:59`): sled clearance left | not claimed | 0.0310 | mm |
| same build: the four overlap maxima and the exit code | not claimed | 0.0, 0.0, 0.0, 0.0; exit 0, all 14 flags true | mm3 |
| rows elsewhere that bracket a clearance by overlap onset | not claimed | three retention kinds (hook catch scanned in 0.1 mm steps, tooth free at 0.2 and blocked at 0.5, stops free at the limit and blocked 0.1 beyond); none among the 531 | |

**Verdict: confirmed.** The count, the zero rows and the three gaps reproduce, and a build with only 0.031 mm between sled and boss still reports no interference.

**Not checked.** The seam contact area (1036 mm2), the grip seat contact (60 mm2), the re-index tooth clearance
(0.062 mm at 6.711 degrees), and which minimum a clearance row should assert.

## K-51 Many checks cannot fail

**Claim as understood.** A list of rows in `build.py` are literals, parameter arithmetic compared with itself, or
thresholds far below the measured value, so `checks.json` is all true whatever the geometry is.

**Method.** Read each listed line (first table). Measured with `verify_M8.py` (sections k51, builds) on the STLs
what the typed numbers and thresholds stand for, in `build.py`'s poses. Changed the input of three checks in two
scratch copies of `build.py` (exact old and new text: `EDITS` in the script): mut1 = `seam_boss_x_mm` 46.0 to 45.9
(line 59) and the crimp's finger face -7 to -5 (line 199); mut2 = crimp top 28.8 to 27.8 (line 199). Rows read from
each copy's `checks.json` (written before the asserts), the 14 asserts evaluated one by one, real values measured on each copy's STLs.

| build.py | row | what the code does (as claimed unless noted) |
|---|---|---|
| 374, 593 | `printable`, `all_parts_printable` | literal `True` |
| 594, 643 | `fasteners`, `grip_fasteners`, `seam_fasteners`; assert of 5 parts and 0 fasteners | literals; `printable_parts` is the number of `add()` calls |
| 330, 501, 595, 630 | `no_separate_fasteners_remain` | filters the in-memory part list for two name prefixes no v18 part has; always empty. Four stale STLs (`centre_stitch_key_left/right`, `frame_key_retainer_left/right`) are in `v18\print` and are never looked at |
| 83, 506-512 | backup stop 0.5 mm past the win travel | `backup_limit - travel_each_mm` is `backup_stop_clearance_mm` (0.5, line 17) by construction; the overlap half of the same row is a real test |
| 524-526, 642 | hook engagement at least 12 mm | arithmetic on `hook_local_y0/y1_mm` and `dovetail_start/end_y_mm`; `sled()` types its rails as 4, 54 (line 175) and never reads the last two |
| 572-573 | `clearances_mm` | typed 0.5, 0.5, 0.21, 0.42, 0.61 |
| 562, 574 | `terminal_grip_to_palm_at_win` | literal 0.0 |
| 579-581, 599-600 | tooth bearing 90, root shear 120, notch wall 2.5 | products of parameters |
| 584 | `clear_of_the_channel` | literal `True` |
| 622-623, 637 | crimp ledge 10, crimp to palm 5 | `crimp_top_z_mm - hold_base_top_z_mm` and `palm_actual_max_z_mm - crimp_top_z_mm`; `cartridge()` types 18.8 and 28.8 itself (lines 190, 199) |
| 385, 639 | reaches 90 / 85 / 80 / 75 | `palm_rear_y_mm - (hp - crimp_depth_mm/2)` against a typed list; `cartridge()` types the crimp faces as -7, 7 (line 199) |
| 387, 640 | win distances | `win_travel(hp)` against the same expression |
| 563, 641 | tail gap at least 10, setback at least 2 | 2 * (50 - 45) = 10 and 50 + 7 - 55 = 2, each exactly its limit; the third term (thumb extension 60) does read the STL bounds |
| 471 | seam blocks at 0.1 mm | `True` for any displacement up to bite + 0.2 = 0.5 |
| 294-312 | thumb face width 57.5, height 11, deviation | follow from the target rectangle and the selection tolerance once the missing-area term is zero |
| 319 | `measured_plan_angle_deg` | literal 45.0 (the pass flag does need two triangles with a 45 degree plan normal) |
| 377 | bed fit | extents <= 256.001, no edge margin |
| 630-643 | 14 asserts | 630, 637, 639, 640, 642, 643 read no geometry; 641 is two thirds arithmetic |
| 272, 282 | not in the claim | the build does read two approved-feature values from the STL: the crimp's flat face height against `crimp_top_z_mm - 21.0` (272) and the palm crest against `palm_actual_max_z_mm` (282); the reaches are measured nowhere in the build |
| `verify_exported.py:39` | `abs(117-114/2-60)<.001` | constant (the first half of that line reads the STL bound) |

| quantity | claimed | measured | unit |
|---|---|---|---|
| true/false flags in the summary; constants among them | 14; 2 | 14; 2 | flags |
| `guide_each_side`, typed 0.5 | 0.131 | 0.1310 at the seam bosses, 0.5000 elsewhere | mm |
| `flange_under_lip`, typed 0.5 | 0.5 | 0.5000 (0.4000 from sled to floor) | mm |
| `frame_half_play_upper_bound` 0.21 and `total_seam_opening_upper_bound` 0.42 | 0.21 and 0.21 | pull-apart slack 0.2100; sideways play 0.1024 each way | mm |
| `cartridge_uplift_upper_bound`, typed 0.61 | 1.15 | 1.1500 (8 grip and setting cases) | mm |
| stop overlap 0.1 mm past the limit, threshold 0.1 | 93.04 | 93.04 (8 cases); 0.0 at the limit | mm3 |
| backup stop overlap 0.1 mm past, threshold 0.1 | 39.28 | 39.28 (both ends) | mm3 |
| grip teeth displaced 0.5 mm, threshold 0.1 | 22.5 | 22.50 (16 cases); free play 0.2500 | mm3 |
| sled lock at a 2 mm lift, threshold 1.0 | 8066.7 | 8,066.73 (either half) | mm3 |
| seam pulled 1.0 and 2.0 mm, threshold 0.1 | 134.85 and 258.03 | 134.85 and 258.03 (0.0 at 0.1 mm) | mm3 |
| stop rows; distinct cases | 32; 8 | 32; 8 | rows |
| terminal-grip rows; distinct facts | 56; 18 | 56; 16 by my count (8 + 4 A-side + 4 B-side inequalities), 18 if the 16 setting pairs count as 10 unordered pairs | rows |
| mut1: `guide_each_side` recorded / on its STLs | cannot fail | 0.5 / 0.0310 | mm |
| mut1: reaches recorded / on its STLs | cannot fail | 90, 85, 80, 75 / 88.0, 83.0, 78.0, 73.0 | mm |
| mut1: exit code, flags, asserts | cannot fail | exit 0; 14 of 14 flags true; 14 of 14 asserts pass | |
| mut2: ledge and crimp-to-palm recorded / on its STLs | cannot fail | 10.0 and 5.0 / 9.0 and 6.0 | mm |
| mut2: exit code and which assert | not claimed | assert 637 still passes; exit 1 at assert 635, because line 272 compares the crimp's flat face height (6.8) with `crimp_top_z_mm - 21.0` (7.8) | |
| v18 STLs: ledge, crimp to palm, crest, reaches | 10, 5, 33.8, 90 / 85 / 80 / 75 | 10.000, 5.000, 33.800, 90.0 / 85.0 / 80.0 / 75.0 | mm |

**Verdict: confirmed.** Every listed row reads as claimed, every number reproduces, and three checks kept passing with their inputs changed (a plain change of the crimp top is caught, but by line 272, not by the ledge row).

**Not checked.** The rows confirmed by reading were not each given an edited build (three were). The stop contact
area (879.5 mm2). `verify_exported.py` was read, not run.

## K-52 Checks pass for reasons that do not hold

**Claim as understood.** The lock is tested only with the sled fixed at centre; the frame paths carry no grips and the grip paths no frame;
the seam bite formula is wrong and the interlock area is derived from it; the clearances are typed; the frame lift is sampled every 2 mm.

**Method.** Read `build.py:440-478` and `572-573` and the matching rows of `v18\checks.json`. Measured with
`verify_M8.py` (sections k52, k50, k51) on the STLs: overlap of a lifted half with the sled, sled centred and at
the win stop of the 90 mm setting (travel bisected with the grip at 50), at lifts 0.3 to 5 mm; the hook's free
lift by bisection; the seam slack by bisection and calculated from the flank vertices,
slack = 6.0 - (66.0 - 63.1756) / 0.48780 = 0.2100.

| quantity | claimed | measured | unit |
|---|---|---|---|
| lock rows in `checks.json` | one case, 8,067 | one row: half A lifted 2.0 mm against the untranslated sled (line 477), 8,066.73, pass limit 1.0 | mm3 |
| sled left in the losing half at the 90 mm win stop | 0.213 | 0.2132 (win travel 54.7868) | mm |
| overlap, losing half lifted, sled at that stop | 9.3 (M-01); 29.75 at 2 mm (E-04) | 9.296 at 0.9 mm; 29.747 at 2.0 mm (18.59 mm2 of floor under the sled end) | mm3 |
| overlap, winning half lifted with the sled, 2.0 mm | not claimed | 1.490 (0.993 mm2 of sled flange under the losing half's lips) | mm3 |
| the lock row's limit of 1.0 against those two | not claimed | both are above it, so the same test at the win stop would still pass | mm3 |
| free vertical step before the centred sled blocks | 0.9 | 0.4000 (floor to sled) + 0.5000 (flange to lips) = 0.900 calculated | mm |
| frame path lift samples | every 2 mm | 0, 2, ... 40: 21 per path (line 452) | mm |
| grip solids in the frame paths | none | none (lines 454-455: a half against sled plus the other half) | |
| frame in the grip paths | none | none in the 38 swap rows and 4 swap sweeps (lines 448-450, sled only); present in the 122 re-index rows and 2 sweeps (442-443, `sl+fixed`) and the 42 lowering rows (459-460, `a+b+sl`) | |
| bite formula | (8 - 4) / 6 = 0.667, bite 0.3 | as claimed (lines 466-467); 0.3 in three rows | mm |
| tooth flank slope and length | 0.5 over 8 mm | 0.5000 (63.0 at the seam, 66.0 at 6.0 mm; line 101 starts it at -2.0); socket flank 0.4878 | |
| seam slack before the teeth bite | 0.213 / 0.2103 / 0.212 (0.3 reported) | 0.2100 (vertices 0.20999, bisection 0.21003) | mm |
| hook free lift | 1.149 / 1.15 / 1.151 (0.61 typed) | 1.1500; the build's own 0.1 mm scan records 1.2 | mm |
| typed clearances | 0.21, 0.42, 0.61 | 0.21, 0.42, 0.61 (lines 572-573) | mm |
| interlock area | 151.8, derived from the bite | 258.03 / (2 - 0.3) = 151.8 (line 473); with the measured slack 258.03 / (2 - 0.21) = 144.2 calculated, below the row's own limit of 150 (line 475) | mm2 |

**Verdict: confirmed.** The three headline points hold and the mesh numbers reproduce; one sub-point is narrower than worded, since only the swap path is tested without the frame.

**Not checked.** The swap path (65 to 101) against the closed frame. The 0.9 mm step as one motion (it is the sum
of two measured gaps). Anything on a print.
