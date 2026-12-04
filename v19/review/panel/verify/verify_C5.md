# verify_C5: consequence check of K-22, K-24, K-25 and K-05

## The deviation model behind K-22, K-24 and K-25 (tested first)

Variables used in every section, in mm: **g** = how far a wall prints outside its CAD face, per face;
**e** = first-layer flare per face that is left after the slicer's compensation; **s** = how far an underside
printed over air or on support ends up below its drawn height; **d** = droop of a sloped overhang.

| Term | F's value, nominal / worst | Where F got it | What the installed presets and the project's notes say | Value the evidence supports |
|---|---|---|---|---|
| g | 0.10 / 0.15 | "The brief gives about +0.1" (deviations table of `as_printed_fit.md`). An assumption, not a print. | Presets, read by `verify_C5.py` part 1 (Bambu Studio bundle 02.08.00.05; A1 and X1C/P1S, Standard and Strength alike): `xy_hole_compensation` 0, `xy_contour_compensation` 0, `filament_shrink` 100%, Generic PETG flow ratio 0.95, classic walls, inner wall before outer. The slicer puts the outer bead's edge on the CAD outline and takes nothing back. Project notes (`v04\research\digest\manufacturing.md` lines 47 and 48, `v04\research\grok\manufacturing.md` lines 61 to 67; web sources, not prints of this design): dovetails on an X1C are hand-removable at 0.07 to 0.10 per side and slide freely at 0.2 (material not stated); PETG wants 0.05 to 0.1 more than PLA; faces over 50 mm want 0.05 more; one shop allows 0.15 per face for a running fit; the fit changes with wall count (2 against 6). | 0.05 to 0.10 on a decent PETG print, 0.15 on a poor one. F's pair is the upper half of that band, which is fair for a fit because a fit meets the high spots. |
| e | 0.20 on layer 1 / 0.30 on layers 1 and 2, "taken as what is left after the slicer's own compensation" | The brief's +0.2 to +0.3 for a first layer, relabelled as a residual. An assumption. | Presets: `elefant_foot_compensation` 0.075 (A1) and 0.15 (P1S, X1C), layer 1 only; first-layer line 0.5 x 0.2; the start G-code lowers the nozzle 0.02 (A1) or 0.04 (P1S, X1C) on textured PEI "as the nozzle was touching topmost of the texture when homing", so it corrects for the texture and adds no squash; plate 80 C (A1) or 70 C (P1S, X1C) against the preset's own softening figure of 70 C. F's residual therefore means a raw flare of 0.275 (A1) or 0.35 (P1S, X1C) nominal and 0.375 or 0.45 worst: 2.3 to 5 times what the vendor compensates and above the print review's 0.1 to 0.2. Volume balance (calculated, crude: the surplus of two neighbouring 0.5 mm lines ends up at the free edge): the vendor's 0.075 and 0.15 match a first layer 0.015 and 0.028 too low; F's nominal needs it 0.046 (A1) or 0.055 (X1C) too low, a 0.2 mm layer squashed to about 0.15; each further 0.01 of squash adds about 0.06 of flare. | 0 to 0.05 on a P1S or X1C (bound 0.10) and 0.03 to 0.13 on an A1 (bound 0.15), layer 1 only: the print review's raw 0.1 to 0.2 less the 0.15 or 0.075 the profile takes off (on a P1S or X1C a first layer cut back by up to 0.05 is as likely, and harmless). Bands, not measurements: nothing was printed. |
| s | 0.20 / 0.40 | `support_top_z_distance` 0.2 in the preset; "PETG bridges droop". | Preset confirmed: 0.2, supports off by default. | Accepted. K-22 turns on this term more than on e. |
| Layer steps on sloped faces | square slabs | The model's construction. | On the hook's two 36.3 degree faces (lip face and rail flank, `build.py:146` and `build.py:167`) every slab corner stands half a layer, 0.1, outside the drawn face; a real bead is round there (calculated: about 0.05). This is why F's hook lift moves only in steps of 0.2: 1.001, 0.801, 0.601. Reproduced by hand in `verify_C5.py` (`slab_hook_lift`): the steps fall where 2g + e passes 0.2045, 0.477 and 0.75. | Use a continuous lift: 1.151 - (0.05 to 0.10) - 0.733 (2g + e) - d. |
| d | not modelled (F-13 says so) | - | The rail flank the hook catches on steps out 0.27 per layer under a 0.42 line, 65 percent of the line over air. P-10 expects 0.1 to 0.2. | 0.05 to 0.15 (judgement). Leaving it out flatters the hook. |

Verdict on the model: fair on walls; 0.1 to 0.2 mm too pessimistic on the first layer for these machines'
default profiles; optimistic on the one sloped overhang that matters; and its hook-lift results are quantised in
0.2 mm steps. So K-24 stands as computed, K-25 shrinks, and K-22 has to be re-derived without the steps.

## K-22 Changing a reach setting

**Effect claimed.** As printed no tilt angle lets the teeth clear the rib before the hook lips catch, and the
groove mouths squeeze the rail heads: a typical print scrapes, a poor print jams, and a jammed grip blocks
opening the frame (F-05, major).

**Test.**

1. What decides it (calculated from `build.py:400` to `build.py:407`: hook front 6.0 mm and tooth 2's rear edge
   9.0 mm ahead of the pivot; lip tip 4.3 mm, tooth 2's underside 1.5 mm and rib top 0.5 mm below it):
   - the teeth clear the rib from the angle where 9 sin(a) - (1.5 + s) cos(a) = -0.5: 6.32 degrees at s = 0,
     6.95 at 0.1, 7.57 at 0.2, 8.19 at 0.3, 8.80 at 0.4;
   - the hook lift used at angle a is 6 sin(a) + 4.3 (1 - cos(a));
   - so a free tilt exists only if the hook lift as printed, H, is at least **0.69 + 0.70 s**: 0.687, 0.757,
     0.828, 0.898, 0.969 mm. In CAD H = 1.151 and s = 0, so 0.46 mm is in hand.
   - "Lift the front of the grip until it stops" (`build.py:546`) takes the grip to the hook stop, so the test is
     whether a window exists, not whether 6.711 is inside it.
   - A hand does not hold v18's pivot. The tail swings down until the channel roof (`index_channel_roof_z_mm`
     16.0, tail end 5 mm behind the pivot) sits on the rib top, and that roof gap, R, adds to the tilt: R is
     1.001 in CAD, and the roof is itself a flat underside that sags. At that stop sin(a) = (H + R) / 11 and
     tooth 2 has risen H + 3 sin(a) = 1.27 H + 0.27 R against 1.04 + s needed (calculated, second-order terms
     included). With R = 1.001 - s that is H >= 0.60 + 1.00 s: 0.60, 0.70, 0.80, 0.90, 1.00 mm. It stays within
     0.1 mm of the fixed-pivot rule and crosses it at s = 0.3, so a free pivot does not rescue the fit. It is
     consistent with the pivot-free column of the table below (R measured there: 0.801, and 0.901 in the last
     row): the rows with H = 1.001 pass by 0.25 mm, the last row by 0.12, and the three "no" rows are under
     0.01 mm short by this rule, closer than the sweep's 0.2 mm by 0.5 degree grid can resolve.
   The fixed-pivot rule reproduces every published run to within about 0.3 degrees: CAD 6.5 to 10.25
   (calculated 6.32 to 10.38), sliced 6.5 to 9.25 (6.32 to 9.08), feet removed nominal 7.75 to 8.75 (7.57 to
   9.08), nominal and worst none (0.83 needed against 0.801, 0.97 against 0.601).
2. F's "none" in the nominal run is the 0.2 mm step, not a jam. Measured (`verify_C5.py` part 3: F's model
   unchanged, sled and grip B, grip half-way between settings at hold 57.5, 0.25 degree steps, s = 0.20 unless
   stated):

   | g | e | 2g + e | Hook lift | Free tilt, v18 pivot | Any free pose with the pivot height free | What closes it |
   |---|---|---|---|---|---|---|
   | 0.10 | 0 | 0.20 | 1.001 | 7.75 to 8.75 | yes | (the anchor: F's feet-removed nominal run) |
   | 0.10 | 0.05 | 0.25 | 0.801 | none | no | hook lip tip on the rail flank, 0.002 mm3 at 7.75 degrees |
   | 0.10 | 0.10 | 0.30 | 0.801 | none | no | the same, 0.006 mm3 |
   | 0.05 | 0 | 0.10 | 1.001 | 7.75 to 9.0 | yes | |
   | 0.05 | 0.05 | 0.15 | 1.001 | 7.75 to 9.0 | yes | |
   | 0.05 | 0.10 | 0.20 | 1.001 | 7.75 to 9.0 | yes | |
   | 0.05 | 0.15 | 0.25 | 0.801 | none | no | hook lip tip, 0.002 mm3 |
   | 0.10 | 0.05, s = 0.10 | 0.25 | 0.801 | 7.25 to 7.5 | yes | |

   The window shuts the moment 2g + e passes 0.2045, on a contact of 0.002 to 0.02 mm3; F's feet-removed run
   sat 0.0045 below that step. With H = 0.801 and s = 0.2 the hook stops the grip at 7.33 degrees and tooth 2 is
   0.04 mm short of clearing (calculated). No groove wall touched a rail head anywhere in this grid.
3. Continuous budget (calculated): H = 1.151 - 0.10 (layer steps, upper figure) - 0.733 (2g + e) - d.

   | Case | g | e | d | H | Window closes at s of |
   |---|---|---|---|---|---|
   | good print | 0.05 | 0 | 0.05 | 0.93 | 0.34 |
   | typical, P1S / X1C (e at the top of its band) | 0.075 | 0.05 | 0.10 | 0.80 | 0.17 |
   | typical, A1 (e in the upper half of its band) | 0.075 | 0.10 | 0.10 | 0.77 | 0.11 |
   | pessimistic A1 (g and d at the top of their bands, e at its bound) | 0.10 | 0.15 | 0.15 | 0.64 | no window at any s |
   | F nominal, no droop | 0.10 | 0.20 | 0 | 0.76 | 0.10 |

   The teeth start in mid-air and need support (F-03, P-02), so s is 0.1 to 0.3 on a decent print and 0.4 on a
   rough one. How far tooth 2 is short of clearing at the hook stop is 1.4 x (0.69 + 0.70 s - H) (calculated,
   fixed pivot; with the pivot free 0.04 to 0.09 mm less at s 0.1 to 0.2 and the same at s 0.4):

   | Print | H | s = 0.1 | s = 0.2 | s = 0.4 |
   |---|---|---|---|---|
   | typical | 0.77 to 0.80 | clears by 0.02 to 0.06 | 0.04 to 0.08 short | 0.24 to 0.28 short |
   | pessimistic A1 | 0.64 | 0.16 short | 0.26 short | 0.46 short |
   | poor (g 0.15, e 0.15, d 0.20) | 0.52 | 0.33 short | 0.43 short | 0.63 short |

   Read as (judgement, no force calculated): under 0.1 mm a scrape, 0.15 to 0.3 mm has to be forced, about
   0.45 mm or more a jam, that is **H <= 0.37 + 0.70 s** (0.65 or less at s = 0.4, 0.51 or less at s = 0.2). A
   typical print just clears or scrapes, and has to be forced if its tooth undersides are 0.4 mm low. A jam
   needs a print that is poor on both counts, for example the pessimistic A1 case with undersides 0.4 mm low,
   with or without F's foot.
4. Rail-head squeeze, tilted: gap = 0.301 - 2g - e. Clear by 0.05 to 0.10 in the two typical cases of step 3;
   it touches only in the pessimistic A1 case (g 0.10 with e from 0.10 up to its bound of 0.15: 0 to -0.05).
   F's -0.10 needs e = 0.20.
5. Load path: nothing here is loaded in play. It matters because the teeth have to ride over the rib to reach
   any setting and to come off (`build.py:441` to `build.py:449`), and the grips must be off before a half is
   lifted (`build.py:456` to `build.py:457`).

**Threshold.** A free tilt exists only while H >= 0.69 + 0.70 s (0.83 mm at 0.2 mm of sag, 0.97 mm at 0.4 mm),
and the rail heads stay clear only while 2g + e < 0.30. With the pivot free the rule is 1.27 H + 0.27 R >=
1.04 + s (H >= 0.80 at s = 0.2 if the roof sags as much). A jam, as opposed to a scrape, from H <= 0.37 +
0.70 s (judgement). Expected H is 0.80 (0.64 to 0.93).

**Verdict: confirmed. Severity supported: major** (it becomes a failure to assemble and to come apart only
when H <= 0.37 + 0.70 s, for example the pessimistic A1 case with tooth undersides 0.4 mm low). F's foot is
too large and its "none" is a step artefact, but the
flank droop it left out and the sag under the supported teeth put a typical print on the boundary anyway.
C-09's "no effect" rests on CAD's 0.46 mm, of which printing takes 0.35 to 0.5. Kind of fix: about 0.4 mm more
hook lift than 0.69 + 0.70 s asks for, or teeth that need less lift, with undersides that are not support faces.

**Not checked.** No print: d and s are bands. The free-pivot rule is a hand calculation, compared only with the
sweep's coarse pivot-height grid (0.2 mm by 0.5 degrees). Holds other than 57.5, grip A, and the hand force
that pushes through 0.05 to 0.1 mm of interference.

## K-24 Grip grooves on the sled rails

**Effect claimed.** Groove wall to rail side is 0.301 in CAD, 0.101 on a typical print (a stiff sliding fit on
four faces up to 50 mm long) and 0.001 on a poor one (will not slide) (F-07, major). Counter-view: 0.30 is
"fine, at the minimum" (print review).

**Test.**

- Seated or sliding flat, the rail head (Z 13.0 to 15.5) faces the groove wall 1.8 to 4.3 mm above the grip's
  bed face, so the first layer plays no part: gap = 0.301 - 2g. F's 0.101 and 0.001 are g = 0.10 and 0.15
  exactly, the one term of the model that the evidence supports as given. (Tilted it is 0.301 - 2g - e: K-22.)
- Across the band: 0.20 left at g 0.05, 0.15 at 0.075, 0.10 at 0.10, 0 at 0.15 (calculated; row 1 and row 4 of
  the K-22 table measure 0.101 and 0.201 on F's model).
- The project's notes put a freely sliding X1C dovetail at 0.2 per side in CAD, add 0.05 for faces over 50 mm
  and 0.05 to 0.1 for PETG: 0.30 to 0.35 for this fit. v18's 0.30 is at the bottom of that. "Fine, at the
  minimum" and "a close sliding fit" describe the same number; the reviews differ on the adjective only.
- Two things push a PETG print to the tight end, neither in F's model: the grip prints as four separate strips
  for its first 24 to 27 layers (the roofs join them at print Z 4.8 and 5.4), so every one of those layers
  travels across both grooves and the channel, and PETG leaves strings and zits on exactly these walls; and the
  6-wall Strength process the print review recommends changes the fit against 2 walls.
- Consequence if tight: only when a setting is changed or a grip is fitted or removed. Under load the sideways
  fit carries nothing (the teeth hold in Y, the hook in Z). At g = 0.15 the grip cannot be pushed on by hand, and
  the grips must come off before the frame opens; a file on the rail sides cures it.
- Rail and groove spacing is 58 mm: a 0.1 percent shrink difference between sled and grip costs 0.03 mm per
  side (calculated). Small.

**Threshold.** As-printed gap per side = 0.301 - 2g: snug at g = 0.10 (0.10 left), line to line at g = 0.15.
**Clearance a flat-printed grip needs in CAD to slide by hand: 0.40 mm per side** (walls at +/-7.40 in
`build.py:146` and `build.py:195`): 0.20 to 0.30 left at g 0.05 to 0.10 and 0.10 left at 0.15. If the groove
mouths get no relief, 0.45, because the tilted first layer loses e as well (0.45 - 0.20 - 0.15 = 0.10 in the
pessimistic A1 case of K-22: g 0.10, e 0.15).

**Verdict: confirmed. Severity supported: major**, as a question for the first print rather than a certain
failure: a decent print slides snugly, a damp-filament or over-extruded one does not slide. Cost of the wider
groove: 0.2 to 0.3 mm of sideways float as printed, which comes off the hook lip's overlap on one side (K-14).

**Not checked.** No print; g is a band from the project's notes, not measured on these machines. Strings in the
grooves were not sliced or counted. The Strength process was not sliced.

## K-25 No elephant-foot relief on bed-side mating edges

**Effect claimed.** With default compensation the first layer still stands 0.2 to 0.3 mm proud on every bed-side
mating edge: the halves are held 0.4 to 0.6 mm apart, the sled flange and the grip drag on a knife edge, the
hook lift loses 0.2 mm, stop faces meet on a line (F-08, major).

**Test.** Size first (the model table): the presets leave e of 0 to 0.05 on a P1S or X1C (bound 0.10) and 0.03
to 0.13 on an A1 (bound 0.15), layer 1 only. F's 0.20 and 0.30 are above the bound on either machine. Then each
listed effect, as a formula (a face that starts on the bed grows g + e, any other g):

| Interface | Formula | F nominal / worst | g 0.075, e 0.05 (typical P1S / X1C, e at the top of its band) | g 0.10, e 0.15 (pessimistic A1, e at its bound) | Does it follow |
|---|---|---|---|---|---|
| Seam butt faces: extra stand-off from the feet | 2e | 0.4 / 0.6 | 0.10 | 0.30 | Yes, at a quarter to a half of the size. Each 0.1 of stand-off closes the tooth flanks by 0.045 (K-01). |
| Sled flange to channel wall, first layer | 0.501 - 2g - e | 0.101 / -0.099 | 0.30 | 0.15 | No. Needs 2g + e >= 0.50. |
| Grip channel wall to rib side, first layer | 0.501 - 2g - e | 0.101 / -0.099 | 0.30 | 0.15 | No. |
| Groove mouths on the rail heads, grip tilted | 0.301 - 2g - e | -0.10 / -0.30 | 0.10 | -0.05 | Only in the pessimistic A1 case (2g + e >= 0.30). |
| Hook lift lost to the foot | 0.733 e | 0.2 / 0.2 (the step) | 0.04 | 0.11 | In part: at most a quarter of K-22's 0.46 budget. |
| Parked sled end past the seam plane | adds e | +0.2 / +0.3 | +0.05 | +0.15 | In part (belongs to the park clearance, F-04). |
| Grip bottom edge meets the palm wall first | win travel shorter by e | 0.2 / 0.3 | 0.05 | 0.15 | Yes, harmless: 19.8 mm of material by 0.2 mm high cannot carry the stop load (1000 N would be about 250 MPa, calculated) and flattens; both players lose the same. |

"Every fit is 0.2 to 0.3 mm tighter" does not hold. The foot matters in two places, both where the CAD margin
is already near zero: the seam (K-01) and the grip's hook lips and groove mouths (K-22). Nowhere does the foot
alone make a fit fail. This agrees with K-22: removing the foot buys 0.04 to 0.11 mm of a 0.46 mm budget and
removes the squeeze, which helps and is not enough.

**Threshold.** The governing number is e. Claimed: 0.20 (0.30 on two layers). Supported: 0 to 0.05 on a P1S or
X1C (bound 0.10) and 0.03 to 0.13 on an A1 (bound 0.15), layer 1 only. Sled flange and rib channel drag only
from 2g + e = 0.50; tilted groove mouths touch from 2g + e = 0.30; the seam stands off 2e and the hook loses
0.73 e for any e above 0.
**Residual foot to design for: 0.15 mm per face on layer 1**, the A1 bound, which covers both bands. A 0.4 mm
x 45 degree relief (two layers) clears it with 0.15 to spare at mid-height of the first
layer and also covers a slicer with compensation off; 0.6 mm is not needed for the foot.

**Verdict: overstated. Severity supported: major for the seam's bed edges and the grip's hook lips and groove
mouths** (through K-01 and K-22: at the A1 bound the feet close 0.13 mm of tooth flank and take 0.11 mm of hook
lift, and only a print shows what e is); **minor** for the sled's bottom edge, the grip's channel mouth and the
stop face.

**Not checked.** No print, so e is a band from the presets and a crude volume balance. I did not slice: F had
already read the 0.075 back from G-code, and repeating it was not needed. A flare on layer 2 was not assessed
beyond the fact that the slicer compensates layer 1 only.

## K-05 Frame halves: corner lift and shrink across the tooth spacing

**Effect claimed.** The four extremities of a half lift 0.2 to 0.5 mm; a lifted seam corner leans the seam faces
and teeth so the halves do not join or do not sit flat on one table (P-08, major, judgement); a 0.1 percent
shrink difference between the halves uses up the 0.104 mm of seam side play (F-14, question).

**Test.**

1. Is the lift credible. Nothing local measures warp. Bound (calculated): plate at 70 or 80 C, top of a 16 to
   19 mm section 30 to 45 K cooler, PETG at about 7e-5 per K gives 0.2 to 0.3 percent of differential strain.
   If all of it stayed in as a straight-line gradient, the seam end would rise 0.27 to 0.40 mm against the
   middle of the half (66.5 mm away) and a thumb wall (60 mm outboard and 14 mm tall, `build.py:29` and
   `build.py:34`) 0.27 to 0.41 mm at its tip. Bed adhesion and the softness of PETG near a 70 to 80 C plate let
   only part of that appear as lift. So 0.2 to 0.5 mm is credible at the thumb tips, the least anchored points (8.05 mm of contact at the
   end of a 60 mm arm), and is the ceiling at the seam end: expect 0 to 0.3 mm there, worst on an open A1 in a
   draught. The uneven mass P-08 points to, the 33.8 mm palm block, is at the wrist end in line with the thumb
   walls (`build.py:123` and `build.py:127`) and about 112 mm from the seam (calculated: the 133 mm half less
   P-08's 21 mm block depth): it adds to the thumb tips' lift, not to
   the seam end's. What drives the seam end is the pair of 19 mm tall bosses (`build.py:59`, `build.py:138`),
   which stand 13 mm outside the 114 mm body with square corners at X +/-70 on the free edge.
2. What a seam-end lift does (calculated). Tooth and socket walls are square to their own floors and 19 mm tall
   (`seam_boss_top_z_mm`, `build.py:59`). If both seam ends slope up by f, the seam faces meet at the bed edge
   and open upward, the tooth top is drawn 2 x 19 f out of its socket, and the 26.6 degree flanks
   (`build.py:101`) close by 0.447 of that: 17 f. A bow from the middle of the half gives f = 2 x lift / 66.5,
   so the flanks close by **0.51 x lift**; a curl confined to the last 40 mm gives **0.85 x lift**. A lift of
   0.2 mm closes them by 0.10 to 0.17 mm, 0.3 mm by 0.15 to 0.26, 0.5 mm by 0.26 to 0.43.
   - Only the slope along Y counts. A lift of the boss corners across the 140 mm seam edge (a rotation about Y)
     is about alike on the two near-mirror halves, so tooth and socket lean together.
   - v18's flanks are already -0.105 as printed (K-01), so the lift adds nothing to the verdict on v18.
   - For a v19 seam: F-01's 0.45 mm offset leaves 0.16 mm as printed (F's figure), and the teeth bind at the top
     from 0.19 to 0.31 mm of lift; P-01's 0.30 mm leaves about 0.01 at g = 0.10 (calculated the same way), and
     any lift binds.
   - Pressing the halves flat while joining removes the lean: about 90 N for 0.3 mm (calculated: the section of
     floor, walls and lips has I of about 18 000 mm4, E 1500 to 2000 MPa, 66.5 mm arm).
3. "Do not sit flat on one table": with both ends up the assembled frame rests on the middle of each half, two
   patches 133 mm apart, which is stable; the seam hangs the lift above the table and the palms press it down in
   play. The sled never has an end crossing the seam in play. Cosmetic.
4. Shrink. 0.1 percent of 116 mm is 0.116 mm between the teeth, 0.058 mm per tooth, against 0.104 mm of side
   play each way: it uses 56 percent, not all. Using all of it takes 0.18 percent. The project's notes give PETG
   about 0.5 percent in total, so 0.18 percent is a third of the whole shrink: not credible for two near-mirror
   halves from one spool, one machine and one orientation (a few hundredths of a percent), possible across
   spools or machines. With 0.16 mm of flank clearance as printed the side play is 0.18 mm and it takes 0.31
   percent.

**Threshold.** Seam-end lift: the teeth bind at the top when 0.51 to 0.85 x lift exceeds the as-printed flank
clearance (0.19 to 0.31 mm of lift for 0.16 mm of clearance). Shrink difference between the halves: 0.18
percent for v18's 0.104 mm, 0.31 percent for 0.18 mm.

**Verdict: overstated. Severity supported: major, for the seam end only**, as a question the first print
answers, because the binding threshold (0.19 to 0.31 mm) lies inside the credible band (0 to 0.3 mm). The thumb
tips are cosmetic, the table claim has no consequence, and the shrink claim is out by a factor of two and needs
halves from different spools or machines. Kind of fix: hold the seam boss corners down (ears), print both halves
from one spool in one orientation, and give the flanks 0.15 mm beyond what g needs.

**Not checked.** Nothing measured: the warp bound is a straight-line-gradient estimate and adhesion on textured
PEI is not quantified. No slice of mine (the no-brim result is P's). Whether a bowed half springs flat or stays
bowed after release.

## Script

`v19\review\panel\verify\verify_C5.py`, run once:

```powershell
python -B v19\review\panel\verify\verify_C5.py "C:\Users\rober\Documents\3D Designs\Crimp Battle\v18" v19\review\as_printed_fit "C:\Program Files\Bambu Studio\resources\profiles\BBL" v19\review\panel\work\verify_C5
```

Part 1 reads the presets, part 2 is the arithmetic above, part 3 is the K-22 table (8 rows, about 5 s each). It
imports F's `asprinted.py` and `fitlib.py` unchanged, reads v18's print STLs and writes only
`verify_C5_results.json` in the scratch folder. Exit 0.

Not in the script, hand calculations with their inputs given in the text: the free-pivot rule (K-22), the 250 MPa
line contact (K-25), the 0.03 mm rail-pitch shrink (K-24), the warp bound and the 90 N flattening force (K-05).
An earlier scratch script (`work\verify_C5\read_profiles.py`) dumped the same presets once; part 1 replaced it.

## Not checked, overall

Nothing was printed and I sliced nothing: g, e, s, d and the warp are bands from the installed presets, the
project's own notes and general FDM practice, not measurements. The one measurement ran F's model once, on the
sled and grip B at one grip position.
