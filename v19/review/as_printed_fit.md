# Crimp Battle v18: as-printed fit in PETG

Reviewer lens: as-printed fit simulation only (Bambu printer, 0.4 mm nozzle, 0.2 mm layers, PETG). Finding prefix F-.

## Summary

1. 3 critical, 6 major, 3 minor, 2 questions. As drawn, v18 will not go together or come apart from a typical PETG print.
2. F-01: the seam teeth are a press fit as printed (flank gap 0.095 mm in CAD, -0.105 nominal, -0.205 worst).
3. F-02: the seam bosses stand 0.369 mm into the channel and pinch the sled (0.130 mm per side in CAD, -0.070 nominal, -0.170 worst).
4. F-03: the grip teeth are not first layers. They start 1.8 and 2.8 mm above the bed in mid-air, and Bambu Studio warns of floating regions.
5. Not checked: no real print. Warp, shrink, seam blobs and the droop of unsupported overhangs are not in the model. Each measurement ran once. The v19 numbers are arithmetic on the measured gaps, not a second simulation.

## How to read the numbers

Everything is measured on v18's exported STLs (v18/print and v18/assembly), copied to a scratch folder. v18 was not touched. "build.py line N" means [C:/Users/rober/Documents/3D Designs/Crimp Battle/v18/cad/build.py](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py).

Each part is rebuilt in its print orientation as a stack of 0.2 mm layers, deviated, and put back in its assembled position. The runs:

| Run | What it is |
|---|---|
| cad | v18's assembly STLs untouched. The control: every interface clear, 0 mm3 on every path. |
| sliced | The layer stack exactly as Bambu Studio slices it. No printing error. |
| nominal | +0.10 mm per face in XY, a further +0.20 mm on layer 1, flat undersides over air 0.20 mm low. |
| worst | +0.15 mm per face, a further +0.30 mm on layers 1 and 2, undersides 0.40 mm low. |
| feet removed | nominal and worst again with no elephant foot. Shows what a chamfer alone buys. |

Clearance is in mm, measured by pushing one part along the face normal until it touches. Negative means interference: how far the part must back off to stop overlapping. Overlaps on paths are in mm3. Severity is judged on the nominal run; the worst run is what a poorly tuned print adds. The sources of the deviations are in a table near the end.

## Findings

### F-01 The seam teeth are a press fit as printed

- **Severity:** critical
- **Where:** frame halves A and B, seam teeth and sockets. build.py lines 62 to 63 (`seam_fit_mm=0.2`), 90 to 103 (`seam_teeth`), 350 to 352.
- **Evidence:**
  - CAD: the flank gap, measured square to the flank, is 0.095 mm at its tight end. Line 101 moves the corner points by `clear` instead of offsetting the outline, so the gap tapers from 0.157 mm at the seam to 0.091 mm at the tip (arithmetic on line 101). DESIGN_DECISIONS.md line 50 says 0.2 mm per face.
  - As printed, above the first layer: all four flanks -0.105 mm nominal, -0.205 worst.
  - The butt faces grow too (-0.199 / -0.299), so the halves stand off 0.2 / 0.3 mm. That pulls each dovetail out of its socket and closes the flanks by a further 0.447 mm per mm: -0.193 / -0.338.
  - First layer (tooth root and socket mouth both start on the bed): flank -0.496 nominal, off the probe's scale in the worst run. Butt faces -0.599 / -0.899.
  - Path: lowering B onto A, or A onto B, first touches 18.9 mm above seated, the moment the socket reaches the tooth top. Overlap at the seated position is 262.4 mm3 nominal and 509.2 worst. With the halves stood off as far as their butt faces allow it is still 163.0 / 267.2 mm3.
  - Feet removed: flanks still -0.105 / -0.205, overlap 83.3 / 155.5 mm3. Foot relief alone does not fix it.
  - A printer that grows only 0.05 mm per face is already line to line (0.095 - 0.10).
- **Effect on a PETG prototype:** the halves need force or filing to go together, and once together they will not lift apart by hand. This fails the goal that the design comes apart into two halves.
- **Fix:**
  - Build the socket as a true offset of the tooth outline: 0.45 mm square to the flanks, 0.8 mm at the tip. Calculated as printed: flank 0.16 nominal, 0.02 worst.
  - Chamfer 0.6 mm x 45 degrees on the bed edge of every seam face: tooth roots, socket mouths, and the butt faces of the floor, walls and bosses. Chamfer 1.0 mm x 45 degrees on the tooth tops as a lead-in.
  - Cost, seam slack: a typical print can be pulled open about 0.36 mm before the teeth bite (0.16 / sin 26.6 degrees) and shifted 0.18 mm sideways each way. A very accurate print reaches 1.0 mm. v18's CAD has 0.212 mm and 0.104 mm. In play both palms push the halves together (reasoning from the layout, not measured), so the slack shows when the frame is carried.
  - Option that halves the slack: a square-shouldered key instead of a taper. At 0.6 mm shoulder clearance the slack is 0.2 mm on a typical print and 0.6 mm on a perfect one (hand calculation), and the side fit no longer depends on how far the halves stand off.

### F-02 The seam bosses stand in the sled channel and pinch the sled

- **Severity:** critical
- **Where:** frame halves, inner face of the seam bosses. build.py line 59 (`seam_boss_x_mm=[46.0,70.0]`), lines 136 to 139. The channel wall is at 92.738 / 2 = 46.369 (lines 16 and 110).
- **Evidence:**
  - v18 STLs: the boss face is at x = 46.000 for |y| up to 16 (its corner radius runs to 17.15), z 5 to 19. The channel wall is at 46.369 everywhere else. The sled flange half-width is 45.869.
  - Side clearance at the boss: 0.130 mm per side in CAD, against 0.501 elsewhere. Line 572 records `guide_each_side=0.5`; that number is typed in, not measured.
  - As printed: -0.070 nominal, -0.170 worst. On the sled's first layer -0.268 / -0.470.
  - Path: sliding the sled into half A from the seam end overlaps from the moment it enters: 10.4 mm3 nominal (both sides, x 45.90 to 46.17, y -17.0 to 0.1, z 5.4 to 9.4), 33.7 worst. Park to park through the closed frame: 20.7 / 58.6 mm3, at every position, because the sled always lies across the seam.
  - Feet removed: still 9.06 / 22.5 mm3. It is the boss, not the foot.
  - The comment on lines 60 to 61 says the teeth stay clear of the channel. The boss that carries them does not.
- **Effect on a PETG prototype:** the sled is squeezed across its full 91.7 mm width over 34 mm of length, at every position of play. It will not slide freely, so the game does not work, and parking the sled to open the frame needs force.
- **Fix:** `seam_boss_x_mm=[47.0,70.0]` on line 59, or clip the boss with the channel. Calculated result: 0.5 mm per side in CAD, 0.30 nominal, 0.20 worst, the same as the rest of the wall. Cost: none. The removed millimetre is inside the side wall anyway (the wall runs 46.369 to 57) and the teeth are at x 50 to 66.

### F-03 The grip teeth start in mid-air, and tooth 1 has no clearance under it

- **Severity:** critical
- **Where:** both grips, index teeth. build.py line 153 (teeth run from z 13.0 and 14.0 up to the channel roof at 16.0), line 197 (channel x +/-15.5, open from z 10), line 50 (tooth half-width in x 15.0), line 557 (print note).
- **Evidence:**
  - Print STL: down-facing faces of 59.68 mm2 each at print z 1.8 (tooth 1) and 2.8 (tooth 2). The grip's bed face is at 0. The teeth are 0.5 mm clear of both channel walls, so nothing joins them to the part until the channel roof at print z 4.8.
  - Real slice (Bambu Studio, A1, 0.20 mm Standard, Generic PETG, all defaults): the slicer warns "It seems object adjustable_crimp_b.stl has floating regions. Please re-orient the object or enable support generation." The first tooth layers are "Overhang wall" with nothing under them. Supports are off by default.
  - Line 557 says the teeth "stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers". The mesh has neither: the heights are 2.0 and 1.0 (line 49) and the teeth hang inside the channel.
  - Tooth 1's underside and the notch floor are both at z 13.0 (lines 49 and 51): 0.001 mm in CAD. With a supported underside 0.2 / 0.4 mm low: -0.199 / -0.399. The grip then rests on tooth 1, not on the deck (underside to deck stays 0.201). Seated overlap 13.2 mm3 nominal, about 41 worst, at all four settings.
  - The same grip has 1487 mm2 of channel roof bridging 31 mm (print z 4.8) and 1518 mm2 of groove roof bridging 14.6 mm (print z 5.4).
- **Effect on a PETG prototype:** with the default profile the teeth are extruded into air and come out as strings or not at all, so the grip cannot hold a reach setting. With supports they print, with a rough underside 0.2 to 0.4 mm low, and the grip rides on tooth 1.
- **Fix:**
  - Give the teeth something to print on. Either widen them to the channel walls (line 50, `index_tooth_half_x_mm` 15.0 to 15.5) so each is a 31 mm bridge held at both ends, or print the grip with supports under the teeth and say so in the print notes. Allow 0.4 mm of sag under each tooth either way.
  - Notch floor 13.0 to 12.4 (line 51): tooth 1 gets 0.6 mm under it, 0.4 / 0.2 as printed.
  - Raise the sled deck top from 11.0 to 11.2 (lines 19 and 173) so the grip seats on the deck at the height CAD assumes.
  - Cost: none on retention. The bearing depth of each tooth is its height above the rib top, which does not change.

### F-04 A parked sled does not clear the seam plane as printed

- **Severity:** major (an interference in the worst run)
- **Where:** sled ends, backup stops, seam plane. build.py line 17 (`backup_stop_clearance_mm=0.5`), line 83, line 116, line 353. DESIGN_DECISIONS.md line 27.
- **Evidence:**
  - CAD: against the backup stop, the sled's inner end is 0.287 mm short of the seam plane (channel 110.287 per side, sled 110).
  - As printed the 0.287 is spent by growth on the stop and both sled ends, plus the foot on the sled's first layer at the stop. The inner end is 0.213 mm past the seam plane nominal (0.413 on the first layer), 0.463 / 0.763 worst. The other half's seam face is itself 0.10 / 0.15 past its plane.
  - Path, second half lowered at its CAD spacing: first contact 10.9 mm above seated, 143.1 mm3 nominal (x +/-44.9, y -0.30 to 0.42, z 5.4 to 10.4), 288.2 worst.
  - With the halves stood off by their own grown butt faces (0.60 / 0.90 mm): 2.07 mm3 nominal (first layer on first layer, 0.12 mm thick), 11.2 worst.
  - Feet removed, halves stood off 0.20 / 0.30: clear by 0.09 mm nominal, overlapping 0.02 mm (8.0 mm3) worst.
- **Effect on a PETG prototype:** closing or opening the frame depends on a 90 mm wide face passing with between -0.3 and +0.1 mm while the sled is held hard against the stop. Any blob on the sled end blocks it. The halves only separate vertically, so a sled that will not park clear locks the frame shut.
- **Fix:** `backup_stop_clearance_mm` 0.5 to 2.0 (line 17). The stop face then sits flush with the palm wall at y 111.787 (arithmetic from line 76), the most the frame allows without getting longer. Park clearance 1.787 mm in CAD; calculated as printed about 1.4 nominal and 1.2 worst once the sled's bottom edge is chamfered (F-08). Cost: none on retention or seam slack. With no grip fitted, the sled can overrun its win position by 2.0 mm instead of 0.5.

### F-05 Changing a reach setting: no collision-free tilt as printed

- **Severity:** major (a jam in the worst run)
- **Where:** grips on the sled: hook lips, rail heads, teeth over the rib. build.py line 43 (`hook_lip_drop_mm=0.55`, roof 16.6), lines 142 to 146, 167 (rail), 195 (plain slot), 400 to 407 (release angle and pivot).
- **Evidence:**
  - Free tilt angles half-way between settings, v18's pivot, 0.25 degree steps: 6.5 to 10.25 in CAD, 6.5 to 9.25 sliced, none in the nominal run, none in the worst run. A grid of pivot height (-0.6 to +1.0 mm) by angle (3 to 12 degrees) finds no free pose either.
  - At v18's 6.711 degrees, nominal, between settings: 4.6 mm3 in five pieces. Tooth 2's sagged underside is 0.15 mm into the rib top (2.84 mm3). The first layer of the plain-slot groove walls is 0.10 mm into both sides of both rail heads (x 21.9 to 22.0 and 36.0 to 36.1 each side, z 13.0 to 15.6). Flat, that first layer is below the rail head and clear; tilted, it rises to rail-head height.
  - Worst run: 32.9 mm3. Tooth 2 0.35 mm into the rib top, tooth 1 0.18 mm, groove walls 0.30 mm into the rail heads.
  - Sliding the grip on tilted from the palm end (hold 86 to 50, 0.25 mm steps): first contact at hold 85.0, worst 4.62 mm3 nominal, 32.9 worst.
  - Tilting up out of a setting at 6.711 degrees, identical at 50, 55, 60 and 65: 1.78 mm3 nominal (the four groove-wall contacts), 13.9 worst.
  - Hook lift before the lips catch: 1.151 mm CAD, 1.001 sliced, 0.801 nominal, 0.601 worst. Line 404 needs 0.706 at 6.711 degrees.
  - Feet removed: the nominal run frees between 7.75 and 8.75 degrees, which no longer contains 6.711 (2.84 mm3 there). The worst run still has no free angle (19.3 mm3).
  - The margin in CAD is thinner than line 401 intends. Tooth 2's rear edge is 9 mm from the pivot and needs atan(1.0 / 9) = 6.34 degrees. Line 401 works at the tooth centre (10 mm, 5.71 degrees) and adds 1 degree, so 6.711 has 0.37 degrees in hand. Each 0.1 mm of sag under tooth 2 costs about 0.63 degrees (hand calculation).
- **Effect on a PETG prototype:** on a typical print the grip scrapes over the rib and squeezes on the rails when it is moved. On a poor print it jams. The grips must come off before the frame opens (F-10), so a jammed grip also blocks disassembly.
- **Fix:**
  - Foot relief on the grip underside (F-08). On a typical print this alone reopens a window 1 degree wide.
  - Line 401: work out the release angle at the tooth's rear edge and add the sag. 8.6 degrees for 0.2 mm of sag, 9.8 degrees for 0.4 mm.
  - For a poor print as well, add 0.4 mm to the three gaps the tilt uses up. Hook lift 1.15 to 1.5 mm (line 43, `hook_lip_drop_mm` 0.55 to 0.90): calculated 1.35 nominal, 1.15 worst, against 1.02 needed at 9.8 degrees. Groove roof 16.6 to 17.0 and channel roof 16.0 to 16.4, because the tail end swings down 0.85 mm at 9.8 degrees (5 mm behind the pivot) and those two gaps print 0.2 to 0.5 mm smaller than drawn.
  - Cost, and this is the one that costs retention: more lip drop leaves less lip under the rail head. 0.89 mm per side in CAD now, 0.41 mm at 0.90 drop (arithmetic on lines 146 and 167), and the unloaded grip rocks 1.5 mm at the tail instead of 1.15. To keep the 0.89 mm, raise the rail head 0.35 mm instead; the groove roof then thins from 2.2 to about 1.5 mm.

### F-06 Teeth in the rib notches: 0.25 mm per face becomes 0.05, then -0.05

- **Severity:** major
- **Where:** grip teeth and sled rib notches. build.py line 50 (`index_tooth_fit_mm=0.25`), lines 161 to 164.
- **Evidence:** tooth face to notch wall, all four faces, both grips: 0.251 CAD, 0.251 sliced, 0.051 nominal, -0.049 worst. Feet make no difference here. In the worst run the tooth faces overlap the notch walls by 0.05 mm (y 23.85 to 23.90 and 26.10 to 26.15 at the 85 mm setting). The teeth print as islands (F-03), so their real width error is likely larger than a wall's; that part is a question, not measured.
- **Effect on a PETG prototype:** on a typical print the teeth only just enter the notches; a slightly over-extruded print needs force to seat. "Let it drop" does not happen.
- **Fix:** `index_tooth_fit_mm` 0.25 to 0.40 (line 50): calculated 0.20 nominal, 0.10 worst. Add a 0.4 mm x 45 degree chamfer on the notch top edges as a lead-in. Cost: grip end play of 0.20 mm each way as printed (v18's CAD already implies 0.25); the land between notches drops from 2.5 to 2.2 mm, which is a strength question for the rib.

### F-07 Grooves on the rails: 0.30 mm per side becomes 0.10, then 0.00

- **Severity:** major
- **Where:** grip groove walls and sled rail heads. build.py line 195 (slot x +/-7.3), line 146 (hook zone), line 167 (rail head +/-7.0).
- **Evidence:** groove wall to rail side, inner and outer, both rails, both grips: 0.301 CAD, 0.101 nominal, 0.001 worst. Channel wall to rib side: 0.501 CAD, 0.301 / 0.201 above the first layer, 0.101 / -0.099 on the first layer. In the worst run the grip first touches at hold 99 while sliding in flat (1.06 mm3, 0.1 mm thick, on the rib side).
- **Effect on a PETG prototype:** typical print: a close sliding fit on four faces up to 50 mm long, stiff on any rail waviness. Poor print: line to line; it will not slide.
- **Fix:** groove vertical walls from +/-7.3 to +/-7.45 (lines 146 and 195), leaving the lip points of line 146 where they are: calculated 0.25 nominal, 0.15 worst. Keep the channel at +/-15.5. Cost: the grip can shift 0.25 mm sideways each way as printed. No effect on retention, which is in Y (teeth) and Z (hook).

### F-08 No mating face that starts on the bed has elephant-foot relief

- **Severity:** major
- **Where:** frame halves (seam faces, tooth roots, socket mouths, bed at z 0); sled (bottom edge, z 5.4); grips (underside at z 11.2: outer edge including the stop face, groove mouths, channel mouth, hook lip edge). build.py lines 106, 138, 173, 190 and 194 to 197 put no chamfer on any of them.
- **Evidence** (first layer against its mating face, nominal / worst, with the value above the first layer in brackets):
  - seam butt faces -0.599 / -0.899 (-0.199 / -0.299): the feet alone hold the halves 0.4 / 0.6 mm further apart;
  - seam tooth flank -0.496 / off the scale (-0.105 / -0.205);
  - sled flange to channel wall, away from the boss: 0.101 / -0.099 (0.301 / 0.201). In the worst run the foot rubs the whole wall as the sled enters (x 45.85 to 46.32);
  - parked sled end past the seam plane 0.413 / 0.763 (0.213 / 0.463);
  - grip channel wall to rib side 0.101 / -0.099 (0.301 / 0.201);
  - grip groove walls against the rail heads when tilted: -0.10 / -0.30;
  - hook lift 0.801 / 0.601, against 1.001 / 0.801 with the feet removed;
  - grip face to palm wall: the first contact is the grip's bottom edge. Win travel at the 85 mm setting is 49.387 / 49.187 on the first layer and 49.587 / 49.487 above it, against 49.787 in CAD.
  - Bambu Studio's default profile already takes 0.075 mm (A1) or 0.15 mm (X1C) off layer 1. The 0.2 / 0.3 used here is what is left after that.
- **Effect on a PETG prototype:** every fit is 0.2 to 0.3 mm tighter over its first 0.2 to 0.4 mm than above it. Sliding parts drag on a knife edge and stop faces meet on a line.
- **Fix:** 0.6 mm x 45 degree chamfer (three layers) on every edge listed. On the hook lip, trim the knife edge back 0.3 mm instead (mouth half-width 6.11 to 6.41) so the hook is kept. Cost: 0.6 mm of a 19 mm seam face; 0.6 mm of the 4 mm flange side, which only guides; the hook lip keeps 0.59 mm under the rail head in CAD on its first layer (0.89 now), which the foot fills back in.

### F-09 The guide lip underside is a flat 5.1 mm overhang, off the layer grid

- **Severity:** major
- **Where:** frame halves, guide lips. build.py line 111 (lip box from z 9.9), line 19 (`guide_lip_bottom_z_mm=9.9`), line 16 (channel widths).
- **Evidence:**
  - Print STL: 1111 mm2 of flat down-facing area per half at z 9.9, 5.10 mm wide (46.369 - 41.2725), held by the side wall only, free edge towards the channel.
  - Real slice: the first lip layer spans z 10.0 to 10.2 (half a layer high) and is printed as "Overhang wall" and "Bridge". No supports by default, no slicer warning.
  - Clearance over the sled flange: 0.501 CAD, 0.601 sliced, 0.401 nominal, 0.201 worst. These assume the lip is supported or bridges cleanly.
  - Question, not modelled: how far a 5.1 mm unsupported PETG overhang droops. More than 0.6 mm and it sits on the flange.
- **Effect on a PETG prototype:** with supports the fit is fine, but the face the sled runs under is a support scar. Without them the lip edge curls down towards the flange and the sled may bind or not enter.
- **Fix:** put the underside at 10.0 (0.6 mm over the flange). Then either print with supports under the lips, or give the lip a 45 degree underside with a matching 45 degree bevel on the flange edge so it needs none. Cost: supports to clear from a slot 4.9 mm high and 5.1 mm deep along both sides of each half; or, for the 45 degree version, the sled wedges under the lips when lifted instead of meeting a flat face.

### F-10 model.json's assembly and opening instructions cannot be followed

- **Severity:** minor (documentation)
- **Where:** build.py lines 549 to 551, written to model.json as `adjustment_instructions` and `assembly_order`. They contradict the comment on lines 456 to 457 and DESIGN_DECISIONS.md line 35.
- **Evidence:** control on the untouched v18 meshes. Both grips at the 90 mm reach, sled pushed into half A until grip A meets the palm wall, half B lowered: 867.8 mm3 of overlap, first contact 28.5 mm above seated. Grip B reaches 2.21 mm past the seam plane and the bare sled end 0.213 mm, because the grip stops the sled 0.5 mm before the backup stop. Each shorter reach puts the grip 5 mm further over (grip face at hold + 7, sled end at 55).
- **Effect on a PETG prototype:** anyone following model.json cannot close the frame, or tries to lift a half off with the grips on.
- **Fix:** rewrite the two strings. Assembly: close the frame on the bare sled, then drop the grips in. Opening: grips off first. No geometry change.

### F-11 Documented fit numbers are not the mesh's

- **Severity:** minor (documentation)
- **Where:** DESIGN_DECISIONS.md lines 47 to 51, 85 and 89. build.py lines 461 to 467, 556 to 557, 572.
- **Evidence:**
  - Seam "0.2 mm fit per face": measured 0.095 mm at the tight end.
  - "Seam slack 0.3 mm": measured 0.212 mm, with 0.104 mm of sideways play each way. Lines 466 to 467 divide the fit by (8 - 4) / 6, but the tooth outline on line 101 is 8 mm long, not 6.
  - "Lift before the hook lips catch 1.2 mm": measured 1.151 (the scan on line 484 steps 0.1), and 1.001 once sliced.
  - `clearances_mm` on line 572 is typed in: `guide_each_side` 0.5 is 0.130 at the bosses; `cartridge_uplift_upper_bound` 0.61 is 1.151.
  - Print notes on lines 556 to 557 ("14 mm pitch, 6 mm wide ... 0.25 mm clearance per face", "teeth stand 2.5 and 1.25 mm proud ... print as the first layers") describe an earlier design.
- **Effect on a PETG prototype:** tolerance decisions get made on numbers the parts do not have.
- **Fix:** measure these from the exported meshes in build.py, as line 484 already does for the hook, and write the measured values. Delete the typed ones.

### F-12 Three heights are off the 0.2 mm layer grid, and one fin is too thin to print

- **Severity:** minor
- **Where:** sled rail top (line 40, z 15.5, print z 10.1); sled centre mark (line 180, top at print z 13.7); frame guide lip underside (9.9); sled deck edge beside the outer tail recess (line 46, band to 40.7 against a deck half-width of 40.7725).
- **Evidence (real slice):** the rail top prints at 10.2, so the groove roof clearance is 1.0 mm, not 1.1. The centre mark prints 0.4 mm tall, not 0.3. The lip underside starts at 10.0. The fin (0.0725 mm wide, 44 mm long, four places, 12.95 mm2 a layer over layers 5.0 to 5.6) has no extrusion at all. In the sliced run no interface goes negative.
- **Effect on a PETG prototype:** none on its own: 0.1 mm less over the rail top, 0.1 mm more over the sled flange. The hook lift's drop from 1.151 to 1.001 in the sliced run is a separate layer effect: its two 36 degree faces stair-step on the grid.
- **Fix:** rail top 15.4 or 15.6; mark 0.4 mm high; lip underside 10.0; widen the recess band to the deck edge (40.7 to 41). Cost: none.

### F-13 Question: the rail head underside is a 53.7 degree overhang, and the hook catches on it

- **Severity:** question
- **Where:** sled rails. build.py line 167: from (x +/-4, z 10.8) to (x +/-7, z 13.0), 3.0 mm out over 2.2 mm up.
- **Evidence:** geometry only: atan(3.0 / 2.2) = 53.7 degrees from vertical. The model leaves sloped overhangs alone, so any droop here is not in the numbers above. It would come straight off the hook lift in F-05.
- **Effect on a PETG prototype:** unknown. Each 0.1 mm of droop takes about 1 degree off the tilt available.
- **Fix:** make the underside 45 degrees (3.0 mm out over 3.0 mm up), or allow 0.2 mm for it in the hook budget.

### F-14 Question: warp and spool-to-spool shrink across the seam

- **Severity:** question
- **Where:** both frame halves. Seam teeth 116 mm apart (line 62, centres at +/-58).
- **Evidence:** none measured; the model has no warp or shrink. For scale: a 0.1 percent difference in shrink between the two halves is 0.12 mm across the tooth spacing, as much as v18's whole sideways allowance of 0.104 mm. Lifted corners on a half 114 mm wide would tilt the seam faces.
- **Effect on a PETG prototype:** unknown.
- **Fix:** print both halves from one spool in one session. The 0.45 mm flank clearance in F-01 leaves 0.18 mm each way for this.

## Clearance per interface, per face

Measured, in mm. Negative is interference. "Same" means the foot does not reach that face.

| Interface, face | CAD | Sliced | Nominal | Worst | Feet removed (nominal / worst) |
|---|---|---|---|---|---|
| **Seam** | | | | | |
| Butt faces, above the first layer | 0.001 | 0.001 | -0.199 | -0.299 | same |
| Butt faces, first layer | 0.001 | 0.001 | -0.599 | -0.899 | -0.199 / -0.299 |
| Tooth flanks (all four alike), above the first layer | 0.095 | 0.095 | -0.105 | -0.205 | same |
| Tooth flanks, first layer | 0.101 | 0.101 | -0.496 | off the scale | -0.099 / -0.199 |
| Tooth tips, above the first layer | 0.201 | 0.201 | 0.001 | -0.099 | same |
| Tooth tips, first layer | 0.201 | 0.201 | -0.399 | -0.699 | 0.001 / -0.099 |
| Halves stood off by their butt faces | 0 | 0 | 0.599 | 0.899 | 0.199 / 0.299 |
| Tooth flanks at that stand-off, above the first layer | 0.095 | 0.095 | -0.370 | -0.601 | -0.193 / -0.338 |
| Seam can open before the teeth bite | 0.212 | 0.212 | none | none | none |
| Sideways play, each way | 0.104 | 0.104 | none | none | none |
| **Sled in the channel** | | | | | |
| Flange side to wall at the seam boss, above the first layer | 0.130 | 0.130 | -0.070 | -0.170 | same |
| Flange side to wall at the seam boss, first layer | 0.130 | 0.130 | -0.268 | -0.470 | -0.070 / -0.170 |
| Flange side to wall away from the boss, above the first layer | 0.501 | 0.501 | 0.301 | 0.201 | same |
| Flange side to wall away from the boss, first layer | 0.501 | 0.501 | 0.101 | -0.099 | 0.301 / 0.201 |
| Deck side to guide lip face | 0.501 | 0.501 | 0.301 | 0.201 | same |
| Flange top to guide lip underside | 0.501 | 0.601 | 0.401 | 0.201 | same |
| Sled underside to channel floor | 0.401 | 0.401 | 0.401 | 0.401 | same |
| Travel to the backup stop | 55.287 | 55.287 | 54.887 | 54.687 | 55.087 / 54.987 |
| Parked sled end short of the seam plane, above the first layer | 0.287 | 0.287 | -0.213 | -0.463 | -0.013 / -0.163 |
| Parked sled end short of the seam plane, first layer | 0.287 | 0.287 | -0.413 | -0.763 | -0.013 / -0.163 |
| Other half's seam face past its own plane | 0 | 0 | 0.100 | 0.150 | same |
| **Grip on the sled** (grips A and B give the same numbers) | | | | | |
| Tooth 1 underside to notch floor | 0.001 | 0.001 | -0.199 | -0.399 | same |
| Tooth 2 underside to notch floor | 1.001 | 1.001 | 0.801 | 0.601 | same |
| Tooth faces to notch walls (four faces) | 0.251 | 0.251 | 0.051 | -0.049 | same |
| Grip underside to deck | 0.201 | 0.201 | 0.201 | 0.201 | same |
| Channel wall to rib side, above the first layer | 0.501 | 0.501 | 0.301 | 0.201 | same |
| Channel wall to rib side, first layer | 0.501 | 0.501 | 0.101 | -0.099 | 0.301 / 0.201 |
| Groove walls to rail sides (inner and outer) | 0.301 | 0.301 | 0.101 | 0.001 | same |
| Hook lip: lift before it catches (the 0.55 mm lip drop) | 1.151 | 1.001 | 0.801 | 0.601 | 1.001 / 0.801 |
| Groove roof to rail top | 1.101 | 1.001 | 0.801 | 0.601 | same |
| Channel roof to rib top | 1.001 | 1.001 | 0.801 | 0.601 | same |
| Tail to centre bridge at the 90 mm reach | 1.001 | 1.001 | 0.604 | 0.402 | 0.801 / 0.701 |
| Travel until the grip face meets the palm wall (85 mm reach), above the first layer | 49.787 | 49.787 | 49.587 | 49.487 | same |
| The same, first layer | 49.787 | 49.787 | 49.387 | 49.187 | 49.587 / 49.487 |
| Grip side to guide lip | 1.273 | 1.273 | 0.873 | 0.673 | 1.073 / 0.973 |
| Overlap when seated, any setting (mm3) | 0 | 0 | 13.2 | 40.7 to 41.9 | 13.2 / 38.0 |

## Assembly and disassembly paths

Worst overlap in mm3 along each path. Taking the halves apart is the same poses in reverse, so the same numbers apply to lifting a half off. Lowering A onto B gives the same numbers as B onto A.

Steps: frame 0.1 mm over the last 20 mm; sled 1 mm entering, 0.5 mm through the closed frame; grip 0.25 mm tilted and 0.5 mm flat; tilt angle 0.25 degrees.

| Step | CAD | Sliced | Nominal | Worst | Feet removed (nominal / worst) | Where, nominal run |
|---|---|---|---|---|---|---|
| Lower B onto A, halves at CAD spacing | 0 | 0 | 262.4 | 509.2 | 248.1 / 466.3 | all four tooth flanks and both butt faces, z 0 to 19. First contact 18.9 mm above seated; worst when seated. |
| The same, halves stood off by their butt faces | 0 | 0 | 163.0 | 267.2 | 83.3 / 155.5 | tooth flanks only, full height. |
| Lower B past the sled parked in A, CAD spacing | 0 | 0 | 143.1 | 288.2 | 50.0 / 136.0 | sled end on B's floor edge: x +/-44.9, y -0.30 to 0.42, z 5.4 to 10.4. First contact 10.9 mm above seated; worst 5.4 mm above. |
| The same, halves stood off | 0 | 0 | 2.07 | 11.2 | 0 / 7.99 | first layer of the sled end on first layer of B, 0.12 mm thick. |
| Slide the sled into half A from the seam end | 0 | 0 | 10.4 | 33.7 | 9.06 / 22.5 | both flange sides at the boss: x 45.90 to 46.17, y -17.0 to 0.1, z 5.4 to 9.4. From the moment the sled enters. |
| Slide the sled park to park, frame closed | 0 | 0 | 20.7 | 58.6 | 18.0 / 44.8 | both bosses, y -17 to 17. At every position. |
| Lower a grip in at the palm end | 0 | 0 | 0 | 0 | 0 / 0 | |
| Slide the grip in flat (hold 101 to 86) | 0 | 0 | 0 | 1.06 | 0 / 0 | worst run only: first layer of the channel wall on the rib side, from hold 99. |
| Slide it on tilted 6.711 degrees (hold 86 to 50) | 0 | 0 | 4.62 | 32.9 | 2.84 / 19.3 | tooth 2 underside on the rib top (0.15 mm) and groove-wall first layer on the rail heads (0.10 mm). First contact at hold 85. |
| Tilt up out of a setting to 6.711 degrees (50, 55, 60, 65 alike) | 0 | 0 | 1.78 | 13.9 | 0 / 0.36 | groove-wall first layer on the rail heads. |
| Slide tilted between settings (50 to 65) | 0 | 0 | 4.62 | 32.9 | 2.84 / 19.3 | 1.78 at the settings, 4.2 to 4.6 between them. |
| Free tilt angles between settings (degrees) | 6.5 to 10.25 | 6.5 to 9.25 | none | none | 7.75 to 8.75 / none | |

At rest in a setting the nominal grip overlaps the notch floor by 13.2 mm3. That is tooth 1 sitting on its own sag (F-03), not a path collision.

## What v19 needs, per interface

Rule measured above: two facing side walls lose 0.2 mm of their CAD gap on a typical print and 0.3 mm on a poor one. A face that starts on the bed loses a further 0.2 / 0.3 mm over its first one or two layers. An underside printed over air loses 0.2 / 0.4 mm. The seam flanks lose a further 0.447 mm for each mm the halves stand off. So a sliding fit needs 0.45 to 0.5 mm in CAD to be 0.25 to 0.3 mm on a typical print and still open on a poor one.

"As printed" below is calculated from that rule, nominal / worst. It was not simulated.

| Interface | v18 CAD | v19 CAD | As printed | Relief | Trade-off |
|---|---|---|---|---|---|
| Seam butt faces | 0 | 0 | stand off 0.2 / 0.3 | 0.6 x 45 on the bed edge | frame 0.2 to 0.3 mm longer; counted in the flank clearance |
| Seam tooth flanks | 0.095 to 0.157 | 0.45, true offset | 0.16 / 0.02 | 0.6 x 45 at tooth root and socket mouth; 1.0 x 45 lead-in on tooth tops | seam slack 0.36 mm and 0.18 mm sideways on a typical print (v18 CAD 0.21 and 0.10); up to 1.0 mm on a very accurate print |
| Seam tooth tips | 0.2 | 0.8 | 0.8 / 0.8 | none | none; the tips carry nothing |
| Seam boss face | 0.369 inside the channel | at x 47.0, outside it | flange 0.30 / 0.20 | none | none |
| Sled flange side to channel wall | 0.5 | 0.5 | 0.30 / 0.20 | 0.6 x 45 round the sled's bottom edge | none |
| Sled deck side to guide lip face | 0.5 | 0.5 | 0.30 / 0.20 | none | none |
| Flange top to guide lip underside | 0.5 (prints 0.6) | 0.6, underside at 10.0 | 0.40 / 0.20 with a supported lip | supports, or a 45 degree lip | see F-09 |
| Sled underside to floor | 0.4 | 0.4 | 0.4 | none | none |
| Park clearance | 0.287 | 1.787 | 1.4 / 1.2 | sled bottom-edge chamfer | sled overruns 2.0 mm with no grip fitted |
| Tooth faces to notch walls | 0.25 | 0.40 | 0.20 / 0.10 | 0.4 x 45 on notch top edges | end play 0.20 mm each way; land between notches 2.2 mm (2.5 now) |
| Tooth underside to notch floor | 0 (tooth 1) | 0.6 | 0.40 / 0.20 | none | none |
| Grip underside to deck | 0.2 | 0, grip seats on the deck | 0 | 0.6 x 45 round the underside | grip slides on the deck, not on tooth 1 |
| Groove walls to rail sides | 0.30 | 0.45 | 0.25 / 0.15 | 0.6 x 45 on the groove mouths | side play 0.25 mm each way; no retention effect |
| Channel wall to rib side | 0.5 | 0.5 | 0.30 / 0.20 | 0.6 x 45 on the channel mouth | none |
| Hook lift before the lips catch | 1.15 | 1.15 for a typical print; 1.5 to cover a poor one | 1.0 / 0.8, or 1.35 / 1.15 | trim the lip's knife edge 0.3 mm | retention: lip under the rail head 0.89 to 0.41 mm, or raise the rail head 0.35 mm and thin the groove roof |
| Groove roof to rail top, channel roof to rib top | 1.10, 1.00 | keep for a typical print; 1.5 and 1.4 to cover a poor one | 0.8 / 0.6, or about 1.2 / 1.0 | rail top on the layer grid | groove roof 2.2 to 1.8 mm thick |
| Release angle (line 401) | 6.711 | 8.6 for 0.2 mm of sag; 9.8 for 0.4 | measured window with feet removed: 7.75 to 8.75 | none | front of the grip lifts further |
| Grip face to palm wall | contact | contact | win travel 0.2 / 0.3 shorter | 0.6 x 45 on the bottom edge of the stop face | none; both players lose the same |
| Tail to centre bridge, 90 mm reach | 1.0 | 1.0 | 0.8 / 0.7 | the underside chamfer | none |

## Deviations used, and where each comes from

| Deviation | Nominal | Worst | Source or reasoning |
|---|---|---|---|
| XY growth per face: outer faces grow, holes and slots shrink | +0.10 mm | +0.15 mm | The brief gives about +0.1. Bambu Studio's default profile has XY hole and contour compensation at 0 (read from the installed presets), so nothing takes it back. 0.15 stands for an untuned flow ratio or damp PETG. |
| Elephant foot | +0.20 mm on layer 1 | +0.30 mm on layers 1 and 2 | The brief gives +0.2 to +0.3 over the first 0.2 to 0.4 mm. Taken as what is left after the slicer's own compensation: 0.075 mm (A1) or 0.15 mm (X1C), layer 1 only, confirmed in the G-code. The Generic PETG preset runs the plate at 70 to 80 C, at or above the 70 C softening point it lists, so the first layers stay soft. |
| Z quantisation | 0.2 mm layers | the same | Read back from a real slice of these STLs: a layer prints what exists just below its mid-plane. A top face on a mid-plane prints 0.1 mm high; an underside on a mid-plane starts 0.1 mm high. Measured: sled rail top 10.1 to 10.2, centre mark 13.7 to 13.8, guide lip underside 9.9 to 10.0. |
| Thin features | under 0.65 mm wide: not printed | the same | Classic wall generator with thin-wall detection off: 0.42 + 0.6 x 0.377. Confirmed: the 0.0725 mm deck fin has no extrusion. |
| Flat undersides over air (wider than 1.2 mm) | 0.20 mm low | 0.40 mm low | Support top Z distance is 0.2 mm in the preset; PETG bridges droop. Assumes the face is supported or bridges. An unsupported cantilever is not modelled. |

Slicer facts used: Bambu Studio 02.08.02.61, preset bundle 02.08.00.05, "0.20mm Standard" with "Generic PETG". Outer wall 0.42 mm, first-layer line 0.5 mm, supports off by default, PETG flow ratio 0.95.

## Scripts and data

In the folder beside this file, which is [C:/Users/rober/Documents/3D Designs/Crimp Battle/v19/review/as_printed_fit](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v19/review/as_printed_fit) once this review is merged. They need Python with manifold3d, trimesh and numpy; `slice_probe.py` also needs Bambu Studio installed. Each takes the v18 folder as its first argument.

| File | What it does |
|---|---|
| `asprinted.py` | Builds the as-printed solids from v18's print STLs. |
| `fitlib.py` | Crop, overlap and clearance-probe helpers. |
| `interface_checks.py` | Clearance per interface, per face. Writes `interface_results.json`. |
| `path_checks.py` | The assembly, disassembly and grip paths. Writes `path_results.json`. |
| `slice_probe.py`, `slice_probe_read.py`, `slice_probe_fin.py` | The real Bambu Studio slice and what was read from its G-code. |
| `read_bambu_defaults.py` | Prints the preset values quoted above. |
| `inspect_meshes.py`, `check_boss.py` | Direct looks at the v18 STLs: face heights, and the boss face against the channel wall. |

## Not checked

No part was printed. Warp, shrink, seam blobs, stringing, first-layer squish in Z and the droop of unsupported overhangs are not in the model. Each measurement was run once. The v19 clearances are calculated, not simulated.

## Checked and fine

- CAD control: every interface is clear and every path gives 0 mm3, so the tooling reproduces v18's own result.
- Sliced run: layer quantisation alone makes no interface negative.
- The print STLs are pure translations of the assembly STLs for all five parts (bounds and volume match).
- Sled underside to floor: 0.401 mm in every run.
- Sled deck side to guide lip face, and flange side away from the bosses above the first layer: 0.30 nominal, 0.20 worst.
- Lowering a grip in at the palm end: clear in every run. Sliding it in flat: clear in the nominal run.
- Grip side to guide lip: 0.87 nominal, 0.67 worst. Tail to centre bridge at the 90 mm reach: 0.60 / 0.40.
- The grip face still meets the palm wall 0.5 mm before the sled meets the backup stop, nominal and worst.
- Grips A and B give identical numbers, and lowering A onto B matches B onto A.
