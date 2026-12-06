## K-36

**Claim as understood.** The thumb rest's player-facing face (plane Y = 133, flat 57.5 x 11.0 mm) is 15 to 42 mm
behind where a braced thumb pad lands in the flat posture (47 to 64 mm in the heel posture) and takes 61 to 86 degrees
of abduction to reach; its flat is too small; the wall's front face (Y = 123) faces away from the player, a catch.

**Method.** Device, measured (`verify_M7.py`) on the four rests of `v18\assembly\compact_frame_a.stl` and
`compact_frame_b.stl`: planes found on the mesh, every coplanar player-facing triangle unioned (not the 58 to 115.5 by
1.5 to 12.5 target of the check at build.py:299 to 303), edge radii fitted at X = 75 and 112, window cut at Z = 7.
Hand, calculated: planar thumb of v04 `claude\10` section 2.4 (CMC 19 distal of the wrist crease and 30 radial, 115 to
the tip, scaled by hand length; pad centre 10 short of the tip; pad radius 0.44 x IP breadth, my assumption) on the 52
flat postures of K-38 and the heel posture of K-37. Skin in front of the face = 133 + pad radius - pad centre Y;
pressure = 110 N / (flat height x IP breadth). Tolerances set before the run: device 0.05 mm, hand 10 mm, 10 degrees.

| quantity | claimed | measured | unit |
|---|---|---|---|
| Thumb face plane, all four rests (rear face of the wall, build.py:127) | Y = 133 | measured 133.000 | mm |
| Flat of that face, X by Z | 58 to 115.5 by 1.5 to 12.5 (57.5 x 11.0) | measured 56.5 to 115.5 by 1.5 to 12.5 (59.0 x 11.0); the claimed rectangle is the target of the check at build.py:299 to 303 and lies inside it | mm |
| Outer end of the same plane | not in the claim | measured: from X 106.57 to 117.0 a cut face the full height Z 0 to 14.0 with a sharp top edge (radius 0), left by the clip box at build.py:130; coplanar area in all 696.3 | mm, mm2 |
| Wall: Y extent, top Z, top edge radius at X = 75 | 123 to 133, 14.0, 1.5 | measured 123.000 to 133.000, 14.000, 1.500 | mm |
| Front face | plane Y = 123, 14 mm high, normal away from the player | measured plane Y = 123.000, normal away from the player; flat Z 1.5 to 12.5 (11.0) on the 14.0 wall; exposed over X 57.0 to 95.93 and 110.07 to 115.5 (488.0 mm2), the brace covers the rest | mm |
| Open window in front of the wall, at Z = 7 | 755.9; X 57 to 95.93, Y 86 to 123 | measured 755.87; X 57.000 to 95.929, Y 86.000 to 123.000; no floor (820.2 at Z = 0.4) | mm2, mm |
| Thumb face behind the grip's terminal face, default hold (G-09) | 71 | measured 71.000 (terminal face at Y 62.000) | mm |
| Thumb face behind the hook (finger) face, hold centres 50 / 55 / 60 / 65 | brief: thumb contact 40 to 60 behind the hook face (line 124; ANT 25 to 60) | measured 90.0 / 85.0 / 80.0 / 75.0. The brief measures from the hook face, the far face the fingers press on (lines 25, 55), so the like-for-like figure at the default hold is 85, not 71 | mm |
| Pad skin in front of the face at 48 deg, flat posture, 5th female / 5th male / 50th male | 15.4 to 41.9 / 16.4 to 39.1 / 15.2 to 34.5 | calculated 26.1 to 42.7 / 25.9 to 44.0 / 23.9 to 49.7 (95th male 24.8 to 47.7) | mm |
| Are the claim's pad positions consistent with its own palm contact? My thumb on the claim's wrist-crease range, matched ends (my pairing: 5th female at 32.7 behind the frame end, 50th male at 72.5) | 5th female: skin up to 41.9, Y from 99.7. 50th male: skin from 15.2, Y up to 128.3 | calculated 5th female: skin 38.6, Y 102.8. 50th male: skin 21.8 to 25.3, Y 118.3 to 121.8. Consistent within 3 to 10 | mm |
| Still short at 60 deg | 4.2 to 32.8 / 4.1 to 29.5 / 1.5 to 23.4 | calculated 12.7 to 30.9 / 11.2 to 30.4 / 7.3 to 34.5 | mm |
| Abduction that brings the pad to the face plane | 63.5 to 86 / 63.5 to 81.5 / 61, 68 or not reachable; 95th male 56 | calculated 70.1 to 86.6 / 68.1 to 83.0 / 64.8 to 83.3; 95th male 63.8 to 77.9; over 60 in 52 of 52 postures | deg |
| Pad centre X at 48 deg | 81.5 / 88.7 / 96.6 | calculated 91.3 / 98.5 / 108.0 (95th male 118.2) | mm |
| Pad centre X when it reaches the face plane | past the flat's end (115.5) for the 95th male at two of three folds | calculated 108.7 to 113.8 (5th female), 116.1 to 122.3 (5th male), 125.0 to 134.3 (50th), 136.0 to 145.2 (95th): past 115.5 in 43 of 52 postures, past the end of the part (117.0) in 40 | mm |
| Pad centre Y at 48 deg | 99.7 to 126.2 / 103.5 to 126.2 / 109.0 to 128.3 | calculated 98.7 to 115.3 / 98.7 to 116.7 / 93.9 to 119.7; in front of the front-face plane (Y 123) in 52 of 52 | mm |
| Pad centre height | Z 18.9 to 30.4, 4 to 16 above the wall top | not reproduced: my thumb stays in the palm plane, where the pad is at Z 31.7 to 46.2 | mm |
| Heel posture: pad Y; skin in front of the face; abduction to touch | 80.6 to 95.0; 46.6 to 63.9; 92 to 119 | calculated 79.3 to 95.1; 46.2 to 65.1; 94.1 to 97.5 (both over 90: out of reach) | mm, mm, deg |
| Patch on the flat; pressure at 110 N (5th / 50th / 95th male) | 2.42 / 2.64 / 2.86; 455 / 417 / 385 | calculated 2.42 / 2.64 / 2.86; 455 / 417 / 385 (5th female 2.09; 526). Brief: at least 5 cm2 (line 126), which needs a flat 19.2 to 26.3 high; thenar discomfort 100, pain 505 (digest line 46) | cm2, kPa |
| Thumb overlaps wall and brace; thumb tip reaches the front face | 19 of 22 postures, up to 1142 mm3; 21 of 22 | not reproduced: my model has a pad centre, not a thumb volume. The pad centre lies over the brace or root in 10 of 52 postures and beside the brace, off the part, in 42 | count |

**Verdict: partly.** Face position, 11.0 mm flat height, patch and pressure, window and the away-facing front face
are exact and the shortfall stands (24 to 50 mm against 15 to 42), but several per-hand numbers miss the tolerances
and the pad height and overlap counts are not reproduced.

**Differences found.** The flat is 59.0 mm long, not 57.5, and its outer 10.4 mm is a 14.0 mm high cut face with a
sharp top edge. Outside the 10 mm tolerance: 5th female skin, low end, 26.1 against 15.4; 50th male skin, high end,
49.7 against 34.5; 50th male pad X 108.0 against 96.6 and pad Y, low end, 93.9 against 109.0. My pad is further
forward and further out, so the shortfall is larger than claimed and an average or large thumb passes the outer end of
the face before it reaches its plane. G-09's 71 mm is taken from the terminal face; from the hook face, which the
brief's band uses, it is 75 to 90 mm against 40 to 60. The counts behind "rests on the wall and brace or hooks the
front face" are not reproduced, and my pad centre lies beside the brace, not over it, in 42 of 52 postures.

**Not settled by a simple model.** How far the thumb drops out of the palm plane, so the pad height and whether the
thumb rests on the wall top or hooks the front face. The overlap volume and tip reach.

**Not checked.** A real hand; the claim's own 22 postures (its script was not read); strength and printing of the rests.

## K-37

**Claim as understood.** At X = 0 the palm block is a 45 degree wedge with a 2.0 mm crest at Z 33.8, 5.0 mm above the
crimp top. A flat hand touches the crest arc only and needs friction of 0.78 to 1.66, or 185 to 426 N of down-force,
to brace 400 N; a hand with its heel on the slope has its wrist extended 45 degrees and the 2.0 mm wrist edge under
the heel. G-09 counters that a 5 mm step allows only a flat drag, not a half crimp.

**Method.** Device, measured (`verify_M7.py`): section of `compact_frame_b.stl` (and A, mirrored) at X = 0, lines and
arcs separated by vertex turning, circles fitted to the arc vertices; crimp top from `adjustable_crimp_b.stl`. Hand,
calculated: palm skin = straight line from wrist crease to knuckle skin (MCP to wrist crease 79 / 87 / 95 / 104, v04
`claude\10`; brief B1 83 / 90 / 97.5 / 110), which touches the crest arc for any pitch under 45 degrees. Statics for
push H, down-force V, pitch th: N = H sin th + V cos th, T = H cos th - V sin th, friction needed = T / N; with friction
mu given, V = H (cos th - mu sin th) / (sin th + mu cos th) and N = H / (sin th + mu cos th). Heel posture: palm on the
slope line, wrist crease where it meets the table; knuckle skin above the crimp top = Lmw sin 45 - 28.8.

| quantity | claimed | measured | unit |
|---|---|---|---|
| Inner wall plane; flat up to | Y 111.787; Z 31.8 | measured Y 111.7868; flat Z 10.0 to 31.8 | mm |
| Crest radius, arc, top (palm_inner_crest_radius_mm, build.py:27; palm_actual_max_z_mm, build.py:64) | 2.0, 135, Z 33.8 | measured 2.000, 135.0, Z 33.800; the crest runs X -57 to 57 | mm, deg, mm |
| Planar slope: angle, length, lower end (palm_pitch_deg, build.py:27; palm_planar_tangent_length_mm, build.py:73) | 45, 24.343, (Y 132.414, Z 16.001) | measured 45.0, 24.3431, (132.4142, 16.0010) | deg, mm |
| Wrist edge radius; rear face (palm_wrist_edge_radius_mm, build.py:27; palm_rear_y_mm, build.py:26) | 2.0; Y 133 | measured 2.000 over 45.0 deg; Y 133.000, flat Z 0 to 14.587 | mm |
| Crimp top; crest above it (crimp_top_z_mm, build.py:22; crimp_to_palm_height_difference_mm, build.py:64) | Z 28.8; 5.0 | measured Z 28.800; 5.000 | mm |
| Palm crest in the brief's frame, four settings | brief: palm skin under the knuckle line 30 to 60 behind the hook face, +25 to +41 above its crest (line 96) | measured 70.79 / 65.79 / 60.79 / 55.79 behind the hook face, +5.0 above its crest | mm |
| Flat: where the palm touches | crest arc only, all 22 postures | calculated: crest arc only in all 52 postures (palm pitch 19.1 to 37.6, under 45) | deg |
| Flat: crest behind the knuckle line | 0 to 28 | calculated 0.2 to 30.2 | mm |
| Flat: palm line clears the wrist edge by | 7.8 to 11.6 | calculated 3.1 to 10.7 (5.2 to 10.4 with the fingertip on the deck) | mm |
| Flat: wrist crease behind the frame end | 32.7 to 72.5 | calculated 25.4 to 79.0 (5th female to 50th male: 25.4 to 70.1) | mm |
| Flat: knuckle skin above the crimp top | not given (G-09: flat drag) | calculated 4.9 to 20.3 in all 52 postures, below the brief's +25 | mm |
| Flat: friction needed for 400 N with 100 N / 190 N down | 1.17 to 1.66 / 0.78 to 1.09 | calculated 1.18 to 1.69 / 0.79 to 1.11 at the two pitches the claimed clearances imply (26.3 and 16.5 deg); 0.79 to 1.53 / 0.51 to 1.02 over my own postures | none |
| Flat: down-force for 400 N at friction 0.3 / 0.5 / 0.8 | 426 / 301 / 185 | calculated 426 / 301 / 185 at pitch 26.5, the steep end of the claim's range; 610 / 427 / 278 at its flat end (16.5); 288 to 556 / 194 to 391 / 98 to 253 over my own postures | N |
| Flat: crest pressure at 400 N, band 4 to 8 mm wide (assumed) | 568 to 1136 | calculated: the arithmetic is 400 N / (88 x band) and reproduces. With the normal load instead of the push: 298 to 988 if 100 to 190 N is pressed down and friction is as high as needed (N 210 to 348); 490 to 1986 if friction is 0.8 to 0.3 and the down-force is as high as needed (N 345 to 699) | kPa |
| Flat: width of profile under the palm line at 0.5 / 1 / 2 / 3 mm of tissue indentation | band 4 to 8 assumed | calculated on the measured profile: 3.1 / 5.0 / 8.2 / 10.9 at pitch 26.3; 2.7 / 4.1 / 6.2 / 7.8 at pitch 16.5 | mm |
| Heel: palm on the slope, from the wrist crease | 22.6 to 47.0 | calculated 22.63 to 46.97 (wrist edge to crest tangent, along the slope line from the table) | mm |
| Heel: knuckle skin above the crimp top, 5th female / 5th / 50th / 95th male | 29.8 / 34.1 / 39.8 / 45.8 | calculated 27.1 / 32.7 / 38.4 / 44.7 (research lengths); 29.9 / 34.8 / 40.1 / 49.0 (brief lengths); 44.6 / 50.3 / 55.9 / 62.3 if the heel pad sits at mid slope instead of the crease on the table | mm |
| Heel: MCP flexion | 54.5 to 66.5 | calculated 52.8 to 60.3 (fingertip on the deck); 45.2 to 68.0 (fingertip wrapped) | deg |
| Heel: wrist extension, forearm on the table | 45 | 45.0, the measured slope angle. The brief's 17 or 30 (line 115) would need the elbow 125 to 146 or 69 to 80 mm below the wrist | deg |
| Heel: friction needed with 100 N / 190 N down | 0.60 / 0.36 | calculated 0.600 / 0.356 | none |
| Heel: pressure at 400 N | 214 to 254 | calculated 214 to 253 on 67.8 (50th male wrist breadth) x 24.34; 165 to 195 on 88 wide | kPa |
| Heel: reachable by all four hands at all four settings | yes | calculated: yes with the fingertip wrapped; with it on the deck the 5th female is 6.7 and 2.1 mm short at reach 90 and 85 and the 5th male 0.4 mm short at 90 | mm |

**Verdict: confirmed.** The profile matches to 0.001 mm; crest-only contact and the 45 degree wrist follow from it for
a straight palm; friction, heel pressure and knuckle heights reproduce within 0.03, 2 kPa and 3.2 mm.

**Differences found.** The down-force triple 426 / 301 / 185 N is the steep end of the claim's own pitch range; at its
flat end it is 610 / 427 / 278 N. The crest pressure divides the push, not the normal load, by an assumed band: the
normal-load figure is 298 to 1986 kPa, above the 200 kPa discomfort level in every case and above the 576 kPa pain
level only with the narrow band or with the down-force that low friction needs. The knuckle is inside the +25 to +41
band only if the wrist crease is on the table; with the heel pad at mid slope it is +45 to +62.

**On the dispute.** The geometry forces neither posture: both exist for every hand in the model. Flat: knuckle skin
5 to 20 mm above the crimp top, MCP -2 to 38, PIP free, wrist extended by the palm pitch (19 to 38 degrees). Heel:
knuckle skin +27 to +49; with the fingertip on the deck PIP is inside 66 to 75 at one setting for each male hand (72.5
at reach 75, 66.1 at 85, 71.7 at 90 for 5th, 50th, 95th; 5th female 55.1 at most), with it wrapped the 50th is at 84 to
109 and the 95th at 95 to 113 at every setting; MCP is 53 to 60 and the wrist 45, against the brief's half crimp of MCP
13 to 15 and wrist 14 to 17 (line 89). G-09's "5.0 against 25" compares the block height with a knuckle-skin height,
yet its reading holds for the flat posture and E-05's for the heel posture. Neither posture meets all of the brief's
half-crimp numbers.

**Not settled by a simple model.** Which posture players adopt. Whether the thenar and hypothenar pads, which stand
proud of a straight palm line, also bear on the slope and wrist edge in the flat posture (the line clears the edge by
only 3 to 11 mm). The real contact band, and so the crest pressure.

**Not checked.** Skin friction on PETG; the 400 N push and 100 to 190 N down-force figures themselves; a real hand.

## K-38

**Claim as understood.** The reach settings are 90 / 85 / 80 / 75 mm at hold centres 50 / 55 / 60 / 65 and there is no
room for a longer one (grip tail 1.0 mm from the sled bridge at 90). In the flat posture a 50th male palm touches the
block only at 90 and a 95th never does (5.1 to 5.9 mm off at 90), so the shorter settings fit only small hands. In the
heel posture every hand reaches every setting and the setting tunes the PIP angle.

**Method.** Device, measured (`verify_M7.py`): finger face, terminal face and tail end of `adjustable_crimp_b.stl`
(exported at hold centre 55; shifted by the hold pitch for the other settings, where its teeth land in measured sled
notches), palm planes from the X = 0 section, bridge face of `low_captured_sled.stl`. Hand, calculated: rigid chain
wrist crease, knuckle, PIP, DIP with the v04 lengths listed in the script header, wrist crease on the table, PIP 45 /
60 / 75, DIP at the grip with the distal phalanx vertical and its tip on the deck ("deck") or tilted 45 degrees over
the top corner ("wrapped"). Gap = straight palm line to the crest arc (negative: the palm rests on the crest and the
wrist lifts); the 52 "flat postures" are those with zero gap and the crest behind the knuckle line. The claimed table
is compared at MCP 4 / 14 / 24 (brief half crimp: 13 to 15, line 89). Tolerance set before the run: 5 mm of gap.

| quantity | claimed | measured | unit |
|---|---|---|---|
| Reach, finger face to the block's rear face, hold centres 50 / 55 / 60 / 65 (reach_mm, build.py:24; build.py:385) | 90 / 85 / 80 / 75 | measured 90.000 / 85.000 / 80.000 / 75.000 | mm |
| Finger face to the palm crest top; to the palm inner wall | not given | measured 70.79 / 65.79 / 60.79 / 55.79; 68.79 / 63.79 / 58.79 / 53.79 | mm |
| Grip tail to the sled's centre bridge | 1.0 / 6.0 / 11.0 / 16.0 | measured 1.000 / 6.000 / 11.000 / 16.000 | mm |
| Terminal face to the palm inner wall (the win travel of build.py:76) | shorter by 5 / 10 / 15 at the shorter settings | measured 54.79 / 49.79 / 44.79 / 39.79 | mm |
| Hand lengths behind the claim: MCP to wrist crease, back-solved from its knuckle heights | not stated | calculated 82.9 / 89.0 / 97.0 / 105.5; research 79 / 87 / 95 / 104; brief B1 83 / 90 / 97.5 / 110 | mm |
| Claimed gap table against mine, all 48 cells; fingertip wrapped, MCP 14 | the table in the claim | calculated: largest difference 4.9, mean 1.0; same side of 1 mm in 41 of 48 cells | mm |
| The same; fingertip on the deck, MCP 24 | the table in the claim | calculated: largest difference 4.6, mean 1.1; same side of 1 mm in 44 of 48 cells | mm |
| The same; fingertip on the deck, MCP 14 | the table in the claim | calculated: largest difference 10.3, mean 2.8; same side of 1 mm in 35 of 48 cells | mm |
| 50th male, gap at reach 90, PIP 45 / 60 / 75 | 0.4 / 0.9 / 0.3 | calculated 1.9 / 2.4 / 1.6 (wrapped, MCP 14); 0.3 / -0.6 / -2.7 (deck, MCP 24); -3.6 / -3.4 / -4.6 (deck, MCP 14) | mm |
| 95th male, gap at reach 90 | 5.9 / 5.2 / 5.1 | calculated 5.9 / 6.7 / 6.0 (wrapped, MCP 14); 5.2 / 4.5 / 2.4 (deck, MCP 24); 0.6 / 1.0 / 0.0 (deck, MCP 14) | mm |
| 95th male, gap at reach 75 | 16.5 / 13.3 / 11.5 | calculated 11.6 / 12.9 / 12.6 (wrapped, MCP 14); 11.9 / 11.7 / 9.9 (deck, MCP 24); 6.2 / 7.1 / 6.4 (deck, MCP 14) | mm |
| 50th male: settings where all three folds are within 1 mm | 90 only | calculated none, 1.6 to 2.4 off at 90 (wrapped, MCP 14); 90 (deck, MCP 24); 90, 85, 80 (deck, MCP 14); all four (deck, MCP 4) | reach setting |
| 95th male: the same | none | calculated none (wrapped, MCP 14; deck, MCP 24); 90 at two of three folds (deck, MCP 14); 90, 85, 80 (deck, MCP 4) | reach setting |
| 50th male: reach at which the gap is zero | 91 to 92 | calculated 79.7 to 81.8 (deck, MCP 14); 84.7 to 90.6 (deck, MCP 24); 93.4 to 95.7 (wrapped, MCP 14); 62 to 104 over MCP 4 to 24 and both fingertips | mm |
| 95th male: the same | 98 to 104 (v18's note: 97) | calculated 89.9 to 92.5 (deck, MCP 14); 94.8 to 101.8 (deck, MCP 24); 103.8 to 106.4 (wrapped, MCP 14); 72 to 116 over MCP 4 to 24 and both fingertips | mm |
| Gap change per mm less reach | 0.38 to 0.70 (from the claimed 50th male rows) | calculated 0.37 to 0.49 at MCP 14 | mm per mm |
| Gap, fingertip wrapped minus fingertip on the deck, same joint angles | not given | calculated 4.4 to 7.0, which is 13 to 15 mm of reach | mm |
| Heel posture, PIP at reach 90 / 85 / 80 / 75: 50th male | 64 / 71 / 76 / 81 | calculated 52.5 / 66.1 / 77.4 / 87.1 (crease on the table); 55.9 / 65.2 / 72.7 / 78.8 (heel pad at mid slope) | deg |
| The same: 95th male | 72 / 77 / 81.5 / 85.5 | calculated 71.7 / 81.1 / 89.3 / 96.6; 67.5 / 73.8 / 79.0 / 83.2 | deg |
| The same: 5th male | 52.5 / 62 / 69 / 76 | calculated short by 0.4 mm / 40.5 / 58.7 / 72.5; 34.0 / 50.0 / 61.4 / 70.3 | deg |
| The same: 5th female | 40.5 / 53 / 62.5 / 71 | calculated short by 6.7 mm / short by 2.1 mm / 32.5 / 55.1; short by 1.2 mm / 32.6 / 50.7 / 63.2 | deg |

**Verdict: partly.** The reaches, tail gaps and win travel are exact and the gap table reproduces within 4.9 mm, but
only for particular fingertip and knuckle choices; the limit drawn from it moves by one to three settings.

**Differences found.** The table is matched by a wrapped fingertip with MCP 14 or by a fingertip on the deck with MCP
24. With the fingertip on the deck and the brief's half-crimp MCP of 14 the 50th male touches at 90, 85 and 80 and the
95th at 90. The reach a hand wants moves 13 to 15 mm with the fingertip choice and 5 to 19 mm per 10 degrees of MCP,
against 5 mm between settings, so "90 is the limit for an average hand and too short for a large one" is one outcome
inside the model's spread. What holds: larger hand, larger gap (95th minus 50th 4 to 5 mm), about 0.4 mm of gap per mm
of reach, and no room for a longer setting. The reach is measured to the block's rear face; the palm bears on the
crest, 19.2 mm nearer. v16's hand study, which G-09 cites, is an earlier rigid proxy of the same kind and is not
independent support.

**Not settled by a simple model.** The knuckle angle and fingertip attitude a player adopts, and so which setting is
the limit for which hand. Gaps under about 5 mm, which palm soft tissue closes. PIP angles in the heel posture: mine
differ from the claim by up to 12 degrees for the 50th and 95th and up to 30 for the small hands.

**Not checked.** Real hands; the claim's own postures (its script was not read); E-06's palm_rear_y_mm 143 variant.
The measurement pass of `verify_M7.py` ran once, before its `--summary` pass (ranges and counts over the stored
numbers, no measurement) was added; it was not rerun after that edit.
