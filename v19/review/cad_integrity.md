# Crimp Battle v18: CAD integrity and check honesty

## Summary

1. 18 findings: 1 critical, 7 major, 9 minor, 1 question. The meshes themselves are sound: all 18 STLs are closed single solids and every print mesh is its assembly mesh moved onto the bed.
2. C-01 (critical): `printable: true` is typed in, not measured. Both grip teeth start in mid-air, 1.8 and 2.8 mm above the bed, and the print notes say to keep them free of supports.
3. C-02 (major): the sled passes the seam bosses with 0.131 mm per side. `checks.json` reports 0.5, which is a typed number.
4. C-03 (major): the seam teeth fit is 0.092 mm, not 0.2, with 1036 mm2 of seam face at zero clearance. The documented 0.3 mm slack and 151.8 mm2 interlock do not survive measurement.
5. Why no check failed (C-05, C-08): all 531 interference rows only ask "is the overlap volume zero", which is true at any gap, and 6 of the 14 final asserts never read the geometry.

## How to read this

- Reviewed 2026-12-03 against `v18\` as it stands. Line numbers are `v18\cad\build.py` (645 lines, SHA-256 starting `3d4f3db3c3fe5027`) unless another file is named. `model.json` and `checks.json` are written by that file, so a wrong sentence in them is quoted by its `build.py` line.
- Axes: X across, Y along the pull (A at -Y, B at +Y), Z up, mm, seam at Y = 0.
- "Measured" means measured on v18's exported STLs in `v18\print\` and `v18\assembly\` with the scripts in `v19\review\cad_integrity\`. "Derived" means arithmetic on measured numbers. Assumptions are labelled where they are used.
- v18 was not changed. The one rebuild was run on a copy in the scratch folder.
- Not checked: `verify_viewer.cjs` was not run; nothing was sliced or printed; grip A's clearances are taken from grip B (the same solid turned half a turn); the eight stale STLs were checked for mesh integrity only; "islands" in C-01 come from the faces and the code, not from a layer-by-layer scan; `release_tilt_probe.py` is the saved copy of a probe that was run inline and was only syntax-checked as a file.

---

## C-01 `printable: true` is a constant; the grip teeth cannot print as instructed

**Severity:** critical

**Where:** line 374 (`printable=True`), line 593 (`all_parts_printable=True`); lines 148-153 (teeth) and 197 (channel); lines 556-557 (print notes); `print\adjustable_crimp_a.stl`, `print\adjustable_crimp_b.stl`, both frame halves, the sled.

**Evidence:**

- The flag is a literal for all five parts. Nothing in the build looks at overhangs, bridges or islands.
- Grip, in its declared orientation (underside on the bed): 1078.35 mm2 touches the bed, in four strips, out of an 80 x 52 mm footprint. 3130.4 mm2 faces straight down above the bed:

| Face | Area mm2 | Height above bed mm | Held by |
|---|---|---|---|
| Tip of the 2 mm tooth | 60.0 | 1.8 | nothing below; joins the part only at the channel roof |
| Tip of the 1 mm tooth | 60.0 | 2.8 | nothing below; joins the part only at the channel roof |
| Roof of the central channel | 1492.0 | 4.8 | both channel walls, 31 mm span |
| Roofs of the two rail grooves | 1518.4 | 5.4 | both groove walls, 14.6 mm span |

- The teeth are 30 mm wide (x +/-15.0, line 153) inside a 31 mm channel (x +/-15.5, line 197). They touch nothing but the roof. In print each is a free slab 30 x 2 mm that begins in the air.
- Print notes, written by lines 556-557: "Keep them, the rib notches, the grip teeth and the sliding surfaces free of supports" and "The grip teeth stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers". The mesh has teeth of 2.0 and 1.0 mm, recessed inside the channel, nowhere near the first layer.
- Each frame half: 1111.77 mm2 of flat ceiling at z = 9.9. This is the underside of the guide lips: a 5.1 mm cantilever (x 41.27 to 46.37) running 110.3 mm on each side. Plus 524.88 mm2 steeper than 45 degrees from vertical (the rounded bottom edges of the thumb wall, brace and root blocks, lines 127-131).
- Sled: 1352.81 mm2 at 53.7 degrees from vertical (the dovetail rail flanks, which are also the faces the hook lips bear on) and 133.2 mm2 of flat ceiling 0.8 mm above the recess floor (2 mm pockets under the ends of the centre bridge).

**Effect on a PETG prototype:** Printed as the notes say, the two teeth do not form and the grip has no index lock. With supports they print, but the scar is left on the tip of the 2 mm tooth, which is the face the grip rests on (C-06). The frame's guide lips are 5.1 mm of flat ceiling with nothing under them; unsupported they sag into the 0.5 mm gap over the sled flange, supported they need supports dug out of a slot 4.9 mm high and 110 mm long that the notes call a sliding surface.

**Fix:**

- Check: replace the constant with a measured record per print STL: bed contact area; number of islands (layer regions with nothing under them), which must be 0 unless the part's record names the support; flat downward area above the bed by height, with how far it hangs unsupported; area steeper than 50 degrees from vertical. `all_parts_printable` becomes the result of those limits. `overhang_audit.py` produces the areas; it does not find islands yet. Cost: about 40 lines.
- Geometry (the print review owns the choice): cheapest is to declare build-plate supports under the two teeth and give the long tooth's tip clearance (C-06). The alternative is to widen the teeth to x +/-15.5 so they join the channel walls and print as 31 mm bridges. The guide lips need the same decision.
- Rewrite lines 556-557 from the mesh.

---

## C-02 The sled passes the seam bosses with 0.131 mm per side; the file says 0.5

**Severity:** major

**Where:** line 59 (`seam_boss_x_mm=[46.0,70.0]`), lines 136-139 (boss), line 16 (`channel_lower_width_mm=92.738`), line 173 (sled base 91.738), line 572 (`guide_each_side=0.5`), line 584 (`clear_of_the_channel=True`); both frame halves and the sled.

**Evidence:**

- Smallest distance between the centred sled and the frame: 0.131 mm. Free play of the sled across X: 0.131 mm each way.
- Sections of the frame at z 5.2, 7.0 and 9.7: the inner face is at x = 46.000 for y within +/-16, 46.066 at +/-16.5 and 46.369 from +/-17.5 outward. The channel wall is at 46.369 and the sled base edge at 45.869.
- So each seam boss stands 0.369 mm into the channel, from the floor (z 5) to the lip (z 9.9), over about 34 mm centred on the seam, on both sides. Everywhere else the gap is 0.5 mm.
- The two halves can shift 0.103 mm sideways against each other (C-03). With the bosses offset by that much the sled has 0.16 mm in total across its 91.7 mm width (derived: 2 x 0.131 - 0.103).
- `clearances_mm.guide_each_side: 0.5` is the literal at line 572. `seam_teeth.clear_of_the_channel: true` is the literal at line 584. The teeth are clear (x 50 to 66); the boss that carries them is not.
- The 208 moving-assembly rows record 0.0 mm3 and pass (C-05).

**Effect on a PETG prototype:** A 91.7 mm wide part in a slot 0.26 mm wider, for 34 mm, exactly where the sled sits at the start of every round. Expect drag at the seam and possibly a jam, worst when the halves sit slightly offset. The sled also has to pass this spot to be parked for assembly. No print data: settle it with a test print or remove the cause.

**Fix:** `seam_boss_x_mm=[46.5,70.5]` and `seam_tooth_centres_x_mm=[58.5]`, or better derive the boss start from `channel_lower_width_mm/2` so it cannot be typed wrong. The sled then has 0.5 mm per side along the whole channel, the socket walls stay 3.90 mm, and the print width does not change (boss ends at 70.5, thumb wall at 117). Add the measured gap check of C-05. Cost: two numbers.

---

## C-03 Seam teeth: fit, neck width, slack and interlock are not what the files say

**Severity:** major

**Where:** lines 90-103 (`seam_teeth`), 62-63 (parameters), 350-352 (teeth on A, sockets in B), 461-478 (seam checks); `DESIGN_DECISIONS.md` lines 49-51 and 89; both frame halves.

**Evidence:**

| Quantity | Files say | Measured |
|---|---|---|
| Fit per face | 0.2 mm (line 63; `DESIGN_DECISIONS.md` line 50) | 0.092 mm smallest; across X 0.176 mm at the seam plane falling to 0.103 mm at the tip; 0.200 mm only at the tooth end |
| Tooth width leaving its half | 8 mm | 10.01 mm at the seam plane (the 8 mm neck is at y = -2, inside half A) |
| Tooth width at the tip | 16 mm | 15.99 mm |
| Seam faces | not stated | gap 0.000 mm; 1036.33 mm2 of the two faces coincide |
| Slack before the teeth bite | 0.3 mm | 0.2103 mm (gap 0.070 at 0.05, 0.048 at 0.10, 0.026 at 0.15, 0.004 at 0.20) |
| Sideways play | not stated | 0.103 mm each way |
| Vertical step with the sled centred | "blocks" | 0.9 mm free (0.4 under the sled, 0.5 over its flange) before the sled stops it |
| Interlock area | 151.8 mm2 | see below |

- Cause of the fit: line 101 moves the socket's corner points by `clear` instead of moving its faces, and stretches the tip while the neck stays at y = -2. Socket and tooth flanks end up 0.56 degrees out of parallel (derived from slopes 4/8 and 4/8.2), so first contact is the tooth's tip corner.
- Cause of the slack: lines 466-467 divide the fit by a taper over 6 mm; the taper runs 8 mm.
- Interlock: line 473 computes overlap/(d - bite) at d = 2 mm: 258.029/1.7 = 151.8. The same formula at d = 1 mm gives 134.854/0.7 = 192.6, so it is not a property of the joint. With the measured slack it gives 144.2 at d = 2, under its own 150 threshold (line 475). From sections: (15.99 - 10.361)/2 = 2.81 mm of undercut per flank x 19 mm x 4 flanks = about 214 mm2 seated.
- Line 471: the row at 0.1 mm is `True` whenever the displacement is under bite + 0.2, so it cannot fail. The rows at 1.0 and 2.0 mm need more than 0.1 mm3 and measure 134.85 and 258.03.
- Line 477 probes the vertical lock only at a 2.0 mm lift (8066.7 mm3). The first 0.9 mm is free.
- Corners: tooth tips (x +/-50.0 and +/-66.0, y 6.0) and socket corners (x +/-49.8 and +/-66.2, y 6.2) are sharp 63.4 degree corners; tooth roots (x +/-53.0 and +/-63.0, y 0) are sharp re-entrant corners. All run the full height from the bed, z 0 to 19. No radius, no lead-in, no first-layer relief.
- Socket walls are 3.90 mm at the tooth tip (boss faces at 46.0 and 70.0, socket edges at 49.90 and 66.10).

**Effect on a PETG prototype:** Two 19 mm tall vertical-walled joints must be lowered together with 0.09 to 0.18 mm on the flanks while 1036 mm2 of seam face slides at zero clearance. The whole budget along the pull is 0.21 mm, shared by two seam faces and four flanks. Expect to file the teeth before the halves close; this is an expectation from ordinary FDM wall accuracy, not a measurement. Once together the seam has 0.21 mm of pull-apart slack and can step 0.9 mm vertically.

**Fix:**

- Geometry: make the socket a true offset of the tooth: flank lines moved by fit/cos(26.57 degrees) in X, tip by the fit. Start at 0.25 mm and settle it with a coupon (one tooth and socket, 19 mm tall, at 0.15, 0.20, 0.25 and 0.30). Round the tooth tip corners 0.6 mm, chamfer the socket mouth 0.5 mm, and chamfer the bottom 0.4 mm of teeth and sockets at 45 degrees. Cost: slack rises to 0.56 mm (0.25/sin 26.57 degrees) and the seated undercut falls from about 214 to about 180 mm2 (derived).
- Checks: measure the slack by bisection and assert it in a band; measure the undercut from sections; measure the free vertical lift by bisection; delete the row that cannot fail. `assembly_clearances.py` does the first three.

---

## C-04 The frame closes over the parked sled with 0.287 mm to spare, and nothing names that margin

**Severity:** major

**Where:** line 83 (`stop_inner_y_mm`), line 353 (`sled_park_y`), lines 451-455 (lowering paths), line 17 (`backup_stop_clearance_mm=0.5`), line 512; `DESIGN_DECISIONS.md` lines 26-29; sled and both frame halves.

**Evidence:**

- Bare sled travel to its backup stop: 55.2868 mm. Sled half length 55.0. The parked sled's near end is 0.2868 mm from the seam plane.
- Smallest distance between the parked sled and the other half when seated: 0.492 mm (sled bottom edge to that half's floor edge: 0.287 along Y, 0.4 in Z).
- The margin equals `travel_each_mm + backup_stop_clearance_mm - sled_length_mm/2` = 54.7868 + 0.5 - 55. It falls out of where the palm ramp happens to be. No parameter names it and no check asserts it; lines 454-455 pass on overlap = 0.0 at 21 heights.
- With a grip on the sled, parking is impossible. The grip face meets the palm wall 0.5 mm before the sled reaches its stop, which leaves the sled end 0.213 mm across the seam at setting 50 and more at the others. The other grip overhangs the far sled end by 2.0, 7.0, 12.0 and 17.0 mm at settings 50 to 65.

**Effect on a PETG prototype:** The sled prints underside down, so both end faces carry the first-layer flare, and 0.1 to 0.2 mm at each end is the whole margin. Then the second half lands on the sled end and the frame will not close, or will not lift off again, until the sled is trimmed. This is an expectation, not a measurement.

**Fix:** `backup_stop_clearance_mm` 0.5 to 1.5 gives 1.287 mm. Add a named `sled_park_margin_mm`, measure it from the meshes and assert it is at least 1.0. Remove the hard-coded 0.5 at line 512, which would otherwise fail for the wrong reason. Cost: the backup stop block gets 1 mm shorter (10.1 to 9.1 mm); nothing else moves.

---

## C-05 All 531 interference rows are "overlap = 0" tests and cannot see clearance

**Severity:** major

**Where:** lines 240-242 (`overlap`), 412-414, 415-460, 632; `checks.json` keys `collision_tests` (232 rows), `continuous_sweep_tests` (54), `fastener_and_adjustment_paths` (244), `fixed_part_intersections` (1).

**Evidence:** Every one of the 531 rows records exactly 0.0 mm3. `overlap()` is the volume of a boolean intersection, so it is 0.0 for faces that touch and for any gap at all. Measured on the same meshes:

| Interface | Check records | Measured distance | Declared anywhere |
|---|---|---|---|
| Sled to frame, centred | 0.0 mm3 | 0.131 mm | 0.5 (typed) |
| Half A to half B, seam faces | 0.0 mm3 | 0.000 mm over 1036 mm2 | no |
| Seam tooth to socket | 0.0 mm3 | 0.092 mm | 0.2 |
| Grip to sled, seated | 0.0 mm3 | 0.000 mm (2 mm tooth tip on the notch floor, 60 mm2) | no |
| Grip teeth to rib while re-indexing at 6.711 degrees | 0.0 mm3 | 0.062 mm | no |
| Parked sled to seam plane | 0.0 mm3 | 0.287 mm | no |
| Grip to frame | 0.0 mm3 | 1.2725 mm | no |

**Effect on a PETG prototype:** None by itself. It is the reason C-02, C-03, C-04 and C-06 passed: "all clear" means nothing interpenetrates in the ideal model, not that anything fits when printed.

**Fix:** Keep the overlap rows as an interference screen. Add one minimum-distance row per interface (`Manifold.min_gap` in manifold3d), each against a named clearance parameter, and assert measured >= declared - 0.02 mm. Suggested minimums, for the mechanics review to confirm: sliding fits 0.4 mm per side, seam flanks the chosen fit, re-index tooth clearance 0.4 mm, park margin 1.0 mm. Faces meant to touch (palm stop, seam faces, grip seat) are declared as contacts and their area is measured. Cost: about 20 lines; `assembly_clearances.py` is a working version.

---

## C-06 Tooth bearing area restates the parameters; the grip rides on a tooth tip and under load the area is 55 to 70 mm2

**Severity:** major

**Where:** lines 579 and 599 (`tooth_bearing_area_mm2`), 49-51 (teeth, notch floor), 19-20 (deck top 11.0, grip underside 11.2), 489-493; `DESIGN_DECISIONS.md` line 44; grips and sled.

**Evidence:**

- 90 mm2 is `2*15*(2.0+1.0)`, a product of parameters. `DESIGN_DECISIONS.md` lists it under "Measured on the exported geometry".
- Seated, the grip-to-sled distance is 0.000 mm: the tip of the 2 mm tooth (30 x 2 mm, z 13.0) lies on the notch floor (z 13.0). Lowering the grip 0.05 mm overlaps 3.0 mm3. The grip underside is 0.2 mm above the deck and the 1 mm tooth is 1.0 mm above its floor, so the grip rests on one 60 mm2 tooth tip.
- Held level, the bearing area measured from the meshes is 90.0 mm2, which agrees with the product.
- Loaded pose. Assumption: the pull tips the front down 0.2 mm onto the end of the deck (y = 55, z = 11) and lifts the tail until the hook lips catch, as `DESIGN_DECISIONS.md` lines 17-19 describe.

| Setting mm | Tail-up angle deg | 2 mm tooth engaged mm | 1 mm tooth engaged mm | Projected bearing mm2 | Share of 90 |
|---|---|---|---|---|---|
| 50 | 1.55 | 1.551 | 0.281 | 55.0 | 61% |
| 55 | 1.72 | 1.631 | 0.331 | 58.8 | 65% |
| 60 | 1.94 | 1.727 | 0.389 | 63.5 | 71% |
| 65 | 2.21 | 1.854 | 0.469 | 69.7 | 77% |

- The retention rows (lines 489-493) need more than 0.1 mm3 at 0.5 mm and measure 22.5 mm3, in the level pose only.

**Effect on a PETG prototype:** At the 1000 N the documents use, bearing is 14 to 18 MPa, not 11. The short tooth has 0.3 to 0.5 mm of engagement before any corner rounding, so treat the long tooth as carrying the pull: 47 to 56 mm2, 18 to 21.5 MPa (derived). The grip also sits on the one face that needs support to print (C-01), so its rest height is set by a support scar.

**Fix:**

- Check: report the bearing area in the loaded pose, found by bisection on the exported meshes as `check_audit_measurements.py` does, and use that number in the documents.
- Geometry, if supports go under the teeth: lower `index_notch_floor_z_mm` from 13.0 to 12.5 so the tip clears by 0.5 mm (0.3 once the grip settles onto the deck). Cost: 15 mm2, 2.3 percent, of the 645.87 mm2 notched sled section, which v18 already names as its weakest; rerun `structural_screen.py`. The strength review owns that trade.

---

## C-07 Tail hook "engagement" is arithmetic: 12.0 mm reported, 11.0 mm in the mesh, and the lip is never measured

**Severity:** major

**Where:** lines 524-526 (`dovetail_engagement_checks`), 43 (`hook_local_y0_mm=-46.0`), 21 (`hold_tail_inner_y_mm=-45.0`), 142-146, 190-195, 403-404, 479-488, 573; `DESIGN_DECISIONS.md` lines 12, 46, 47; grips.

**Evidence:**

- Lines 524-526 compute `min(hp+y1, 54) - max(hp+y0, 4)` from parameters: 12.0 in all eight rows. In the mesh the undercut lip faces run y 10.0 to 21.0 at setting 55: 11.0 mm. The hook cut starts at local y = -46 but the body ends at -45 (line 190), so 1 mm of the "hook" is air.
- Lip section in the mesh: a triangle 1.186 mm wide (6.114 to 7.300 mm from the rail centre) and 0.87 mm tall (z 11.20 to 12.07), 11.0 mm long, four of them. Sideways overlap with the rail flank: 0.886 mm. Projected catch area 0.886 x 11.0 x 4 = 39.0 mm2 (derived).
- Lift before the lips catch: 1.15 mm by bisection. The build scans in 0.1 mm steps (line 484) and records 1.2. `clearances_mm.cartridge_uplift_upper_bound: 0.61` is a literal (line 573) that contradicts both.
- `hook_lift_needed_mm` 0.706 is `6*tan(6.711 degrees)` (lines 403-404). It assumes a 12 mm hook centred on the pivot.
- No check measures the lip's thickness, overlap or area.

**Effect on a PETG prototype:** The only thing holding the grip's tail down under the pull is four first-layer wedges about 1.2 x 0.9 mm in section, 8 percent shorter than documented, and nothing in the build has ever looked at them. At 0.2 mm layers each lip is four layers 1.05, 0.78, 0.50 and 0.23 mm wide (derived); the top one is narrower than a nozzle. Whether they hold is a test print question. If they shear, the grip rolls out of the sled under load.

**Fix:**

- Checks: measure from the exported grip and sled the lip length, root height, sideways overlap on the rail flank, projected catch area, and the catch lift by bisection to 0.01 mm. Assert each against a named minimum.
- Geometry: set `hook_local_y0_mm` from `hold_tail_inner_y_mm` so they cannot disagree. Then either keep y1 = -34 and document 11.0 mm, or use -33 for a real 12.0 mm, which raises the build's own release angle from 6.71 to 7.34 degrees (derived). The lip section is the strength review's call.

---

## C-08 Checks that cannot fail, and checks that compare the model with itself

**Severity:** major

**Where:** lines listed in the table; `verify_exported.py` line 39.

**Evidence:**

| Lines | What it claims | Why it cannot fail |
|---|---|---|
| 374, 593 | `printable`, `all_parts_printable` | literals (C-01) |
| 593-594, 643 | `fasteners=0`, `grip_fasteners=0`, `seam_fasteners=0`; assert five parts and zero fasteners | literals; `printable_parts` counts the five `add()` calls |
| 323-344, 501, 595, 630 | `no_separate_fasteners_remain` | the function filters the in-memory part list for names that no longer exist, so its list is always empty. Four fastener STLs are in `print\` at the same time (C-12) |
| 512 | backup stop sits 0.5 mm past the win travel | `backup_limit` is defined at line 83 as win travel + 0.5 |
| 524-526, 642 | hook engagement at least 12 mm | parameter arithmetic (C-07) |
| 572-573 | `guide_each_side=0.5`, `flange_under_lip=0.5`, `frame_half_play_upper_bound=0.21`, `total_seam_opening_upper_bound=0.42`, `cartridge_uplift_upper_bound=0.61` | typed numbers. Measured: 0.131, 0.5, 0.21, 0.21, 1.15 |
| 562, 574 | `terminal_grip_to_palm_at_win` 0.0 | literal |
| 579-581, 599-600 | tooth bearing 90, root shear 120, notch wall 2.5 | parameter products (C-06) |
| 584 | `clear_of_the_channel=True` | literal (C-02) |
| 622-623, 637 | crimp ledge 10 mm; "actual" crimp-to-palm difference 5 mm | parameter minus parameter |
| 385, 639 | reaches are 90/85/80/75 | arithmetic on parameters, compared with a typed list and a typed literal |
| 640 | win distances | the same formula on both sides, once with `P[...]` and once with a typed 7 |
| 563, 641 | tail gap at least 10, sled setback at least 2 | `2*(50-45)` and `50+7-55`; both sit exactly on the limit |
| 471 | seam blocks at 0.1 mm | `True` whenever displacement is under bite + 0.2 |
| 294-312 | thumb face width 57.5, height 11, deviation under 0.00002 | once `missing < 0.0001` holds, width and height are those of the rectangle the code just built (lines 299-301), and the deviation is bounded by the mask that chose the faces (line 294). Only `missing` is a measurement |
| 316-320 | `measured_plan_angle_deg=45.0` | literal; the faces were selected for being at 45 degrees. With none found, line 319 raises instead of failing |
| `verify_exported.py` 39 | `abs(117-114/2-60)<.001` | a constant expression |

- Of the 14 final asserts (lines 630-643), six never read the geometry (630, 637, 639, 640, 642, 643) and 641 is two thirds arithmetic. Of the 14 true/false flags in the summary, two are constants.
- Thresholds far below what is measured: stops and backup stops need more than 0.1 mm3 and measure 93.04 and 39.28; teeth 0.1 against 22.5; sled lock 1.0 against 8066.7; seam 0.1 against 134.85 and 258.03. A burr would pass as a stop. Bed fit is `<= 256.001` with no margin (the parts measure 234 x 139).
- Row padding: the 32 stop rows are 8 distinct cases. The 56 terminal-grip rows are 18 distinct facts, because the setting and the travel are added to both sides of the comparison (lines 519-523, 533-541).

**Effect on a PETG prototype:** None by itself. It is why every flag was true while C-01 to C-07 were in the model, which is the 22-of-22 problem the handoff describes.

**Fix:** Delete the constants. Replace each row as listed in "Check by check" below, so that every number in `checks.json` is read from a written STL. Thresholds become named minimums near the expected value (for example stop contact area at least 600 mm2 against 879.5 measured). Cost: about a day of build work; `verify_exported.py` and the scripts here already hold most of the measurements.

---

## C-09 The tilted "continuous" sweeps are not envelopes; the re-index path is certified with 0.062 mm of clearance

**Severity:** minor

**Where:** lines 207-216 (`cartridge_sweep_y`), 400-402 (`release_deg`), 441-443, 448-450; `checks.json` `scope` (line 564).

**Evidence:**

- `cartridge_sweep_y` rebuilds the grip from parameters with plain slots and no hook lips. 22.708 mm3 of the exported grip lies outside its own zero-length sweep.
- Lines 443 and 449 sweep along Y and then tilt the whole swept solid about the hook pivot at its start position. That is a grip climbing a 6.7 degree ramp, not a tilted grip sliding along the rails. Volume of the true tilted pose outside the swept solid: 22.71 mm3 at position 50, 3061.0 at 57.5, 6086.56 at 65, which is 23 percent of the 26759.7 mm3 part. Lowest tooth point at 65: 15.062 true, 16.815 in the swept solid, so the sweep carries the teeth 1.75 mm higher than they travel.
- The real protection is the 61 sampled true poses per side (line 442, 0.25 mm pitch). On those, the smallest tooth-to-sled distance is 0.062 mm between notches and 0.332 mm at a notch, because `release_deg` is the geometric minimum plus 1.0 degree (line 402).
- The grip can tilt to 10.4 degrees before anything else touches (0.1 degree steps, about the build's pivot). Tooth clearance between notches: 0.267 mm at 8.0 degrees, 0.586 at 10.0; at a notch 0.749 at 10.4.
- Lines 448-450 test the swap path against the sled alone and call it `cartridge_swap_with_frame_open`, while `DESIGN_DECISIONS.md` lines 34-36 has the grips going in with the frame closed. The drop itself (line 459) is tested against the closed frame.

**Effect on a PETG prototype:** None expected. The instruction is "lift until it stops", and at the stop the teeth clear by about 0.75 mm. Lifted only to the documented 6.71 degrees the short tooth drags along the rib.

**Fix:** Drop the tilted sweeps. For a straight slide, sample the true pose and record the smallest distance g at step s; between samples the distance cannot fall below g - s/2, so assert g of at least 0.4 mm at 0.25 mm steps. Certify the release at the measured stop, not at the minimum plus one degree. Any swept solid that stays must first pass a containment test: (pose - sweep) volume under 0.01 mm3 at three poses. Test the swap path against the closed frame. Cost: about 30 lines.

---

## C-10 Two sources of truth: 44 of 123 parameters are never read and the solids hold 57 typed numbers

**Severity:** minor

**Where:** lines 14-64 (`P`), 105-140 (`frame`), 172-187 (`sled`), 189-201 (`cartridge`), 207-232 (sweeps).

**Evidence:**

- `P` has 123 entries. 53 drive the exported solids. 26 are read only by checks, reports or sweeps. 44 are read by nothing.
- `frame()`, `sled()` and `cartridge()` contain 57 distinct typed numbers.
- Pairs that already disagree: `dovetail_roof_thickness_mm=3.2` (mesh: 18.8 - 16.6 = 2.2); `hook_local_y0_mm=-46` against a body that ends at -45; `seam_tooth_neck_half_mm=4.0` against 5.0 at the seam plane.
- Pairs that agree only by hand: `sled_base_width_mm` and `sled_body_width_mm` (read by the sweep, lines 221-222) against 91.738 and 81.545 typed at line 173; `crimp_top_z_mm` (checks, sweeps) against 28.8 typed at line 199; `hold_base_width_mm` (check, line 514) against 80 typed at line 190; `dovetail_start_y_mm` and `dovetail_end_y_mm` (check, line 524) against 4 and 54 typed at line 175; `thumb_wall_front_y_mm`, `thumb_wall_back_y_mm`, `thumb_wall_thickness_mm` and the five `thumb_brace_*` entries (never read) against the numbers typed at lines 127-131; `provisional_print_bed_mm` (never read) against 256.001 typed at line 377.
- Stale entries that describe parts that are gone: `fastening`, `grip_boss_width_mm`, `grip_boss_top_z_mm`, `reach_revision_status`.

**Effect on a PETG prototype:** None today. In v19, an edit to a typed number leaves the matching parameter, check and sweep at the old value, and the checks still pass because they agree with the parameter.

**Fix:** Each dimension once, in `P`; the three geometry functions take every number from it; delete the 44 unused entries. Better still, make it not matter: measure every reported number from the written STLs. `check_audit_measurements.py` has the AST scan that produced these counts and can run as a build step that fails on a new typed number. Cost: half a day.

---

## C-11 Names that describe parts that no longer exist, and dead fastener code

**Severity:** minor

**Where:** lines 12, 236-237, 323-344, 361-369, 371, 421, 448, 566, 568, 571, 592, 606; `cad\threads.py`.

**Evidence:**

- `fastener_and_adjustment_paths`, `fastener_path_samples`, `max_fastener_path_overlap_mm3` (lines 566, 606): 244 rows, none about a fastener.
- `opposing_cartridges_and_pins` (line 421): there are no pins.
- `horizontal_bolt_print_footing_checks` (line 568): always empty.
- `dovetail_engagement_checks` (line 571): the dovetail is now an 11 mm hook.
- `cartridge_swap_with_frame_open` (line 448): the frame is closed when the grips go in.
- Dead code: the `grip_bolt` and `key_bolt` branches (lines 236-237, 361-369, 371), `exported_bolt_print_measurements` (323-344), `cyl` and `cyl_x` imported and unused (line 12), `threads.py` hashed at line 592 and imported nowhere.
- None of `build_viewer.py`, `verify_viewer.cjs`, `viewer_layout.js`, `verify_exported.py` or `structural_screen.py` reads these keys, so they can be renamed freely.

**Effect on a PETG prototype:** None. A reader of the summary takes "244 fastener path samples, all clear" for something it is not.

**Fix:** Rename to `assembly_and_adjustment_paths`, `opposing_grips`, `tail_hook_checks`, `grip_swap_path`. Delete the dead branches, the bolt function and `threads.py`. Cost: under an hour.

---

## C-12 Eight stale STLs and other files that do not belong to the five-part design

**Severity:** minor

**Where:** `v18\assembly\` and `v18\print\`; `v18\cad\`.

**Evidence:**

- `centre_stitch_key_left.stl`, `centre_stitch_key_right.stl`, `frame_key_retainer_left.stl`, `frame_key_retainer_right.stl`, in both folders: eight files. Written 2026-09-28 14:09; the five current parts 23:42:22. Not in `model.json`. The four in `print\` are byte for byte the files of the same names in `v16\print\` and `v17\print\`.
- They are clean meshes (closed, 8836 and 7120 facets), so a slicer accepts them without complaint.
- `build.py` never empties or audits its output folders: a rebuild of a copy left all eight in place. `no_separate_fasteners_remain: true` comes from the in-memory part list (C-08). `verify_exported.py` walks `model.json`, so it does not see them either.
- `print\adjustable_crimp_a.stl` and `print\adjustable_crimp_b.stl` are the same solid turned 180 degrees about Z (0.0 mm mismatch). Not a defect: one file printed twice is enough.
- `cad\threads.py` is unused; `cad\__pycache__\threads.cpython-314.pyc` is its cache.

**Effect on a PETG prototype:** Someone who prints the folder gets four keys and retainers with nowhere to go.

**Fix:** Delete the eight files, `threads.py` and the cache. The build writes into empty folders and asserts that the STL names in each folder equal the part list. `print_vs_assembly.py` reports any file not in `model.json`. Cost: minutes.

---

## C-13 Needle triangles and one-micron steps in the meshes

**Severity:** minor

**Where:** `compact_frame_a.stl`, `compact_frame_b.stl`, `low_captured_sled.stl`, grips; line 158 (`+0.001`); lines 127-131 (rounded blocks against flat walls).

**Evidence:**

| Mesh | Faces under 0.001 mm tall | Edges under 0.01 mm | Vertex pairs under 1 micron apart | Worst case and where |
|---|---|---|---|---|
| Frame A | 7 | 10 | 2 | a 26.4 mm long triangle 0.0000033 mm tall on the x = -57 wall at (-57, -103.25, 0.49); pairs at (-57, -112.04, 0.29) and (-56.73, -127.04, 0) |
| Frame B | 5 | 8 | 1 | 0.00005 mm tall at (57, 103.25, 0.49); pair at (57, 112.04, 0.30) |
| Sled | 0 (32 faces exactly 0.001 mm tall) | 32 | 0 | at (+/-15.03, +/-4, 11.0) and (+/-40.72, +/-4, 11.0), from the `+0.001` at line 158 |
| Grips | 0 (24 under 0.01 mm) | 4 | 0 | 0.0022 mm tall at the crimp end, (+/-39, front face, z 18.6) |

- Each frame also has 38 triangle pairs that touch along collinear filler triangles. They are a triangulation artifact: 0 crossing pairs, 0 overlapping coplanar pairs, 0 folded pairs in every file.

**Effect on a PETG prototype:** None expected; a slicer discards areas this small. A stricter consumer (CAD import, a mesher) would stumble, and they are the reason a naive thin-wall scan reports micron "walls" at z 0 to 0.006 on the frames.

**Fix:** Cut the tail recess from the deck slab before the rails and bridge are added, with the cut box 1 mm proud of the deck, so line 158 needs no `+0.001`; this also removes the 2 mm pockets under the bridge (C-01). Before export, merge vertices closer than 0.0001 mm and collapse faces under 0.0001 mm tall, then count what is left with `stl_integrity.py` and record the count. Cost: about an hour.

---

## C-14 Features below the nozzle, and crevices

**Severity:** minor

**Where:** lines 46, 52, 127-131, 173, 176, 180, 199; sled, grips, frame halves.

**Evidence** (no wall under 0.8 mm was found anywhere else):

| Part | Feature | Location (assembly mm) | Size |
|---|---|---|---|
| Sled | Four fins left between the tail recess and the deck edge | x +/-(40.700 to 40.7725), y +/-(2 to 46), z 10.2 to 11.0 | 0.0725 mm wide, 0.8 tall, 44 long. The recess band ends at 40.7 (line 46); the deck edge is at 40.7725 (line 173) |
| Sled | Ledge at the foot of each rib flank | x +/-(15.00 to 15.05), up to z 11.0 | 0.05 mm (band starts at 15.05, rib edge at 15, lines 46 and 176) |
| Sled | Centre mark | x +/-18, y +/-0.35, z 18.8 to 19.1 | 0.7 mm wide, 0.3 mm proud: under two perimeters and 1.5 layers (lines 52, 180) |
| Sled | Acute crevice under each rail flank | along the rails at z 11.0 to 11.35 | gap under 0.4 mm; harmless, the hook lips do not reach it |
| Grip | Hook lip feather edge | 6.11 to 6.66 mm from each rail centre, 11 mm long | under 0.4 mm thick (C-07) |
| Grip | Groove at the crimp root | z 18.8 to 19.0, both faces | 0.042 mm deep: the 0.5 mm fillet starts 0.3 mm below the deck (line 199) |
| Frame | Crevice between the body's corner and the thumb wall end | x +/-(54.82 to 55.14), y +/-131.6, z 0.9 to 13.1 | 0.18 mm: the wall starts at x = 55 (line 127) where the 6 mm corner has already curved in to 54.85 |
| Frame | V groove where each brace meets the thumb wall | x about +/-95.9, y about +/-123, z 1.2 to 12.8 | 0.05 to 0.27 mm |
| Frame | Seam tooth tips, roots and socket corners | see C-03 | sharp 63.4 degree corners, full height |

**Effect on a PETG prototype:** The slicer drops or fuses these, so the print differs from the mesh there. With thin-wall detection on, the four fins can print as hairs and shed into the rail grooves. The centre mark is the start reference for every round and may not print.

**Fix:** Run the recess out through the deck edge (band to 40.7725, taken from the deck width) and start it at the rib (15.0). Centre mark 1.2 mm wide and 0.4 mm proud. Thumb wall from x = 54. Add `thin_features.py` to the build: no wall under 0.8 mm and no gap under 0.4 mm except those listed by name. Cost: four numbers and a build step.

---

## C-15 The assembly order and opening instructions in `model.json` cannot be followed

**Severity:** minor

**Where:** line 550 (`assembly_order[0]`), line 549 (`adjustment_instructions[4]`), against lines 456-457 and `DESIGN_DECISIONS.md` lines 34-36.

**Evidence:**

- Line 550 puts the grips on the sled as step 1, before the frame is closed. Line 549 says to open the frame and "then slide a cartridge off".
- Measured (C-04): with a grip on, the sled stops 0.5 mm short of its parked position and its end is 0.213 mm to 15.2 mm across the seam; the opposite grip overhangs the far end by 2.0 to 17.0 mm. Both grips must be off before the frame can close or open.
- The comment at lines 456-457 and `DESIGN_DECISIONS.md` say exactly that, so the same build writes both versions.
- The viewer's "Print and assembly guide" link goes to `printing.html`, which does not exist, so `model.json` is the only step list.

**Effect on a PETG prototype:** Whoever follows the shipped order cannot close the frame, and whoever follows the opening instruction cannot lift a half.

**Fix:** Order: sled into one half and parked; lower the other half; centre the sled; drop each grip in at the palm end and slide it onto its rails. Opening: grips off first. Cost: text.

---

## C-16 Documentation drift: statements that are now false

**Severity:** minor

**Where:** `DESIGN_DECISIONS.md`, `model.json`, `checks.json` (both written by `build.py`; its line is given), `build.py` comments, `viewer_template.html` and the `index.html` built from it.

**Evidence:**

| Source | Says | Geometry or code says |
|---|---|---|
| `DESIGN_DECISIONS.md` 12 | lips "over the last 12 mm of its tail" | 11.0 mm (C-07) |
| 17 | pull applied "18 mm above the teeth" | crimp top is z 28.8, tooth bearing is z 13.0 to 15.0: 15.8 mm at the very most; 8.9 mm from the middle of the crimp's flat face to the middle of the long tooth |
| 21-22 | "Each frame half grows a tooth on each side ... The two sets mesh" | half A has both teeth, one per side; half B has two sockets (lines 350-352) |
| 38, 44 | bearing area 90 mm2, "measured on the exported geometry", 11 MPa | a parameter product; 55.0 to 69.7 mm2 under load (C-06) |
| 46 | hook engagement 12.0 mm | 11.0 mm |
| 47, 85 | catch lift 1.2 mm, "measured by scanning" | 1.15 mm; the scan steps by 0.1 |
| 49, 55 | interlock 151.8 mm2 "measured off the geometry", 6.6 MPa | depends on the probe distance (C-03) |
| 50 | tooth "8 mm wide leaving its half ... 0.2 mm fit per face" | 10.0 mm at the seam plane; 0.092 mm smallest |
| 51, 89 | slack 0.3 mm | 0.21 mm |
| 52 | frame half print size 234 x 139 x 33.8 | half A only; half B is 234 x 133 x 33.8 |
| 53 | 37 retention checks | 38 rows |
| 36 | the slide onto the rails is something "the checks walk through" | the drop is checked against the closed frame; the slide only against the sled (lines 448-450) |
| 107 | rebuild takes "about 90 seconds" | 5.3 s for a full rebuild of a copy on this machine |
| `model.json` `status` (542) | halves "held by integral snap latches at the seam", "latch force" | there is no latch: dovetail teeth locked by the sled |
| `parameters.fastening` (54) | "two reinforced frame keys retained by the existing horizontal-print D-flat screws" | no keys, no screws |
| `parameters.reach_revision_status` (38) | "Four independent 10 mm fit settings" | 5 mm pitch: 90, 85, 80, 75 |
| `parameters.dovetail_roof_thickness_mm` (57) | 3.2 | 2.2 |
| `parameters.grip_boss_width_mm`, `grip_boss_top_z_mm` (55) | 30, 15 | there is no grip boss |
| `parts[].print_orientation` (371), grips | "broad flat underside on bed" | 1078 mm2 of a 4160 mm2 footprint, in four strips |
| `print_notes[1]` (555) | "cartridges and broad keys print flat" | no keys |
| `print_notes[2]` (556) | seam teeth "at 14 mm pitch, 6 mm wide where they leave their own half and 10 mm where they reach into the other, 0.25 mm clearance per face" | one tooth per side at x +/-58; 10.0 mm at the seam, 16.0 at the tip; 0.092 to 0.2 mm |
| `print_notes[2]` (556) | keep the grip teeth and sliding surfaces free of supports | neither the teeth nor the guide lips can print that way (C-01) |
| `print_notes[3]` (557) | teeth "stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers" | 2.0 and 1.0 mm, recessed, 1.8 and 2.8 mm above the bed |
| `print_notes[3]` (557) | "the sled keeps its full section at every setting" | 645.87 mm2 at the notches against 732.51 mm2 elsewhere (v18's own `structural_screen.json`), and four recess bands are cut 0.8 mm into the deck |
| `assembly_order[0]` (550), `adjustment_instructions[4]` (549) | grips on first, off last | impossible (C-15) |
| `checks.json` `scope` (564) | "continuous conservative motion envelopes" | not envelopes (C-09) |
| `clearances_mm.guide_each_side` (572) | 0.5 | 0.131 at the seam bosses |
| `clearances_mm.total_seam_opening_upper_bound` (572) | 0.42 | 0.21 |
| `clearances_mm.cartridge_uplift_upper_bound` (573) | 0.61 | 1.15, and 1.2 elsewhere in the same file |
| `clearances_mm.minimum_dovetail_engagement` (574), `summary.minimum_dovetail_engagement_mm` (614) | 12.0 | 11.0 |
| `seam_teeth.neck_width_mm`, `fit_per_face_mm` (582-583) | 8.0, 0.2 | 10.0, 0.092 |
| `nominal_retention_checks[].taper_bite_mm` (470) | 0.3 | 0.21 |
| `summary.no_separate_fasteners_remain` (595) | true | four fastener STLs are in `print\` |
| `build.py` 2 | "The four centred reaches are 90/80/70/60 mm" | 90/85/80/75 (line 24) |
| `build.py` 5 | "verified key retention" | no keys |
| `build.py` 93-95 | "The gaps between them are therefore the other half's teeth" | one tooth per side; half B has none |
| `build.py` 220 | sweep fills the "indexing bores" | v18 has notches, no bores |
| `build.py` 324 | "Check actual delivered bolt STLs" | it never opens the folder |
| `viewer_template.html` 35 | links to `strength-review.html`, `thumb-brace.svg`, `reach-reference.svg`, `palm-slope.svg`, `printing.html` | none of the five exists in `v18\` |
| `viewer_template.html` 59, 60 | slider end label "60 mm reach" | the shortest reach is 75 mm |
| `viewer_template.html` 61 | "Example: A at 90 mm reach pulls 54.8 mm; B at 60 mm reach pulls 24.8 mm" | no 60 mm setting; 75 mm pulls 39.8 mm |
| `viewer_template.html` 58 | "30 mm of adjustment, in 10 mm steps" | 15 mm in 5 mm steps; the script overwrites this at load (line 95), so it shows only if the script fails |

Stale rather than false: `print_notes[6]` (560) says the Bambu model is unconfirmed; `frame_half_play_upper_bound: 0.21` (572) is a typed number that happens to equal the measured slack.

**Effect on a PETG prototype:** Wrong print settings (supports), wrong expectations of fit, and a strength argument built on numbers the mesh does not have.

**Fix:** Generate every number in the documents from measurements on the written STLs, and regenerate the notes whenever they change. Delete the rest. Cost: an hour once C-08 is done.

---

## C-17 The one independent mesh check is not part of the build and has left no result

**Severity:** minor

**Where:** `v18\verify_exported.py` (lines 24, 39, 59); `DESIGN_DECISIONS.md` lines 104-108.

**Evidence:**

- `verify_exported.py` reads the STL files without importing the builder and measures reach, crest height, crimp height, slope angle and the stops. Line 59 writes `independent_mesh_checks.json`. `v16\` and `v17\` have that file; `v18\` does not, and the "Files" section does not mention the script.
- A copy run in the scratch folder passes: reaches 90, 85, 80, 75 from sections of the grip; crest 33.8; crimp top 28.8; slope 45.000 degrees.
- Its limits: it walks `model.json`, so it cannot see stray STLs; line 24 allows any extent under 256 with no margin; line 25 compares print and assembly by volume only; the second half of line 39 is a constant.
- `structural_screen.py` reproduces its JSON (worst 28.40 MPa at the notched sections) but needs `..\v16\` to run.

**Effect on a PETG prototype:** None. The only check that could contradict the builder was not shown to have run on v18.

**Fix:** Make it the last step of the build, fail the build if it fails, and keep its output. Extend it with the measurements in `stl_integrity.py`, `print_vs_assembly.py`, `assembly_clearances.py`, `thin_features.py` and `overhang_audit.py`. Cost: an hour.

---

## C-18 Question: does the seam ever carry the pull in tension?

**Severity:** question (no measurement behind it)

**Where:** lines 472-475 (`at_1000N_MPa`); `DESIGN_DECISIONS.md` lines 55-58.

**Evidence:** None measured; this is a load-path argument. Each player's fingers pull the sled and the same hand's palm pushes its own frame half toward the centre. If that is right, in play the two halves are pressed together across the seam and the pull runs through the sled. The 1036 mm2 of seam face would then be the loaded surface, and the teeth would matter for handling and carrying, not for the 1000 N the files rate them at (6.6 MPa).

**Effect on a PETG prototype:** If true, the seam tooth fit can be chosen for easy assembly (C-03) rather than for strength.

**Fix:** For the mechanics and strength reviews to answer. If confirmed, drop `at_1000N_MPa` from the seam check and state the seam's real load case.

---

## Check by check: keep, fix or replace in v19

| Check (`checks.json` key or summary flag) | Lines | Reads today | Verdict | A v19 version must measure |
|---|---|---|---|---|
| `parts[].watertight`, `winding_consistent`, `components`, `print_watertight`; `all_print_meshes_watertight` | 374-377, 601 | the in-memory mesh before it is written | fix | each written STL read back raw: size against facet count, closed, consistent winding, one body, no zero-area or duplicate faces, no crossing triangle pairs |
| `parts[].printable`; `all_parts_printable` | 374, 593 | a literal | replace | islands, unsupported flat area by height, steep area, bed contact (C-01) |
| `fits_provisional_256mm_cube` | 377, 602 | in-memory extents against 256.001 | fix | extents of the written print STL against the bed minus a named margin (v18: 11.0 mm per side in X) |
| print mesh = assembly mesh moved | none | nothing | add | largest facet deviation after the move under 0.0001 mm, lowest Z = 0 |
| folder contents | none | nothing | add | STL names in each folder equal the part list |
| `collision_tests` (232) | 415-421, 433-435 | overlap volume, sampled | keep, add | smallest distance per interface against a named clearance (C-05) |
| `continuous_sweep_tests`, straight (48) | 422-425 | overlap of a sweep rebuilt from parameters | fix | sampled smallest distance with the half-step bound, or a sweep of the exported solid that passes a containment test |
| `continuous_sweep_tests`, tilted and swap (6) | 443, 449, 450 | not an envelope | replace | C-09 |
| `fixed_part_intersections` (1) and `seam_teeth_mesh_without_interference` | 436-438, 462-464 | the same overlap twice | keep one, add | flank distance against the fit; seam face contact area |
| `positive_stop_checks` (32) | 426-432 | overlap at the limit and 0.1 mm past it | keep, tighten | contact travel by bisection equals the win distance within 0.01; contact area above a named minimum; 8 rows, not 32 |
| `fastener_and_adjustment_paths` (244) | 440-460 | overlap on true poses, sampled | keep, rename, add | smallest distance on each path; release at the real stop angle; swap path against the closed frame |
| `seam_teeth_block_horizontal_separation` (3) | 468-471 | overlap above 0.1 mm3; one row always true | replace | slack by bisection, in a band |
| `seam_interlock_projected_area` | 472-475 | overlap/(d - bite) | replace | undercut from sections |
| `centred_sled_blocks_vertical_separation` | 476-478 | overlap at a 2 mm lift | replace | free vertical lift by bisection (v18: 0.9 mm) under a named limit |
| `tail_hook_catches_cartridge_uplift` (8) | 479-488 | scan in 0.1 mm steps | fix | bisection to 0.01 (v18: 1.15); lip length, section and overlap (C-07) |
| `teeth_index_cartridge_pull` (16) | 489-493 | overlap at 0.2 and 0.5 mm | fix | free play by bisection (v18: 0.25 each way); bearing area in the loaded pose (C-06) |
| `tilt_lifts_every_tooth_clear_of_the_rib` (8) | 494-499 | overlap = 0 at the release angle | fix | smallest distance at the documented angle, at a notch and between notches (v18: 0.332 and 0.062) |
| `exported_contact_measurements` (2) | 244-272 | faces of the exported STLs | keep | name the 21.0 typed at line 272 |
| `exported_palm_surface_measurements` (2) | 273-282 | exported vertices | keep | nothing more |
| `exported_thumb_surface_measurements` (4) | 286-312 | exported faces; three of four terms follow from the first | fix | keep the missing-area term; drop or properly measure the rest |
| `exported_thumb_brace_measurements` (4) | 313-320 | exported faces; the angle is a literal | fix | angle from the selected normals; fail, not raise, when none are found |
| `horizontal_bolt_print_footing_checks`; `no_separate_fasteners_remain` | 323-344, 595 | always empty | replace | the folder audit above |
| `backup_stop_checks` (2) | 504-512 | overlap, plus a tautology | fix | keep the overlap part; measured margin past the win travel (v18: 0.500) and park margin (v18: 0.287) |
| `no_lateral_cartridge_stop_projections` (2) | 513-514 | exported X extent | keep | nothing more |
| `exported_mesh_terminal_grip_checks` (56) | 515-541 | exported vertices and bounds | keep, de-duplicate | 18 rows carry all of it |
| `dovetail_engagement_checks` (8) | 524-526 | parameters | replace | C-07 |
| `reach_checks`; assert at 639 | 385, 639 | parameters | replace | `verify_exported.py` lines 41-48 measure reach from a section of the grip: move that into the build |
| `clearances_mm` | 572-575 | literals and arithmetic | replace | every entry measured (C-05) |
| `release_geometry` | 576-581 | arithmetic | replace | tilt at the stop (v18: 10.4 degrees), tooth distance there, loaded bearing area |
| `seam_teeth` | 582-586 | parameters and a literal | replace | neck at the seam plane, head, fit, slack, channel clearance, all from sections |
| asserts at 637, 640, 641, 643 | 637-643 | arithmetic and literals | replace or delete | crest and crimp top from the meshes (`verify_exported.py` lines 30-32) |
| `source_files_sha256` | 592 | file hashes | keep | drop `threads.py`; add the hash of every written STL |

---

## Checked and fine

- All 18 STLs: file size matches the facet count; closed; consistent winding; one body; no zero-area or duplicate faces; no non-manifold edges or vertices; 0 crossing, 0 overlapping coplanar and 0 folded triangle pairs; stored normals agree with the winding (largest deviation 0.000003 degrees); manifold3d accepts each. The frames have two through holes each (the brace windows), as designed.
- Volumes: frame A 208316.80, frame B 202201.51, sled 79133.73, each grip 26759.75 mm3.
- Print against assembly: all nine pairs are pure translations (largest facet deviation 0.0000034 mm, largest volume difference 0.003 mm3), lowest Z = 0, centred in X and Y. Moves: frame A (0, +63.5, 0), frame B (0, -66.5, 0), sled (0, 0, -5.4), grips (0, +/-36, -11.2).
- Bed: frame A 234 x 139 x 33.8, frame B 234 x 133 x 33.8, which leaves 11.0 mm each side in X and 58.5 or 61.5 in Y on a 256 mm bed. Sled 91.7 x 110 x 13.7. Grips 80 x 52 x 17.6.
- No wall under 0.8 mm and no gap under 0.4 mm other than those in C-14 and C-03.
- The seam teeth themselves are outside the channel (x 50 to 66 against a wall at 46.37). It is the boss that intrudes (C-02).
- Positive stops: the grip face meets the palm wall at the win distance, 879.5 mm2 of flat contact. This is one of the build's real measurements on exported faces, and so are the palm slope (24.34 mm straight length, crest 33.8) and the missing-area term of the thumb face.
- Release path about the build's pivot at 1, 2, 3, 4, 5, 6 and 6.711 degrees: zero overlap at every step at all four settings. Grip to frame 1.2725 mm throughout. Grip play on the sled 0.25 mm each way along Y and 0.3 mm across X.
- Sled vertical play 0.4 mm down and 0.5 mm up, matching the parameters.
- Provenance: the hashes in `checks.json` match `build.py`, `cadlib.py` and `threads.py`; `_run.log` equals the `checks.json` summary; a rebuild of a copy reproduces the ten current STLs, `model.json` and `checks.json` byte for byte.
- Viewer: `index.html` embeds the same five parts (assembly hashes and print bytes match) and its manifest hash matches `model.json`. `viewer_layout.js` is consistent with the model.
- `verify_exported.py` and `structural_screen.py` pass and reproduce on copies (C-17).

## Scripts

All in `v19\review\cad_integrity\`. None imports or runs `v18\cad\build.py` in place. They need Python with numpy, scipy, shapely and manifold3d; `check_audit_measurements.py` also needs trimesh. The outputs behind this report are in `v19\review\cad_integrity\results\`.

| Script | Command | Answers |
|---|---|---|
| `stl_integrity.py` | `python stl_integrity.py OUT.json v18\print v18\assembly` | closed, winding, bodies, degenerate and duplicate faces, slivers, self-intersection (C-13) |
| `thin_features.py` | `python thin_features.py OUT.json v18\print\low_captured_sled.stl ...` | walls under 0.8 mm, features and gaps under 0.4 mm (C-14) |
| `print_vs_assembly.py` | `python print_vs_assembly.py OUT.json v18` | same solid on the bed, bed margin, files not in `model.json` (C-12) |
| `assembly_clearances.py` | `python assembly_clearances.py OUT.json v18` | distances and free play at the seam, sled and grips (C-02 to C-07) |
| `check_audit_measurements.py` | `python check_audit_measurements.py OUT.json v18 COPY_OF_CAD_FOLDER` | provenance, parameter use, loaded tooth engagement, sweep containment, thresholds (C-06, C-08 to C-10). Give it a copy of `v18\cad\`: it imports `build.py` without running it, and Python would write a cache next to the original |
| `overhang_audit.py` | `python overhang_audit.py OUT.json v18\print\adjustable_crimp_b.stl ...` | downward-facing area above the bed (C-01) |
| `release_tilt_probe.py` | `python release_tilt_probe.py OUT.json v18` | release stop angle and tooth clearance (C-09). Saved copy of a probe run inline; no output file in `results\` |
