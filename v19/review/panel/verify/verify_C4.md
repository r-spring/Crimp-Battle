## K-07 Seam teeth rated for 1000 N in tension; the reviews put the seam in compression on a table

**Effect claimed.** In table play the seam is in compression, its teeth carry almost nothing and the 0.21 mm of slack never opens (M-11, C-18, the strength review's load-path section), so v18's 6.6 MPa at 1000 N (`build.py:472` to `475`) is the wrong load case and the tooth fit can be chosen for assembly. Counter-claim (E-14): the seam opens and closes by its slack as the pull changes sides.

**Test.** Hand calculation only. Geometry as claimed in the cluster; hand model as in K-21 below (level pull F and upward pull U at the finger pad, palm push F and down-force D on the block).

1. *Two motions, answered separately.*
   - Sliding apart along Y (E-14) needs net tension across the seam. Each half feels its own palm's inward push; at a win stop the winner's half also feels the wall load, winner's pull less loser's pull, outward. With each hand a closed loop, the sum on the winner's half is the loser's pull, inward. So the seam carries compression equal to the weaker pull, whichever side leads (calculated): 400 to 1000 N on the claimed 1034 mm2 is 0.4 to 1.0 MPa average. A palm cannot pull its half outward: on the 45 degree slope (`palm_pitch_deg`, `build.py:27`) the outward part of the palm force is (friction less normal) / 1.414, negative for skin friction under 1.0 (calculated). E-14's alternation does not follow for a squeeze.
   - Hinging. The palm push enters at Z 24 to 28 as claimed (Z 33.8 if the palm bears on the crest, `palm_actual_max_z_mm`, `build.py:64`), above the butt faces, whose top is Z 19 (`seam_boss_top_z_mm`, `build.py:59`). A butt joint with no tension capacity pivots at the top edge of its contact. Each half therefore tends to tip about (Y 0, Z 19) with its palm end rising, which opens the seam at the table and leaves the boss tops pressed together. Only the hand's net down-force on that half stops it.
2. *The strength review's comparison.* Its 17 to 21 N.m (1000 N x (24 to 28 less 7.4) mm) and its 30 to 57 N.m (250 to 475 N x 120 mm) are both taken about the seam centroid at Z 7.4, so they are comparable, but the pivot is the top edge. About (Y 0, Z 19) the opening moment is 1000 N x (24 to 28 less 19) mm = 5.0 to 9.0 N.m, and 14.8 N.m for a palm on the crest (calculated); the closing moment is unchanged. The review overstates the opening moment 2.3 to 3.3 times, on the safe side. It errs the other way on two inputs: the load height for a flat hand, and the down-force.
3. *The down-force is not a free input.* Brief line 116 marks 100 to 190 N at 400 N as inferred; 250 to 475 N is that figure scaled.
   - The block's shape forces a minimum. `ergonomics/use_loads.json` (`palm_brace`): a 400 N push needs 44 / 133 / 215 N of down-force on the 45 degree slope and 185 / 301 / 426 N on the crest at palm friction 0.8 / 0.5 / 0.3, or the palm slides over the block. A palm that delivers the push presses down with at least 0.11 of it.
   - Only the net part counts. If the same hand's fingers pull the bar upward (K-21's premise, E-07's one-hand couple), that pull returns to the same half through the sled and the guide lips and cancels closing moment. The half tips when F x (Z_load less Z_top) exceeds D x L_palm less U x Y_lips. In the limit U = D, with the lips loaded at the pad's Y, the half sees a level push at pad height (Z 22.9 to 28.8) and only its own weight closes the seam (2.6 N solid at Y 84.45, 0.22 N.m, from E-07's masses).
4. *The three cases.*
   - **Steady play, both palms on their blocks:** compression equal to the weaker pull; the slack stays shut; the teeth carry nothing while each hand's net down-force is over the threshold below. The brief's 100 to 190 N at 400 N is 2 to 11 times that threshold (calculated). A hand that puts no net weight on its half lets the tip start; the teeth then pick up at most about 0.4 of the pull: 165 N at 400 N, 440 N at 1000 N (calculated: (F x (24.78 less 19) mm less 220 N.mm) / 12.7 mm, tooth resultant at Z 6.3 as in S-06). M-10's outer socket wall reaches 17 MPa at 500 to 940 N on two teeth (calculated from M-10's 18 to 34 MPa at 500 N per tooth), so even this stays under the v19 target.
   - **A win at reach 90:** the wall load stays inside the winner's half (grip face, palm wall, the winner's own palm). The seam carries the loser's pull in compression until the loser lets go, then nothing. From that moment it is unloaded and, at reach 90, untied (0.213 mm of sled left in the loser's half, E-04): the slack opens under the table friction of the loser's bare half, 0.5 to 0.8 N (calculated: 2.6 N x 0.2 to 0.3), as soon as the winner's hand drags or lifts its half. The teeth then carry that friction, or about 40 N in a jerk (calculated: half B's 0.26 kg dragged by a 100 N arm surplus acting on 0.69 kg). The stop load does not open the seam; the winner's hand after the win does.
   - **One palm lifted:** that player's pull is then an arm pull. The other palm pushes its half against the lifted player's half, so the seam stays shut under 0.5 to 0.8 N of compression while the device slides (E-07). If the pull also points upward (31 to 38 N upward with only the puller's palm pressing 100 N, E-07) the device rocks on one end and the far half hangs on the seam: the top of the seam opens by the slack (0.21 mm at Z 19 is 0.63 degrees, the far end 1.5 mm low; calculated) until the tooth tops or the sled take it. Tooth tension about 12 N (calculated: 2.6 N x 84.45 mm / 19 mm).

**Threshold.** The seam's bottom starts to open when a hand's net down-force on its own half falls below

    D_net = F x (Z_load - Z_top) / L_palm

With the claimed Z_top 19, Z_load 24 to 28 and L_palm 120 mm: 0.042 to 0.075 of the pull, 17 to 30 N at 400 N and 42 to 75 N at 1000 N (calculated). Palm on the crest (Z 33.8, Y 113.8): 0.13 of the pull, 52 N and 130 N. If the bosses did not bear and Z_top were 16: 0.067 to 0.10. Sliding apart along Y needs net tension across the seam, which a squeeze never gives. Neither threshold depends on the slack (0.21 mm now, 0.36 to 0.67 mm after the seam-fit fixes); the slack only sets how far the halves move once the seam is unloaded.

**Verdict.** confirmed, for the proposition of M-11, C-18 and the strength review: in table play the seam is in compression and its teeth carry almost nothing. E-14's counter-claim fails for a squeeze. One correction: "never opens in play" is too strong. The slack opens, under about 1 N, whenever the compression is gone: after the loser lets go, or with a palm lifted. Severity supported: minor.

**Kind of fix.** No geometry change for strength. Relabel the 1000 N seam figure as a hand-held case, say "on a table, palms down" in the instructions, and size the teeth and the outer socket wall for handling plus about 0.4 of the pull.

**Not checked.** No force or motion was measured; the impact at the stop; how a real print's butt faces meet (a bulge at the bottom edge would let the halves rock by its size); the geometry, which is taken as claimed.

## K-46 Square seam edges and proud bosses; one review says the seam opens 0.3 mm in play and can nip skin

**Effect claimed.** The seam opens and closes 0.3 mm as the pull changes sides and can nip the skin of a hand steadying the frame on the boss tops; a little finger sliding along the guide wall meets the 3 mm boss step (E-14).

**Test.**

- *Same fact as K-07.* In a squeeze the seam carries compression equal to the weaker pull whichever side leads; it does not alternate. It moves by its slack only when unloaded: after the loser lets go, with a palm lifted, in handling. The slack is 0.21 mm, not 0.3: the socket is drawn 0.2 mm outside the tooth at both ends of a taper that runs over 8 mm, so the side gap at the tooth's head corner is 0.102 mm and closes after 0.102 / 0.488 = 0.21 mm (calculated from `seam_teeth`, `build.py:101`).
- *Which side opens.* Sliding apart (unloaded seam): the whole face including the boss tops, by the slack. Tipping with the palm ends up (light hands in a squeeze): the bottom, at the table; the boss tops are the pivot and are pressed shut. Rocking with one end lifted: the top, by up to the slack.
- *Where the hands are.* The bosses are at X 46 to 70, |Y| under 18, top Z 19 (`build.py:59`, `136` to `139`). In a two-player squeeze each hand has its palm at |Y| 112 to 133 and its fingers on a bar that ends at X 39 (`build.py:200`). The loser's fingertips do cross the seam (far face to Y -11.8 at reach 90; calculated: 43 less 54.8) but inside the lane. No playing hand rests on the boss tops. E-14's case needs a spare hand or handling.
- *Can it nip?* Skin pressed on a slit of width w bulges in by about p x w / E. With p 50 to 100 kPa (a firm press) and E 0.5 to 2 MPa for the outer 0.3 mm of skin (both assumed), the bulge is 0.005 to 0.04 mm at w 0.21 mm and 0.02 to 0.13 mm at 0.67 mm (calculated). Holding skin takes more than its dead outer layer, about 0.1 mm on the back of a hand. My estimate of the opening at which thin skin can be caught is therefore about 0.5 mm. It is an estimate from assumed skin stiffness, not a standard and not a measurement. v18's 0.21 mm, and the documented 0.3 mm, are under it; the loosest v19 seam fit, 0.67 mm, is over it. A hair (0.05 to 0.1 mm) fits any of these slits.
- *The step and the edges stand.* They do not depend on the seam moving. A finger meets the boss only if it rides the guide wall top more than 4.7 mm outboard of the lane (boss inner face X 46, lip edge X 41.27 from `channel_upper_width_mm`, `build.py:16`), which is 7 mm past the bar end; a centred 95th percentile hand overhangs 5.4 mm (E-08). The loser's hand is the one that travels past |Y| 18.

**Threshold.** A skin nip needs an opening of about 0.5 mm (own estimate), against 0.21 mm in v18 and 0.36 to 0.67 mm after the seam-fit fixes. Any opening at the boss tops also needs the seam unloaded or one end lifted; a squeeze presses them shut.

**Verdict.** overstated. The alternating opening does not happen in a squeeze, the slack is 0.21 mm, and 0.21 mm does not nip skin. The square edges and the 3 mm step are real and a finger off the bar end can meet the step. Severity supported: minor (comfort).

**Kind of fix.** Break the seam edges that reach an outside surface and ramp the boss ends, sized for the slack v19 ends up with.

**Not checked.** No skin was tested and the stiffness values are assumed; the 42.51 mm of unrounded edge, the step and the slack were taken as claimed.

## K-21 A pull angled 15 to 30 degrees above level lifts the grip out of its notches, and nothing then stops it

**Effect claimed.** A pull pointing about 15 to 30 degrees above level lifts the front of the grip out of its notches; the grip then runs to the palm wall and off its rails, and the freed sled snaps to the other stop (E-03, major).

**Test.** One measurement (verify_C4.py, end of this file), then hand calculation.

1. *E-03's ratio is close to the onset of lift, not the release.* `ergonomics/use_loads.py` lines 84 to 100 take moments about a fixed pivot at the hook middle (local Y -40, as `build.py:400`) with the finger force at a fixed height. The form is right; two inputs move as the front rises. Measured on the meshes (verify_C4.py: grip B, setting 50, starting from the mechanics review's loaded pose):
   - The hook lips exist only from the tail to local Y -34 (`hook_local_y1_mm`, `build.py:43`; `build.py:190` to `195`). They bear at their tail end (local Y -44.6) while the pull holds the tail up, along their whole length when the grip is level, and at their front end (local Y -35.0 to -34.2) once the front is up. The lever of the upward force falls from 37.95 to 26.45 mm.
   - The bar rises 2.65 mm before the tall tooth's corner reaches the rib top, while the notch wall stays where it is and the tooth bears higher (Z 14.49 to 15.00). The arm of the pull couple grows from 10.41 to 12.43 mm (pad at Z 24.78).
   - So the up / pull ratio needed rises all the way along the path. A pull just over the onset lifts the front part of the way and stops there. The effect claimed needs the peak.

   Up / pull needed (degrees above level), calculated from the measured contact positions, frictionless teeth / tooth friction 0.25:

   | Finger force at | Onset of lift | Release (peak of the path) | E-03 |
   |---|---|---|---|
   | Z 22.9, middle of the flat face | 0.225 (12.7) / 0.381 (20.9) | 0.398 (21.7) / 0.539 (28.3) | 0.265 (14.8) / 0.391 (21.4) |
   | Z 24.78, lowest solved pad centre | 0.274 (15.3) / 0.430 (23.3) | 0.470 (25.2) / 0.613 (31.5) | 0.322 (17.8) / 0.448 (24.1) |
   | Z 26.8, top of the flat face | 0.327 (18.1) / 0.483 (25.8) | 0.549 (28.8) / 0.692 (34.7) | 0.383 (20.9) / 0.509 (27.0) |
   | Z 28.8, crimp top | 0.379 (20.8) / 0.535 (28.1) | 0.627 (32.1) / 0.771 (37.6) | 0.443 (23.9) / 0.570 (29.7) |

   Between onset and release the grip is still latched, on less and less: tooth depths 1.55 and 0.28 mm in the loaded pose, 0.85 mm on the tall tooth alone once the lips are fully caught (the short tooth is out), 0.31 mm two degrees further (measured).
2. *Can a vertical finger face transmit that much?* Two separate conditions, both needed.
   - Direction. Against the release at the lowest pad height (25.2 degrees, 31.5 with tooth friction 0.25), E-03's own directions fall as follows. A flat hand with no arm help at the start, 7.3 to 9.2 degrees: under even the onset. The same hand at the stop, 29.4 degrees: it passes 25.2 only in the last 3.2 mm of travel (calculated: the pad must be within 9.02 / 0.470 = 19.2 mm of the crest top and is 16.0 mm away at the stop) and never reaches 31.5. An arched hand, 18.0 to 29.9 degrees: 25.2 degrees is a wrist 47 mm above the palm crest and 31.5 degrees is 65 mm (calculated with E-03's 120 mm). That is an arm pull with the hand off the palm block, not a braced squeeze.
   - Friction. The face is vertical with no undercut (`build.py:199`) and the 2 mm top radius can only push the bar down, so the upward part is skin friction alone and must be at least the same ratio: 0.47 to 0.61. E-03's 0.14 to 1.4 is the brief's range for palm surfaces (line 330). Nobody measured skin on a PETG face whose layer lines run along the bar. Below the ratio the fingers slide up and off the 10 mm ledge instead: a slip, not a release, with the same end for the sled.
3. *Does it re-seat at settings 50 to 60?* Not under load. Once out, the 34.0 g grip (E-07) with even 100 N of the pull left on it covers the 5 mm to the next notch in 1.8 ms and arrives at 5.4 m/s (calculated). A 2.0 mm tooth can enter a 2.5 mm notch only inside a 0.5 mm window (`index_tooth_width_mm`, `index_tooth_fit_mm`, `build.py:50`), which lasts 0.09 ms at that speed. A tooth needs 6.4 ms to fall 0.2 mm under gravity (calculated), and with the tooth load gone nothing else presses the front down. Re-seating needs the grip slower than about 0.08 m/s. E-03 is right for its own case at all four settings; M-12's and E-10's drop into the next notch holds for an unloaded grip moved by hand or a gentle first pull.
4. *Rake and taper*, same measured levers, pad at Z 24.78, frictionless teeth / tooth friction 0.25 (calculated):

   | Loaded tooth face | Onset of lift | Release |
   |---|---|---|
   | Vertical (v18) | 0.274 (15.3) / 0.430 (23.3) | 0.470 (25.2) / 0.613 (31.5) |
   | Raked 20 degrees (E-03 fix 2) | 0.501 (26.6) / 0.696 (34.8) | 0.678 (34.1) / 0.855 (40.5) |
   | Tapered 14 degrees (S-01 Path A) | 0.119 (6.8) / 0.275 (15.4) | 0.328 (18.2) / 0.470 (25.2) |

   The rake puts the onset above v18's release. The taper, with slippery teeth, puts the onset inside the 7.3 to 9.2 degrees of an ordinary flat-hand squeeze and the release inside the arched-hand band. The two fixes cannot both be adopted as written.
5. *What a release does to hands.* The releasing player's own bar runs into his palm wall: E-01's pocket closes from 39.8 to 54.8 mm to nothing, behind a 34 g grip that has left its rails 4.8 mm before the wall. The sled runs to the opponent's stop and closes the opponent's pocket the same way (0.75 to 11 J, E-13, assumed forces). E-01 measured hooked fingers clear of the pocket (0.0 mm3 in 48 postures). Anything else in a pocket is E-01's existing risk, reached without warning. Nothing breaks and there is no new injury path, so this is not critical.

**Threshold.** Up / pull at the finger face, pad at Z 24.78: the front starts to lift at 0.27 (15.3 degrees above level) with frictionless teeth and 0.43 (23.3) with tooth friction 0.25; the teeth are out at 0.47 (25.2) and 0.61 (31.5). Over pad heights Z 22.9 to 28.8 the release band is 0.40 to 0.63 (21.7 to 32.1 degrees) frictionless and 0.54 to 0.77 (28.3 to 37.6) with friction, against E-03's 0.265 to 0.570 (14.8 to 29.7). Skin friction on the finger face must be at least the same ratio. Below either number the effect does not follow.

**Verdict.** overstated. The lift starts in E-03's band, but the grip lets go 7 to 8 degrees later than E-03's figures: 25 to 32 degrees at the lowest pad height, and only with skin friction of 0.47 or more on a vertical face. A braced squeeze does not reach that; an arm pull with the wrist 47 mm or more above the palm crest can. "Nothing then stops the grip" stands. Severity supported: major. It still needs E-03's pull test, because the margin to the directions E-03 lists is nil and a pull between 15 and 25 degrees leaves the lock on 0.85 mm or less of one tooth.

**Kind of fix.** A loaded tooth face that pulls the teeth down (a rake), or a positive hold-down at the front of the grip; not a taper that wedges the teeth up. Pull-test first at 15, 25 and 30 degrees.

**Not checked.** No pull direction, skin friction or tooth friction was measured; settings 55 to 65 (same grip, the loaded rock differs: 1.74 to 2.24 degrees in `mechanics/out/grip.json`); printed edge radii and elastic give, which would let a tooth with 0.3 mm left cam out a little before the ideal 25.2 degrees; S-01 Path A's shallower 1.8 mm engagement (the taper row uses v18's levers).

## Measurement behind K-21: verify_C4.py

Run once, exit 0: `python v19\review\panel\verify\verify_C4.py "<path to v18>" "v19\review\panel\work\verify_C4"`. It reads `v18\assembly\low_captured_sled.stl`, `adjustable_crimp_b.stl` and `v18\model.json`, and writes `verify_C4_result.json` into the scratch folder (not committed; the numbers that matter are in this file).

Method: grip B at setting 50, tilted about the X axis through the hook middle at rail-top height (v18's pivot, `build.py:400` to `407`), then raised until the hook lips catch the rails. The overlap is clipped to the hook zone to find where the lips bear, and to the teeth to find where they bear on the notch wall. The up / pull ratio is the moment balance about the lip contact with no reaction at the front: up x (Y_pad less Y_lips) = pull x (Z_pad less Z_tooth) + tooth term x pull x (Y_tooth less Y_lips), where the tooth term is the tooth friction for a vertical face, tan(20 degrees + friction angle) for the rake and minus tan(14 degrees less friction angle) for the taper. The loaded pose (tail up 1.566 degrees) is taken from `mechanics/out/grip.json`, not re-measured.

Decided before the run: lips bearing within 2 mm of local Y -34 once the front is up, with the ratio rising along the path, means E-03's figure is the onset and the verdict is "overstated"; lips bearing at the tail end throughout would have left E-03's band standing.

Anchors from the same run: the lips catch a level grip after 1.1499 mm of lift (mechanics review: 1.1494); the bar top goes from Z 28.8 to 31.137 at +3 degrees (front up is positive).

| Tilt, front up, degrees | Lift until the lips catch, mm | Lips bear at local Y, mm (span) | Tooth depth in the rib, tall / short, mm | Tooth bearing, mm2 at Z | Up / pull to hold the pose, pad Z 24.78, frictionless / 0.25 |
|---|---|---|---|---|---|
| -1.566 (loaded pose) | 1.024 | -44.6 (-45.1 to -43.9) | 1.549 / 0.276 | 38.2 at 14.49 | 0.274 / 0.430 |
| -1.0 | 1.072 | -44.4 (-45.1 to -43.4) | 1.294 / 0.120 | 36.0 at 14.47 | 0.287 / 0.450 |
| -0.5 | 1.113 | -44.0 (-45.0 to -42.0) | 1.070 / 0 | 30.5 at 14.48 | 0.300 / 0.468 |
| 0 (level) | 1.150 | -39.5 (-45.0 to -34.0) | 0.850 / 0 | 25.6 at 14.58 | 0.349 / 0.507 |
| 0.5 | 1.105 | -35.0 (-37.1 to -34.0) | 0.712 / 0 | 20.9 at 14.64 | 0.413 / 0.557 |
| 1.0 | 1.054 | -34.6 (-35.6 to -33.9) | 0.579 / 0 | 16.7 at 14.70 | 0.428 / 0.571 |
| 2.0 | 0.952 | -34.3 (-34.8 to -33.9) | 0.313 / 0 | 9.3 at 14.84 | 0.449 / 0.591 |
| 3.0 | 0.848 | -34.2 (-34.5 to -33.8) | 0.050 / 0 | 1.7 at 14.97 | 0.467 / 0.610 |
| 3.188 (release) | 0.828 | -34.2 (-34.5 to -33.8) | 0.001 / 0 | 0.4 at 15.00 | 0.470 / 0.613 |
| 3.488 | 0.796 | -34.2 (-34.4 to -33.8) | 0 / 0 | none: released | |

The bar has risen 2.648 mm at release. The whole grip is clear of the sled in every pose (overlap 0.008 mm3 or less, 0.035 mm3 in the loaded pose where the front touches the sled end). At a level grip the lips bear along their whole length, so the resultant there can sit anywhere between the two ends; the level row uses the middle.
