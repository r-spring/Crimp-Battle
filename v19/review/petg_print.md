# Crimp Battle v18: PETG printability review

13 findings: 2 critical, 6 major, 5 minor. All five parts sliced in Bambu Studio 2.8.2 with Generic PETG.
1. **P-01 (critical)** The seam teeth will not drop together in PETG: the real side clearance is 0.10 mm, not 0.2, and the seam faces have none.
2. **P-02 (critical)** Both grip teeth start printing in mid-air (the slicer says "floating regions"), and tooth 1 seats on a 0 mm gap.
3. **P-03 (major)** The four channel lips are 5.1 mm flat overhangs 110 mm long; the only support for them stands on the sled's running faces.
Not checked: nothing was printed. Fit figures for PETG are rules of thumb, not measurements from a printer.

Reviewed 2026-12-03 against `v18/` as built on 2026-09-28. Nothing in v18 was changed.

## How this was done

- **Slicing**: `slice_v18/slice_v18.py` puts each of the five `v18/print/*.stl` files alone on a 256 x 256 mm plate,
  centred, in the exported orientation, and slices it with the Bambu Studio command line. Four runs:
  A1 with supports off, A1 with supports on (normal, auto, default 30 degree threshold), A1 with the Strength
  process, and P1S. Layer height 0.2 mm, 0.4 mm nozzle, Generic PETG, textured PEI plate. Two more runs
  slice one grip on its side, for the orientation question at the end.
- **Mesh measurements**: `measure_v18.py` reads the exported STLs and writes `measure_v18.json`. It finds
  material with nothing under it layer by layer, features narrower than one and two 0.42 mm lines, and the
  free travel of each mating pair by moving one assembly mesh until it overlaps the other.
- **Evidence kept**: `slice_v18/slice_summary.json` (everything parsed from the G-code),
  `slice_v18/runs/<run>/<part>/result.json` (the slicer's own result) and `summary.json`,
  `slice_v18/previews/*.png` (nine layer pictures). G-code is in `slice_v18/work/`, which is not committed.
- The X1C was not sliced on its own. It uses the same process profile as the P1S (`0.20mm Standard @BBL X1C`)
  and has the same bed exclusion, so the P1S run stands for both.

## Slicing results

### Footprint and margin (part centred, as exported, no rotation)

| Part | Footprint X x Y x Z (mm) | Margin left / right | Margin front / back | First layer area |
|---|---|---|---|---|
| `compact_frame_a` | 234.0 x 139.0 x 33.8 | 11.0 / 11.0 | 58.5 / 58.5 | 17 768 mm2 (55% of its rectangle) |
| `compact_frame_b` | 234.0 x 133.0 x 33.8 | 11.0 / 11.0 | 61.5 / 61.5 | 17 446 mm2 |
| `low_captured_sled` | 91.7 x 110.0 x 13.7 | 82.1 / 82.1 | 73.0 / 73.0 | 10 083 mm2 |
| `adjustable_crimp_a`, `_b` | 80.0 x 52.0 x 17.6 | 88.0 / 88.0 | 102.0 / 102.0 | 1 072 mm2 in four strips |

The slicer's outermost extrusion centreline is 0.21 mm inside each figure. Its automatic brim added nothing on
any part. Turning a frame half 20 degrees about Z raises its smallest margin from 11.0 to 16.6 mm
(`measure_v18.json`, `bed_fit`).

### Does the P1S / X1C profile change anything?

| | A1 | P1S (and X1C) |
|---|---|---|
| Printable area | 256 x 256, nothing excluded | 256 x 256, less 18 x 28 mm at the front left corner |
| Frame half against the exclusion | not applicable | clear by 30.5 mm in Y (frame A starts at Y 58.5) |
| Start-up purge on the bed | one line at Y 1, X 108 to 153 | lines at Y 3 to 13, X 18 to 240 |
| Nearest part to the purge | 57.5 mm | 45.5 mm |
| First-layer (elephant foot) compensation | 0.075 mm | 0.15 mm |
| Textured plate temperature, Generic PETG | 80 C | 70 C |
| Volumetric limit, Generic PETG | 8 mm3/s | 12 mm3/s |
| Slicer warnings | grips only | grips only, same text |

Nothing fouls on either machine. The P1S prints about 25% faster and halves the first-layer flare.

### Slicer warnings

| Part | Supports off | Supports on |
|---|---|---|
| Frame A, frame B, sled | none | none |
| Grip A, grip B | "It seems object adjustable_crimp_a has floating regions. Please re-orient the object or enable support generation." | none |

The slicer gives no warning for the frame's channel lips with supports off, although it prints 5.1 mm of
each over air (P-03). No warning is not the same as printable.

### Supports (A1, supports on, normal auto)

| Part | Support volume | Where it lands |
|---|---|---|
| Frame A | 1.63 cm3 (2.1 g) | 1.50 cm3 on the channel floor at X 40.3 to 45.8, the strip the sled flange runs on, the whole 110 mm of both sides; 0.13 cm3 on the bed just outside the seam face |
| Frame B | 1.63 cm3 (2.1 g) | the same, mirrored |
| Sled | 0.04 cm3 | eight slivers inside the 0.8 mm slot under the centre bridge (P-11), on the part |
| Grip A, grip B | 3.71 cm3 (4.7 g) each | 3.64 cm3 on the bed, filling the central channel and both rail grooves; 0.08 cm3 on the four tail hook lips |

### Print time and material

Slicer estimates, one part per plate, including the machine's start-up routine.

| Part | A1 Standard (2 walls, 15%) | A1 Standard + supports | A1 Strength (6 walls, 25%) | P1S Standard |
|---|---|---|---|---|
| Frame A | 3 h 21 m, 91.3 g | 3 h 27 m, 93.4 g | 5 h 12 m, 141.8 g | 2 h 31 m, 91.3 g |
| Frame B | 3 h 17 m, 88.5 g | 3 h 23 m, 90.6 g | 5 h 09 m, 138.8 g | 2 h 28 m, 88.5 g |
| Sled | 1 h 46 m, 42.6 g | 1 h 46 m, 42.6 g | 2 h 17 m, 58.6 g | 1 h 23 m, 42.6 g |
| Grip A | 49 m, 16.6 g | 1 h 01 m, 21.3 g | 1 h 03 m, 23.6 g | 40 m, 16.6 g |
| Grip B | 49 m, 16.6 g | 1 h 01 m, 21.3 g | 1 h 03 m, 23.6 g | 40 m, 16.6 g |
| **All five** | **10.0 h, 256 g** | **10.6 h, 269 g** | **14.7 h, 386 g** | **7.7 h, 256 g** |

The Strength process is the realistic one for a part two people pull against. Allow about 15 hours and 400 g.

## Fit clearances for PETG

"Designed" is measured on v18's exported assembly meshes (`measure_v18.json`, `clearances` and `details`).
"PETG needs" is a rule of thumb for a Bambu 0.4 mm nozzle, not a measurement: outside walls print 0.05 to
0.15 mm fat, slots and sockets close up 0.1 to 0.2 mm per face (the same figure `HANDOFF-2026-09-15.md` E1
used), the first layer flares 0.1 to 0.2 mm unless the slicer trims it, a face printed on support loses
0.2 to 0.4 mm and comes out rough, and PETG sliding on PETG grabs, so a sliding fit wants clean faces and
0.3 mm or more per side.

| # | Interface | Designed | PETG needs | Verdict |
|---|---|---|---|---|
| 1 | Seam faces at Y = 0 | 0.00 mm, the faces coincide | flat faces with the bed edge relieved | P-01 |
| 2 | Seam tooth flank in its socket, across X | 0.18 mm at the neck, 0.10 mm at the head; half B has 0.103 mm of side play | 0.30 mm square to the flank, the same all along it | P-01 |
| 3 | Seam tooth tip to socket end | 0.20 mm | 0.4 mm, so the faces seat before the tip does | P-01 |
| 4 | Seam opening before the teeth bite | 0.21 mm (the design note says 0.3) | grows to 0.67 mm at 0.30 clearance with today's taper | P-01 |
| 5 | Sled flange to channel wall, across X | 0.50 mm; **0.13 mm beside the seam bosses** | 0.4 to 0.5 mm | P-04 |
| 6 | Sled deck to lip edge, across X | 0.50 mm | 0.4 to 0.5 mm | fine |
| 7 | Sled flange under the lip, Z | 0.40 mm under the sled, 0.50 mm over the flange | 0.4 mm of clean gap over the flange | fine only if the lip prints clean, P-03 |
| 8 | Parked sled end to the seam plane | 0.28 mm | 0.8 mm | P-05 |
| 9 | Sled to backup stop | 0.5 mm past the primary stop | not a fit | fine |
| 10 | Grip rail groove on the rail, across X | 0.30 mm per side | 0.3 mm | fine, at the minimum |
| 11 | Rail groove roof over the rail top | 1.10 mm | 0.6 mm under a 14.6 mm bridge | fine |
| 12 | Tail hook lip under the rail flank | catches after 1.15 mm of lift; the release needs 0.71 | both faces print badly (P-07, P-10) | watch: 0.44 mm of margin |
| 13 | Grip underside over the sled deck | 0.20 mm | fine once the grip stops seating on a tooth | P-02 |
| 14 | Grip channel on the centre rib, across X | 0.50 mm per side | 0.3 mm | fine |
| 15 | Channel roof over the rib top | 1.00 mm | 0.6 mm under a 31 mm bridge | fine |
| 16 | Tooth in rib notch, along the pull | 0.25 mm per face (2.0 mm tooth, 2.5 mm notch) | 0.35 mm, with a lead-in | P-06 |
| 17 | Tooth end to notch end, across X | 0.5 mm per end | fine | fine |
| 18 | Tooth 1 underside on the notch floor | **0.00 mm** | 0.5 mm, more if the tooth is bridged | P-02 |
| 19 | Tooth 2 underside over the notch floor | 1.00 mm | 0.5 mm | fine |
| 20 | Grip base between the channel lips | 1.27 mm per side | 0.3 mm | fine |
| 21 | Grip terminal face on the palm wall | 0 at the win stop, by design; both are plain vertical walls | not a fit | fine |

---

## P-01 Seam teeth will not drop together in PETG

- **Severity**: critical (fails to assemble).
- **Where**: both frame halves, seam tooth and socket. `build.py` lines 90 to 103 (`seam_teeth`), line 350
  (`sockets=seam_teeth(P['seam_fit_mm'])`), parameters at lines 59 to 63.
- **Evidence**:
  - Half B can move only **0.103 mm** in +X or -X before it overlaps half A, and the minimum gap between the
    halves is **0.000 mm** (`clearances`, first row).
  - The cause is how the socket is made. `seam_teeth(clear)` moves the tooth's corner points out by `clear`
    and also lengthens the tooth by `clear`, so the socket flank is not parallel to the tooth flank. Read off
    sections at Z = 10: tooth neck 53.00 to 63.00 against socket 52.82 to 63.18 (0.176 mm per side); tooth
    head 50.00 to 66.00 against socket 49.90 to 66.10 at the same Y (0.102 mm per side). Square to the flank
    that is 0.16 mm falling to 0.09 mm. The design note's "0.2 mm fit per face" is not what was built.
  - The two seam faces are the same plane (Y = 0). The tooth tip has 0.20 mm.
  - The tooth head corners are sharp 63.4 degree points, and the socket has matching sharp internal corners.
  - Every wall is vertical for 19 mm and both parts stand on the bed, so tooth, socket and both seam faces
    all carry the first-layer flare at the same end. The profile trims 0.075 mm (A1) or 0.15 mm (P1S, X1C).
- **Effect on a PETG prototype**: the tooth prints fatter, the socket prints tighter and its internal corners
  fill in, and the tooth's points blob. With 0.09 mm to spare the halves will not lower onto each other by
  hand. If the seam faces print 0.1 mm proud each, the halves sit 0.2 mm apart, which closes the flank gap by
  another 0.1 mm per side. Expect filing on four flanks and both faces before a first assembly, and a joint
  that then binds or rattles depending on how much came off.
- **Fix**:
  1. Make the socket a true offset of the tooth outline: 2D outline, `offset(0.30)` with round joins, then
     extrude. Clearance 0.30 mm square to every face, tip included.
  2. Round the tooth's four plan corners at 1.5 mm, before the offset, so the socket corners follow.
  3. Chamfer 0.6 mm at 45 degrees on the top and bottom edges of the tooth and of the socket, and 0.4 mm on
     the bottom edge of both seam faces. The bottom chamfers also take away the first-layer flare.
  4. Slice with first-layer compensation 0.15 mm on every machine.
  - Cost: the seam can open before the teeth bite by clearance divided by sin(26.6 degrees), so 0.67 mm
    instead of today's 0.21 mm. My reading is that the palms push the halves together in play, so this slack
    only shows when the device is carried; the mechanics review should confirm. To cut it to 0.42 mm, make
    the flanks 45 degrees (same 8 mm neck and 16 mm head over a 4 mm reach), which shortens the tooth.
  - Alternative that needs less clearance: draft the tooth and socket walls 2 degrees so the tooth is
    narrower at the top. The fit then tightens only over the last few millimetres of lowering, and 0.15 mm
    seated clearance is enough. Cost: only one half can be the one lowered.

## P-02 Grip index teeth print in mid-air, and tooth 1 has no clearance

- **Severity**: critical (fails to print as exported; fails to seat if printed on support).
- **Where**: both grips, the two teeth in the central channel. `build.py` lines 148 to 153 (`index_teeth`),
  lines 196 to 198 (`cartridge`), parameters at lines 49 to 51.
- **Evidence**:
  - The grip prints with its underside (assembly Z 11.2) on the bed. Tooth 1 starts at print Z 1.8 mm and
    tooth 2 at print Z 2.8 mm. Each is a 30 x 2 mm bar with a 0.5 mm gap to the channel wall at both ends, so
    it touches nothing until the channel roof at print Z 4.8. `measure_v18.json` lists both as `island`,
    60 mm2 each; tooth 1 is 15.5 mm from the nearest material below it.
  - Bambu Studio, supports off, on every run: "It seems object adjustable_crimp_a has floating regions."
    Picture: `slice_v18/previews/01_adjustable_crimp_a_a1_std_nosup_z2.0.png`.
  - Supports on: 3.71 cm3 of support per grip (28% on top of 16.6 g of part), plus 12.5 minutes. It fills the
    channel and both grooves from the bed and holds up the teeth, the 31 mm channel roof and the two
    14.6 mm groove roofs. Picture: `previews/03_adjustable_crimp_a_a1_std_sup_z2.0.png`.
  - Tooth 1's underside is at Z 13.0 and the notch floor is at Z 13.0. The grip can move 0.000 mm in -Z
    against the sled (`clearances`, grip rows). The grip underside is 0.2 mm above the deck, so tooth 1 is
    the only thing the grip sits on.
  - `model.json` print notes say the teeth "stand 2.5 and 1.25 mm proud on the cartridge underside and print
    as the first layers". They are 2.0 and 1.0 mm, and they hang from the roof (P-13).
- **Effect on a PETG prototype**: with supports off the teeth are extruded onto nothing and come out as
  string, so the grip has no index at all. With supports on, tooth 1's underside is a supported PETG face,
  0.2 to 0.4 mm low and rough, in a seat with zero clearance: the grip rides high and rocks on it, the hook
  play of 1.15 mm shrinks, and the teeth may not go fully home.
- **Fix**:
  1. Run each tooth the full channel width so both ends are fused into the channel walls: `box(-15.5, 15.5, ...)`
     instead of `box(-15, 15, ...)` (the notches are already 31 mm long). The teeth then print as bridges
     anchored at both ends, and gain end support in use.
  2. Give every tooth at least 0.5 mm over the notch floor, 0.8 mm if it is to bridge 31 mm unsupported.
     Either shorten tooth 1 from 2.0 to 1.5 mm (bearing area 90 to 75 mm2, about 13 MPa at the assumed
     1000 N), or raise the rib top and the channel roof together by 0.5 mm (rib 15.5, roof 16.5, grip roof
     2.8 to 2.3 mm thick), which keeps 2.0 mm of bearing.
  3. Let the grip seat on a face that prints clean: its bed face on the sled deck. Keep the 0.2 mm or close
     it; either way the tooth must not be what stops it.
  4. If the geometry stays as it is, the part needs support: normal support, on the build plate only, top
     gap 0.2 mm. Cost per grip: 4.7 g, 12.5 minutes, and three roofs to clean.
  5. Printing the grip on its side is the other way out. It always needs support, but fixes 1 to 3 still
     apply. See "Grips on their side" near the end.

## P-03 Channel lips are 5.1 mm flat overhangs; their support stands on the sled's running faces

- **Severity**: major (prints badly without support; sliding faces scarred with it).
- **Where**: both frame halves, the guide lips on both sides of the channel. `build.py` lines 110 to 112
  (`side` and `lip` boxes), parameters `channel_lower_width_mm`, `channel_upper_width_mm`,
  `guide_lip_bottom_z_mm` at lines 16 and 19.
- **Evidence**:
  - Each lip underside is flat at Z 9.9 and runs from X 41.27 to the wall at X 46.37: 5.1 mm of cantilever,
    110.3 mm long, 553.6 mm2, twice per half. `measure_v18.json`, `unsupported_by_layer`: reach 5.12 mm.
  - Supports off: no slicer warning, and the first lip layer is laid over air.
    Picture: `previews/06_compact_frame_a_a1_std_nosup_z10.0.png`.
  - Supports on: 1.63 cm3 per half. 1.50 cm3 of it stands on the channel floor between X 40.3 and 45.8, which
    is the strip the sled flange (X 40.8 to 45.9) slides on, and its top touches the lip underside, the
    face that captures the flange. Pictures: `previews/04_compact_frame_a_a1_std_sup_z7.0.png` and
    `previews/09_compact_frame_a_a1_std_sup_section.png`.
  - The other 0.13 cm3 stands on the bed 0.35 mm outside the seam face and runs up it to Z 9.8.
  - The slot under the lip is 4.9 mm tall and 5.1 mm deep, closed at the stop end, open to the channel.
- **Effect on a PETG prototype**: without support the lip's underside droops and curls for its first few
  layers. The flange has 0.5 mm over it, so a droop of that size jams the sled along 440 mm of slot that a
  file can barely reach. With support, PETG bonds to both faces: the floor strip and the lip underside come
  out scarred, the two faces the sled must slide between, and the seam face gets a scar as well.
- **Fix**: make the lip self-supporting and bevel the flange to match.
  - Lip underside at 45 degrees: from the wall at (X 46.37, Z 7.4) up to the lip tip at (X 41.27, Z 12.5).
    The tip keeps 3.5 mm of thickness under the Z 16 top.
  - Sled flange top parallel to it with 0.4 mm of clearance square to the face (0.57 mm vertical): 1.9 mm
    thick at its outer edge (X 45.87, Z 5.4 to 7.3), rising at 45 degrees to meet the deck top at X 42.2.
  - Cost: the flange loses a triangle of section (the notched rib still governs the sled); an uplift on the
    sled now pushes the channel walls apart with the same force; every sweep in `build.py` has to be rerun.
  - If the lips stay square, print with normal supports and budget an hour of cleaning per half. I would not
    do that in PETG.

## P-04 Seam bosses stand 0.37 mm inside the channel: the sled has 0.13 mm per side at the seam

- **Severity**: major (the sled is likely to drag or stick at the seam; needs a print to know).
- **Where**: both frame halves, seam bosses. `build.py` lines 136 to 139, parameter `seam_boss_x_mm=[46.0,70.0]`
  at line 59.
- **Evidence**:
  - Section of the frame at Z = 7: the channel wall is at X 46.369 everywhere except from Y -16 to +16, where
    it is at X 46.000 (`clearances`, last row). The boss starts at X 46.0, inside the channel's lower wall.
  - The sled flange is at X 45.869. Minimum gap sled to frame 0.131 mm; free travel in X 0.128 mm each way.
    With the boss length cut away the same measurement gives 0.50 mm.
  - It covers the whole flange height (Z 5.4 to 9.4). The sled is 110 mm long and travels at most 54.8 mm,
    so some part of the flange is beside the bosses in every position.
  - v18's own checks pass because they only test for overlap, and 0.13 mm is not overlap.
- **Effect on a PETG prototype**: the designed 1.0 mm of total side play is 0.26 mm for the 32 mm round the
  seam. A wall 0.1 mm fat on each side uses all of it. This is also where the two halves can sit 0.1 mm out
  of line, and where the sled has to pass to lock and unlock the frame.
- **Fix**: start the boss inside the wall: `seam_boss_x_mm=[47.0, 70.0]`. The wall runs from 46.37 to 57, so
  the boss still fuses to it. Cost: none.

## P-05 The parked sled clears the seam plane by 0.28 mm

- **Severity**: major (assembly and opening depend on it; needs a print to know).
- **Where**: sled length against channel length. `build.py` line 83 (`stop_inner_y_mm`), parameters
  `sled_length_mm=110.0` and `backup_stop_clearance_mm=0.5` at lines 17 and 18.
- **Evidence**: with the sled pushed against half A's backup stop (55.284 mm of travel), its other end is
  0.281 mm short of half B's floor as B is lowered past it (`clearances`, "sled parked" row). Nominal 0.287.
- **Effect on a PETG prototype**: three printed dimensions stack into that 0.28 mm: the sled's length, the
  stop face, and the seam face. Each can be 0.1 mm out, and the stop end of the channel is where lip support
  is hardest to clean (P-03). If the sled ends up 0.1 mm proud of the seam plane, the second half lands on it
  and cannot be lowered, or cannot be lifted off again.
- **Fix**: `backup_stop_clearance_mm` 0.5 to 1.0. The channel grows 0.5 mm per side and the parked sled
  clears the seam by 0.79 mm. Cost: none, the palm wall is the working stop.

## P-06 Tooth-in-notch clearance is 0.25 mm per face

- **Severity**: major (the grip may not drop into its notch; needs a print to know).
- **Where**: grip teeth and sled rib notches. `build.py` lines 161 to 164 (`index_notches`), parameters
  `index_tooth_width_mm=2.0`, `index_tooth_fit_mm=0.25` at line 50.
- **Evidence**: the grip moves 0.25 mm each way along the pull before a tooth meets a notch wall
  (`clearances`, grip rows). The notch is a 2.5 mm slot, 2.0 mm deep. The tooth's entering edge is its
  underside, which is either printed on support or bridged (P-02).
- **Effect on a PETG prototype**: a PETG slot closes 0.1 to 0.2 mm per face, and the tooth's lowest layers
  are its worst. The teeth are meant to fall in under the grip's own weight. With 0.05 to 0.15 mm left they
  will need pushing, or will sit on top of the rib, and then the pull is held by friction alone.
- **Fix**: notch 2.5 to 2.7 mm (0.35 mm per face) with a 0.3 mm 45 degree chamfer round its mouth. The
  chamfer is an upward face and prints clean. Cost: the wall between notches goes from 2.5 to 2.3 mm, and
  each setting has 0.7 mm of play instead of 0.5.

## P-07 Tail hook lips are 0.87 mm first-layer wedges

- **Severity**: major (the part that holds the grip down is the part the printer controls least).
- **Where**: both grips, the four undercut lips over the last 11 mm of the tail. `build.py` lines 142 to 146
  (`hook_female_profile`), line 194, parameter `hook_lip_drop_mm=0.55` at line 43.
- **Evidence** (`measure_v18.json`, `details`, grip sections):
  - The lip sticks out 1.05 mm at print Z 0.1, 0.78 mm at 0.3, 0.50 mm at 0.5, 0.23 mm at 0.7 and nothing at
    0.9. It is four layers, and the fourth is narrower than one 0.42 mm line.
  - It overlaps the rail head by 0.89 mm per side (rail half width 7.0, lip tip 6.11). The grip floats
    0.3 mm sideways, so one side can be down to 0.59 mm.
  - It is the grip's first layer, so first-layer compensation (0.075 or 0.15 mm) comes straight off it.
  - With supports on, 0.08 cm3 of support stands on all four lips.
- **Effect on a PETG prototype**: the hook that resists the tilting couple from the pull is three good
  layers, 0.6 mm, loaded so as to peel it off the grip. Its size will change with the plate, the first-layer
  squish and the slicer's compensation. It also sets when the hook catches (interface 12), so a blob on it
  can stop the grip tilting far enough to release.
- **Fix** (a proposal; the tilt checks in `build.py` must be rerun on it):
  - Rail flank at 45 degrees and higher: half width 4.5 at Z 11.2 to 7.0 at Z 13.7, then vertical to 15.5.
  - Lip face parallel, 1.15 mm below it. The lip root becomes 1.65 mm thick (8 layers) and overlaps the
    rail head by 1.35 mm.
  - Cost: the rail head's vertical side shrinks from 2.5 to 1.8 mm. This also fixes P-10.
  - Whatever the geometry, a grip printed flat wants support on the build plate only, so none lands on the
    lips. A grip printed on its side has no first-layer lips at all ("Grips on their side", near the end).

## P-08 Frame halves: warping and bed adhesion

- **Severity**: major (needs a test print; this is judgement, not measurement).
- **Where**: both frame halves as a whole. `build.py` lines 105 to 140 (`frame`).
- **Evidence**:
  - 234 mm across the thumb walls, 11.0 mm from the bed edge on both sides on all three machines.
  - First layer 17 768 mm2, 55% of the bounding rectangle. The thumb wall tips are the furthest points from
    the centre and have the least contact: their first layer is 8.05 mm wide, not 10 (P-09).
  - The mass is uneven: a solid palm block 114 x 21 x 33.8 mm at one end of a 5 mm floor.
  - The seam end is cut square: two sharp 90 degree plan corners at X +/-70, Y 0, and on half A the tooth.
  - The slicer's automatic brim added none (`slicer_added_brim_cm3` is 0 in every run).
- **Effect on a PETG prototype**: PETG holds a textured PEI plate well, so the body should stay down. The
  risk is 0.2 to 0.5 mm of lift at the four extremities. A lifted thumb tip is cosmetic. A lifted seam
  corner is not: the seam faces then lean, the vertical teeth lean with them, and the two floors do not sit
  flat on one table.
- **Fix**:
  1. Square the bottom edges of the thumb walls, braces and roots (P-09) to get the full 10 mm of contact.
  2. Add mouse ears at four corners per half: both thumb wall tips and both seam boss corners. Diameter
     12 mm, 0.2 mm thick. Bambu Studio's "brim ears" does this, or model them. Not a full brim: it would
     have to be trimmed off the seam face and the tooth.
  3. Keep 12 mm ears inside the bed by turning the half 20 degrees (margin 16.6 mm), or accept 5 mm.
  4. Textured PEI at the profile's 70 to 80 C, dry filament, no draught across an open A1.
  - Cost: eight ears to trim.

## P-09 Rounded bottom edges on the thumb walls, braces and roots

- **Severity**: minor (ragged lower edges; less bed contact where P-08 needs it).
- **Where**: both frame halves, thumb wall, diagonal brace and root block. `build.py` lines 127 to 131;
  `cadlib.py` lines 119 to 123 (`rounded_block` rounds every edge, the bottom ones included).
- **Evidence** (`details`, thumb wall sections):
  - Thumb wall, radius 1.5: 8.05 mm wide at Z 0.1, 8.78 at 0.3, 9.22 at 0.5, 10.0 from 1.5. The second layer
    overhangs the first by 0.36 mm, 86% of a line.
  - Brace and root, radius 2: first layer set in 1.41 mm per side, and the second layer steps out 0.45 mm,
    more than a whole 0.42 mm line.
  - 409 mm2 of faces within 30 degrees of horizontal sit between Z 0 and 0.3 on each half. The slicer puts
    no support there (supports-on run) and marks 0.057 cm3 as overhang wall.
- **Effect on a PETG prototype**: the second layer's outer wall on every brace is printed on air and sags
  onto the plate, leaving a rough fringe along the bottom of the hand-contact parts.
- **Fix**: keep the bottom edge square and round only the top and vertical edges: build each block from
  Z = -radius and trim at Z = 0. A 0.6 mm 45 degree chamfer also works. Cost: the thumb-contact check at
  `build.py` lines 299 to 312 expects the flat face to start 1.5 mm up and needs its numbers changed.

## P-10 Dovetail rail flanks are 36 degree overhangs

- **Severity**: minor.
- **Where**: sled, the four rails. `build.py` lines 166 to 167 (`male_rail_profile`).
- **Evidence**: the flank runs from half width 4.41 at Z 11.1 to 7.0 at Z 13.0: 36.3 degrees from horizontal,
  3 mm out over 2.2 mm up. 1 353 mm2 of sled surface is in the 30 to 45 degree band. The slicer's support
  threshold is 30 degrees, so it adds nothing.
- **Effect on a PETG prototype**: the flanks are the faces the hook lips catch on, and they are the roughest
  faces on the sled: each layer steps out 0.27 mm. They will droop about 0.1 to 0.2 mm, which takes margin
  from the 0.44 mm between hook catch and release (interface 12).
- **Fix**: 45 degrees or steeper. The P-07 profile does it.

## P-11 The tail recess undercuts the centre bridge

- **Severity**: minor.
- **Where**: sled. `build.py` lines 155 to 159 (`tail_recess`), parameter `tail_recess_y_mm=[2.0,46.0]` at
  line 45. The bridge is `box(..., -4, 4, 10.8, 18.8)` at line 178.
- **Evidence**: the recess starts at Y 2 but the bridge reaches Y 4, so it cuts a slot 2 mm deep and 0.8 mm
  tall under the bridge edge, eight places. `unsupported_by_layer`: eight overhangs at print Z 5.6, reach
  2.03 mm. With supports on the slicer puts 0.04 cm3 of support interface into those slots.
- **Effect on a PETG prototype**: unsupported, the bridge edge sags 2 mm into the slot, which is harmless.
  Supported, eight slivers of PETG are welded into a 0.8 mm slot and stay there.
- **Fix**: `tail_recess_y_mm=[4.0, 46.0]`. The tail never comes nearer the centre than Y 5. Cost: none.

## P-12 Slivers and features under two lines wide

- **Severity**: minor.
- **Where**: sled. Parameters `tail_recess_x_bands_mm=[[15.05,24.5],[33.5,40.7]]` at line 46 and
  `centreline_width_mm=0.7` at line 52; centre mark at `build.py` line 180.
- **Evidence** (`thin_features`):
  - A strip 0.073 mm wide, 44.4 mm long and 0.8 mm tall is left between the outer recess (to X 40.7) and the
    deck edge (X 40.77), four places. The slicer drops it: `previews/08_low_captured_sled_a1_std_nosup_z5.2.png`.
  - The inner recess starts at X 15.05, 0.05 mm from the rib face at X 15.0.
  - The raised centre mark is 0.7 mm wide and 0.3 mm proud: one line wide, one and a half layers high.
  - Nothing else on any part is under two lines (0.84 mm). Frames and grips have none.
- **Effect on a PETG prototype**: the model and the print differ at the deck edge, and the slicer may leave
  a wisp there. The centre mark prints as a single bead that can come out broken or stringy.
- **Fix**: run the outer recess through the deck edge (`[33.5, 41.0]`), start the inner one at the rib face
  (15.0), and make the mark 0.9 mm wide and 0.4 mm proud. Cost: none.

## P-13 Print notes and fit figures in v18 are stale or wrong

- **Severity**: minor (stale docs), but they would mislead whoever slices it.
- **Where**: `build.py` lines 554 to 560 (`print_notes`), line 542 (`status`), line 54 (`fastening`), lines
  572 to 575 (`clearances_mm`); `v18/DESIGN_DECISIONS.md` table; `v18/print/`.
- **Evidence**:
  - "The seam teeth are ... at 14 mm pitch, 6 mm wide ... and 10 mm ..., 0.25 mm clearance per face". Built:
    one tooth per side, 8 and 16 mm, 0.10 to 0.18 mm.
  - "The grip teeth stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers".
    Built: 2.0 and 1.0 mm, hanging from the roof 1.8 and 2.8 mm above the bed.
  - "Keep them, the rib notches, the grip teeth and the sliding surfaces free of supports" cannot be done
    with this geometry (P-02, P-03).
  - `status` says "integral snap latches at the seam"; notes mention "broad keys"; `fastening` mentions
    keys and screws. v18 has none of these.
  - `clearances_mm` is typed in, not measured: `guide_each_side` 0.5 (0.13 at the bosses),
    `cartridge_uplift_upper_bound` 0.61 (measured 1.15), `frame_half_play_upper_bound` 0.21.
  - `DESIGN_DECISIONS.md`: "0.2 mm fit per face" (0.10 to 0.18) and "Seam slack 0.3 mm" (0.21).
  - `v18/print/` still holds four STLs from v16 and v17 that are not v18 parts.
- **Fix**: in v19, write the notes from measured values, compute `clearances_mm` from the meshes
  (`measure_v18.py` does it), and export only the five parts.

---

## Orientation, part by part

| Part | As exported | Verdict |
|---|---|---|
| Frame halves | flat, underside on the bed | Right. The pull lies in the layers and the footprint is stable. The geometry is not yet made for it: lips (P-03), seam edges (P-01), bottom rounds (P-09). Standing a half on end would remove the lip overhang but puts the pull across the layers and the thumb walls in the air. |
| Sled | flat, underside on the bed | Right. Its bed face is the sliding face, which is the best face a print has. Rail flanks need 45 degrees (P-10). |
| Grips | flat, underside on the bed | The cleanest print once P-02 is fixed, but not the strongest. On its side is printable and is the better choice if the strength review's numbers hold: see below. Upside down is out: the base overhangs the crimp bar. |

### Grips on their side (the strength review's alternative)

The strength review (card "v18 PETG Strength Review", findings S-01 and S-03) wants the grips printed with
device X vertical, so the tooth roots, the leg roots and the tail hook all load along the layers. I sliced
v18's grip that way, unchanged, on the A1 (runs `a1_std_nosup_grip_on_side` and `a1_std_sup_grip_on_side`).

| | Flat (as exported) | On its side |
|---|---|---|
| Footprint and height | 80 x 52, 17.6 tall, 88 layers | 17.6 x 52, 80 tall, 400 layers |
| Slicer warning, supports off | floating regions | floating regions |
| Support, normal auto | 3.71 cm3, all but 0.08 on the bed | 5.71 cm3, of which 2.34 cm3 stands on the part |
| Time and material with support, A1 Standard | 1 h 01 m, 21.3 g | 1 h 47 m, 24.6 g |
| Brim | none added | the slicer adds one by itself |
| What the support touches | three roofs with 1.0 mm or more of clearance, and the tooth undersides | the side walls of the channel and of both rail grooves, which are the faces that guide the grip on its rails with 0.3 mm per side |
| Tail hook lips | layers 1 to 4 on the bed (P-07) | ordinary walls part-way up the print |

No print objection to on-side. What it needs from the design, from the print side:

1. The crimp bar widened from 78 to 80 mm so its end sits on the bed, as the strength review says. As
   built, the bar end hangs 1 mm above the bed and is part of the floating-regions warning.
2. The teeth run the full channel width (P-02, fix 1). On its side each tooth then starts on the lower
   channel wall instead of as a tab in mid-air.
3. Rail groove side clearance up from 0.30 to 0.50 mm per side, because support now stands on one guide
   face of each groove and its top scars the other.
4. A brim, and the 52 mm side along the A1's moving-bed axis (Y): the part is 80 mm tall on a 17.6 mm base.

Support cannot be designed out on its side: the groove and channel ceilings are 4.8 to 5.4 mm shelves and
the upper hook lip hangs from one of them. Flat, it can be (P-02). So the choice is support-free and weaker
across the layers, or supported and strong. That is for the builder to settle with the strength review.

## Suggested slicer settings for the prototype

- Generic PETG, dried. Textured PEI, 70 to 80 C as the profile sets. 0.2 mm layers.
- `0.20mm Strength` process (6 walls, 25% infill) for all five parts.
- First-layer (elephant foot) compensation 0.15 mm on every machine.
- Supports off for frames and sled once P-03 is fixed. Grips printed flat: off once P-02 is fixed, otherwise
  normal support on the build plate only. Grips printed on their side: normal support, everywhere.
- Brim ears at the four far corners of each frame half (P-08). No full brim.
- "Avoid crossing walls" on, to keep PETG strings out of the channel and the grooves.
- One part per plate. Frame halves centred, long side along X, or turned 20 degrees for more margin.

## Checked and fine

- All five parts fit a 256 x 256 mm bed in the exported orientation on the A1, P1S and X1C profiles. The
  frame halves have 11.0 mm each side in X and 58 mm or more in Y. Height 33.8 mm.
- The P1S and X1C front-left exclusion (18 x 28 mm) is clear by 30.5 mm. Both machines' purge lines are
  45 mm or more from every part. The A1's rear-right detection zone (from Y 224) is clear.
- Frames and sled slice with no warnings, supports on or off. All five print meshes are watertight single
  bodies (v18's own check, relied on, not repeated).
- No wall under two 0.42 mm lines on the frames or grips. The thinnest structural pieces are the grip's
  outer strips (3.7 mm) and the notch walls (2.5 mm).
- Grip roofs are true bridges anchored on both sides: 31 mm over the centre channel and 14.6 mm over each
  rail groove, with 1.0 and 1.1 mm of clearance under them. PETG can carry that sag.
- Sled in channel: 0.5 mm per side away from the bosses, 0.4 mm under and 0.5 mm over the flange.
- Grip on rails: 0.30 mm per side on the rails, 0.50 mm per side on the rib, 1.27 mm per side to the lips.
- Palm ramp, crest rounds and crimp bar are upward faces at 45 degrees or steeper. No support needed.
- The grip stands on four strips totalling 1 072 mm2, which is enough for PETG on textured PEI.
- Tooth 2 has 1.0 mm over the notch floor. Tooth ends have 0.5 mm.
- The slicer puts no support on the sled's rails or on any rounded bottom edge.

## Not checked

- Nothing was printed. Every effect described is a prediction.
- Whether lip or grip support can be removed cleanly in PETG.
- Tree supports, other support settings, and a rotated or brimmed plate in the slicer.
- The X1C on its own, and the Strength process with supports.
- The on-side grip with the crimp bar widened to 80 mm: only v18's unchanged grip was sliced that way.
- Strength of anything. That belongs to the mechanics review.
- The proposed fixes were not modelled or rerun through `build.py`.

## Files

| File | What it is |
|---|---|
| `measure_v18.py`, `measure_v18.json` | mesh measurements: overhangs, thin features, bed fit, clearances, details |
| `slice_v18/slice_v18.py` | slices the five parts; reads `v18/print/`, writes beside itself |
| `slice_v18/slice_summary.json` | footprint, margins, times, material, supports by region, for all six runs |
| `slice_v18/runs/<run>/<part>/` | the slicer's `result.json`, the parsed `summary.json`, and a one-line `cli.log` |
| `slice_v18/preview_layers.py`, `slice_v18/previews/` | nine layer pictures drawn from the G-code |

To rerun: `python measure_v18.py`, then `python slice_v18/slice_v18.py`, then
`python slice_v18/preview_layers.py`. The scripts find `v18/` by walking up from where they are, and never
write into it. Two notes for whoever reruns them: the Bambu Studio command line prints nothing and sometimes
hangs on exit after writing its output, so the script stops waiting 20 seconds after `result.json` appears;
and the machine's start G-code lives in separate template files that have to be merged into the flattened
profile (v17's script missed this, so v17's slices used a generic start sequence).
