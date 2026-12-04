## K-07 Seam: rated in tension by v18, in compression in table play by the reviews

**Claim as understood.** v18 rates the seam teeth for the whole 1000 N pull in tension (6.6 MPa on 151.8 mm2). M-11, C-18 and the strength review say that on a table each hand is a closed loop, so the seam is in compression, the teeth carry almost nothing and the slack never opens in play. E-14 says the opposite: the seam opens and closes by its slack as the pull changes sides.

**Method.** Measured with `verify_M4.py` on `v18\assembly\*.stl`: butt faces as the coincident planar faces of the two halves on Y = 0; slack by moving half A away along Y until the two solids overlap; stop contact as the coincident planar faces of grip and palm wall; load-line heights from the planar faces of the crimp and of the ramp. Then statics (calculated, rigid parts), one frame half at a time:

- Along the pull: `C = P - S - f`. C is the seam compression, P the inward horizontal part of that player's palm and thumb force, S the force of that player's grip on his own palm wall at his win stop, f the table friction on that half. A hand that uses no arm has P = F, its finger pull. The sled gives S_A = F_A - F_B at A's stop and S = 0 in mid travel. So `C = F_B`, the smaller of the two pulls, at every sled position. C can only turn negative when S > P on one half (the winner hauls on his stop with his arm), and then its size is capped by the table friction under the other half.
- Folding: the butt faces carry no tension, so the halves fold (outer ends up, seam opening from the bottom) only if the compression line would have to pass above the top edge of the butt faces, Z 19. Moments on one half about that edge: opening `P (z_p - 19) - S (z_s - 19)`, closing `D (y_p - y_r)`. D is the palm down-force, (y_p, z_p) the palm contact on the ramp, z_s the height of the stop contact; y_r = 0 if the table reacts D, and at most 55 if the player's own fingers react it through the sled.
- A palm on a 45 degree ramp with skin friction mu cannot push without pressing down: `D / P >= (1 - mu) / (1 + mu)`.

| quantity | claimed | measured | unit |
|---|---|---|---|
| Butt faces, coincident area | 1034 to 1036.33 | 1036.33 (half A's face 1049.68, half B's 1036.33) | mm2 |
| Butt faces by height | floor to Z 5, walls to Z 16, bosses to Z 19 | Z 0 to 5: 596.5; Z 5 to 16: 357.9; Z 16 to 19: 81.9 (four boss strips 6.82 wide); top at Z 19.0; centroid Z 6.58 | mm2 |
| Seam section and its centroid | 1430, Z 7.4 | 1429.68, Z 7.39 | mm2, mm |
| Crimp flat face; centre; top | Z 19.0 to 26.8; 23.8; 28.8 | Z 19.0 to 26.8 (78 wide, 608.4 mm2); 23.8 (deck at 18.8); 28.8 | mm |
| Palm contact height | Z 20 to 28 | flat ramp runs from (Y 132.41, Z 16.00) to (Y 115.20, Z 33.21) at 45.0 degrees, middle (123.81, 24.61); crest Z 33.8 at Y 113.79. Z 20 to 28 is its middle half | mm |
| Lever, palm block to seam | about 120 | 115.2 to 132.4, middle 123.8 | mm |
| Opening moment at 1000 N | 17 to 21 | 16.6 to 21.4 about the section centroid for a load line at Z 24 to 28.8: the claimed figure reproduces (calculated). About the top of the butt faces, where a butt joint hinges: 1.0 (palm at Z 20), 5.6 (mid ramp), 9.0 (Z 28), 14.2 (top of the flat ramp); add 1.5 if the last 3 mm of boss (81.9 mm2, 12 MPa) is taken as the limit (calculated) | N.m |
| Closing moment at 1000 N | 30 to 57 | 250 to 475 N at 115.2 to 132.4 mm: 28.8 to 62.9. If the fingers reacted the whole down-force 55 mm out: 15.1 to 36.8 (calculated) | N.m |
| Down-force that keeps the seam shut | not stated | 8 (palm at Z 20), 45 (mid ramp), 75 (Z 28), 123 (top of ramp) with the table reacting it; 14, 81, 138, 236 in the 55 mm case (calculated) | N per 1000 N |
| Down-force the 45 degree ramp imposes | 250 to 475 (brief, inferred for another posture) | at least 429, 235, 87 for palm friction 0.40, 0.62, 0.84 (v04: palm 0.62 +/- 0.22) (calculated) | N per 1000 N |
| Seam force, both palms loaded | compression (M-11, C-18); opens (E-14) | compression equal to the smaller pull, at mid travel and at a stop (calculated) | |
| Tension the teeth can see on a table | 1000 N (v18); almost nothing (M-11) | at most the table friction under one unloaded half: about 1 N for the bare half (2.5 to 2.6 N of solid PETG, friction 0.4), about 4 to 18 N with a 20 N hand resting on its ramp (table friction 0.4 to 1.0) (calculated) | N |
| Tooth tension with no down-force at all (held in the air) | 400 to 1000 (S-06) | 0.59, 0.95, 1.50 x the pull for the palm at mid ramp, Z 28, top of ramp; teeth taken at Z 9.5 (calculated, a bound) | |
| Seam slack along Y | 0.21 (E-14 and checks.json: 0.3) | 0.2101 measured; 0.2100 calculated from build.py:62-63 and the -2 mm root at build.py:101; build.py:466-467 gives 0.300 | mm |
| Win-stop contact, coincident planar faces | 879.5 | 879.52, Z 11.2 to 26.8, centroid Z 20.90, overlap at the stop 0.000 mm3 | mm2 |
| Win-stop contact, overlap at 0.1 mm past the stop / 0.1 | 930 | 930.38 | mm2 |
| Backup stop contact; sled short of it at the win | 393, Z 5.4 to 10; 0.5 to 15.5 | 388.28 planar, Z 5.4 to 10.0; 0.50 / 5.50 / 10.50 / 15.50 at settings 50 / 55 / 60 / 65 | mm2, mm |
| Sled left in the loser's half at the reach 90 win | not stated | 0.213 | mm |

**Which statement holds.**
- Steady play, both palms on: M-11 and C-18. The seam carries the pull in compression and the teeth carry nothing. At the brief's lowest down-force (250 N per 1000 N) the closing moment beats the opening moment for every palm position on the ramp: 28.8 against 14.2 N.m at worst with the table reacting, 15.1 against 14.2 in the 55 mm bound. The margin is thin only for a palm bearing on the top of the ramp with skin friction above about 0.78, where the ramp imposes less than the 123 N needed. The pull changing sides does not change the sign: C stays equal to the smaller pull.
- A win at the 90 mm setting: the same. The winner's loop closes inside his own half (grip on palm wall, palm on ramp; opening moment on his half 3.7 to 12.3 N.m at 1000 N for a palm from mid ramp to top of ramp, loser's pull at zero), and the seam carries the loser's pull in compression, falling to zero when he lets go. What changes is that only 0.213 mm of sled is left across the seam, so the sled no longer ties the halves together vertically.
- A palm lifted off: neither half is pressed against the other by that hand. The seam force is then within the table friction under one half (about 1 to 18 N either way), which is enough to open the 0.21 mm of slack and far too little to load the teeth. This is the handling case, and here E-14's opening does occur.

**Verdict: confirmed.** Every geometric input reproduces (1036.33 mm2, 1429.68 mm2 at Z 7.39, 0.2101 mm, 879.52 and 930.38 mm2), and the force balance puts the seam in compression equal to the smaller pull whenever both palms are loaded; the tooth tension v18 rates at 1000 N is at most a table-friction force of 1 to 18 N.

**Not checked.** No load was measured: this is rigid statics. Not checked: what real palms do on the ramp (down-force, friction, where they bear), the impact when the sled hits a stop, the held-in-the-air case beyond the one bound, and the printed fit of the butt faces.

## K-46 Square seam edges and boss steps; "the seam opens 0.3 mm in play"

**Claim as understood.** The seam edges are unrounded (42.51 mm per half), the bosses stand 3.0 mm above the guide wall with square ends at Y = +/-18, and the seam opens and closes 0.3 mm as the pull changes sides, so a hand steadying the frame on the boss tops can be nipped (E-14).

**Method.** Same script. Slack and statics as in K-07. Edges: the outline of each half's planar face on Y = 0 and of its up-facing faces at Z 19 and Z 16, sorted by position; the boss ends from the planar faces at Y = 18; a count of sloped faces on the bosses.

| quantity | claimed | measured | unit |
|---|---|---|---|
| Seam slack | 0.3 (E-14, from checks.json); 0.213, 0.2103, 0.21 (M, C, P) | 0.2101 | mm |
| Seam opens and closes as the pull changes sides | yes (E-14); no (M-11, C-18, P-01, F-01) | no while both palms are loaded (C = the smaller pull); it can open by up to 0.21 only when one half is unloaded | |
| Unrounded seam edge per half | 42.51 | not reproduced. Seam-plane edges on top surfaces: 27.30 (half B) or 28.00 (half A) on the boss tops plus 9.46 on the wall tops = 36.75 or 37.46; with the two 3.0 mm risers at X 46: 42.75 or 43.46. Socket rim on the boss tops (B) 60.39, tooth rim (A) 58.83 in addition | mm |
| Boss top against guide wall top | Z 19 against 16, step 3.0 | 19.0 against 16.0, step 3.0 | mm |
| Boss to the lane | 5 | 4.73 (boss side at X 46.00, lip edge at X 41.27) | mm |
| Boss ends | square, at Y = +/-18 | vertical faces at Y 18.0, X 48 to 68 (plan corners R 2), 3.0 high over the guide wall and 19.0 high outboard of X 57; 0 sloped faces on the bosses | mm |

**Verdict: partly.** The square edges, the 3.0 mm step and the square boss ends are there. The slack is 0.2101 mm, not 0.3, and the force balance does not open it "as the pull changes sides": the seam is shut by the smaller pull whenever both palms are loaded and can open only when a half is unloaded (palm lifted, between rounds, handling).

**Not checked.** Whether a 0.21 mm gap can pinch skin; how E-14 counted 42.51 mm; the same limits as K-07.

## K-21 A pull angled above level lifts the front of the grip, and nothing then stops it

**Claim as understood.** The grip pivots on its tail hook (local Y -40); an upward part of the finger force acts at local Y -7 with a 33.0 mm lever; the pull couple (finger force at Z 22.9 to 28.8 against the tooth reaction at Z 14.17) and tooth friction hold the front down. The front lifts at up / pull of 0.265 to 0.443 (14.8 to 23.9 degrees), or 0.391 to 0.570 (21.4 to 29.7) with tooth friction 0.25, and then nothing stops the grip before the palm wall. Disputed: M-12 and E-10 say the grip drops into the next notch at settings 50, 55 and 60.

**Method.** Measured with `verify_M4.py` on player B's grip and the sled (local coordinates: finger face at -7, tail at -45):
- Features from planar faces. Where the hook lips bear: the grip tilted 1 degree each way, raised until it overlaps the sled, and the place of the overlap read off.
- Pose under a level pull: the nose-down tilt at which the grip is wedged between a front support and the lips, at each setting.
- Release tilt: the least tilt at which the grip clears the sled over a whole 5 mm pitch, about v18's pivot (build.py:400, 406) and again with the grip first raised against the lips.
- Slide: seated grip against the sled every 0.01 mm from hold position 50 to 106; least clearing tilt every 0.25 mm; first contact with frame B, sled centred.
- Force balance (calculated), moments about the point where the lips bear on the rail flanks, local y_h: the front leaves when `V (y_f - y_h) = F (z_f - z_t) + F tan(atan(mu_t) + a) (y_t - y_h)`. V up, F along the pull, y_f = -7, (y_t, z_t) the tooth reaction, mu_t tooth friction, a the rake of the loaded tooth faces (0 in v18; +20 for E-03's rake, -14 for S-01's taper). y_h is the rear end of the lips (-45) while the grip is nose-down and their front end (-34) once it is nose-up, so there are two thresholds: the front leaves its seat, and the teeth come out.
- After release the pull is resisted by the grip's own inertia at its centre of mass, so the front stays up while `V / F > (z_f - z_cm) / (y_f - y_h)`.

| quantity | claimed | measured | unit |
|---|---|---|---|
| Hook pivot | local Y -40 | lips run from -45.0 to -34.0 (11.0 long; build.py:43 says -46, the base ends at -45, build.py:190). They bear at -45 when the grip is nose-down and at -34 when it is nose-up | mm |
| Finger face | local Y -7, flat Z 19.0 to 26.8, top 28.8 | -7.0, flat Z 19.0 to 26.8 (middle 22.9), top 28.8 | mm |
| Lever of the upward force | 33.0 | 38.0 (front leaves its seat), 27.0 (teeth come out); 32.5 to the middle of the lips | mm |
| Tooth reaction height | Z 14.17 | 14.167 as drawn (teeth 2.0 and 1.0 deep, 90 mm2). Under a level pull the grip rocks 1.54 to 2.18 degrees nose-down until the lips catch: depths 1.55 to 1.85 and 0.28 to 0.47, 55 to 69 mm2, reaction at Z 14.22 to 14.32 | mm |
| Lift before the lips catch | 1.2 | 1.150 | mm |
| Threshold up / pull, no tooth friction, force at Z 22.9 / 24.8 / 26.8 / 28.8 | 0.265 / 0.322 / 0.383 / 0.443 (14.8 / 17.8 / 20.9 / 23.9 deg) | reviewer's formula with the measured inputs: 0.265 / 0.322 / 0.383 / 0.443. Front leaves its seat: 0.227 / 0.277 / 0.330 / 0.382 (12.8 / 15.5 / 18.2 / 20.9 deg). Teeth out: 0.308 / 0.379 / 0.453 / 0.527 (17.1 / 20.7 / 24.4 / 27.8 deg) (calculated) | |
| The same with tooth friction 0.25 | 0.391 / 0.448 / 0.509 / 0.570 (21.4 / 24.1 / 27.0 / 29.7 deg) | reviewer's formula: 0.391 / 0.449 / 0.509 / 0.570. Seat: 0.386 / 0.436 / 0.489 / 0.542 (21.1 / 23.6 / 26.1 / 28.4 deg). Teeth out: 0.447 / 0.518 / 0.592 / 0.666 (24.1 / 27.4 / 30.6 / 33.7 deg) (calculated) | |
| The same with tooth friction 0.6 (v04: dry PETG 0.57 to 0.64) | not given | teeth out: 0.642 / 0.712 / 0.786 / 0.860 (32.7 / 35.5 / 38.2 / 40.7 deg) (calculated) | |
| Tilt that clears both teeth | 6.711 (v18); 6.3 (M-12); 6.34 (F-05) | 6.316 about v18's pivot (v18's 6.711 is its 5.711 plus a 1.0 margin, build.py:401-402). 3.78 if the grip is first raised 1.15 against the lips | deg |
| Lift at the bar; at the front edge | 3.88; 5.53 | 3.65; 5.20 at 6.316 deg. 2.90; 3.85 raised against the lips | mm |
| Slide to the palm wall, sled centred, settings 50 / 55 / 60 / 65 | 54.8 / 49.8 / 44.8 / 39.8 | 54.79 / 49.79 / 44.79 / 39.79 (wall met at hold position 104.787; 104.600 with the grip tilted) | mm |
| Hook off the rail ends | after 50 / 45 / 40 / 35 (hold position 100), 4.8 before the wall | after 49.0 / 44.0 / 39.0 / 34.0 (hold position 99.0), 5.79 before the wall; lips fully on the rails up to 88.0 | mm |
| Line of action of a hand with no arm help, above level | 7.3 to 9.2 at the start, 29.4 at the stop | 7.25 to 9.16 and 29.36 (pad at Z 24.8, palm on the crest); 6.6 to 8.4 and 25.8 with the palm at the top of the flat ramp; level with the palm at mid ramp (calculated) | deg |
| Where that line passes the teeth-out threshold | not given | only in the last 8 to 19 mm before the winner's own stop without tooth friction, the last 1 to 8 mm with 0.25, the last 0 to 1 mm with 0.6 (calculated by hand from the rows above, palm on the crest) | mm |
| Rake 20 deg, pad at Z 24.8, tooth friction 0 to 0.25 | about 27 to 34 | 26.8 to 33.6 by the reviewer's formula; 30.2 to 37.0 with the measured pivot (calculated) | deg |
| Taper 14 deg per flank, same case | not given (S-01: pushes the tooth up with 0.25 F) | 11.1 to 17.9 by the reviewer's formula; 13.5 to 20.8 with the measured pivot, against 20.7 to 27.4 as built (calculated) | deg |

What a lifted grip meets as it slides outward (measured, sled centred):

| setting | 5 mm out | further out | lips leave the rails after | palm wall after |
|---|---|---|---|---|
| 50 | both teeth over notches at 54.75 to 55.25: it can sit fully down | as for 55 | 49.0 | 54.79 |
| 55 | the same at 59.75 to 60.25 | as for 60 | 44.0 | 49.79 |
| 60 | the same at 64.75 to 65.25 | as for 65 | 39.0 | 44.79 |
| 65 | no notch: the teeth ride the plain rib (least tilt 5.5 to 6.3 deg) | at 75.00 to 75.25 the short rear tooth alone can drop into the last notch (1.0 x 30 mm) while the front tooth hangs past the rib end; from 85.0 no tooth is over the rib and the grip sits down held by nothing | 34.0 | 39.79 |

**The disputed fact.** Both sides are right, about different cases.
- Geometry: M-12 and E-10 are right. From 50, 55 and 60 a full seat exists exactly 5 mm out, 0.5 mm long. From 65 there is none.
- Under the load of this cluster the grip does not take it. A pull that got the teeth out keeps the front up: the stay-up thresholds are 0.135 / 0.205 / 0.279 / 0.353 for the four force heights, below the teeth-out thresholds in every row (calculated; grip 34.0 g solid, centre of mass at local Y -11.4, Z 19.26, measured). The line of action of the hand gets steeper, not flatter, as the grip closes on the palm.
- Even if the upward part vanished at the instant of release, a grip driven by the pull crosses the next notch too fast to fall in: the nose-down drop while the tooth is over the opening is `(z_f - z_cm) r (sqrt(s2) - sqrt(s1))^2 / k^2` = 0.001 mm (r 15 mm, travel 4.75 to 5.25 mm, k^2 799 mm2 about the lip front), 0.03 to 0.04 mm if the whole 2.5 mm opening counted, against more than 0.13 mm before the tooth's leading corner is below the rib top. The size of the pull cancels out (calculated).
- So a grip released under load passes every notch at all four settings (E-03); a grip moved slowly by hand, or lowered, seats 5 mm out at 50, 55 and 60 and not at 65 (M-12, E-10).

**Can a vertical finger face carry that much upward force?** It needs skin friction of at least the threshold: 0.31 to 0.53 without tooth friction, 0.45 to 0.67 with 0.25, 0.64 to 0.86 with 0.6. v04's sources give 0.53 to 0.84 on hold materials, 0.72 dry and 0.96 chalked on an artificial hold, 0.16 wet on a smooth face. So friction does not rule the lift out when tooth friction is low, and makes it marginal at the dry PETG figure.

**Verdict: confirmed.** The reviewer's thresholds reproduce to three figures from the measured inputs. The real pivot is the end of the lips, not their middle, which moves the teeth-out band from 14.8 to 29.7 degrees to 17.1 to 33.7 degrees (friction 0 to 0.25); that does not change the effect. Nothing positive holds the front, and a grip released under load reaches the palm wall at every setting, with its lips off the rails 5.79 mm earlier.

**Not checked.** No hand was measured: real pull directions, skin friction and tooth friction are assumptions, and the arched-hand directions (18.0 to 29.9 degrees) were not reproduced. Rigid parts only: no give or strength of lips and teeth. The drop-in figure is a calculation, not a test. Only player B's grip (A is its mirror).

## Seen in passing (outside these clusters, one line each)

- Under a level pull the tooth bearing area is 55 to 69 mm2, not the 90 mm2 v18 documents, because the grip rocks nose-down until the lips catch and that lifts the 1.0 mm rear tooth to 0.28 to 0.47 mm of depth (measured, table above).
- The seam boss side stands at X 46.000 between Z 5 and 9.9 (build.py:59, 138), 0.369 mm inside the channel wall at X 46.369 (build.py:110). The sled flange is 45.869 half-wide (build.py:18), so its side clearance at the bosses is 0.131 mm, not 0.5 (boss face measured; clearance calculated).
