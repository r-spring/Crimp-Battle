## K-14 Tail hook: four first-layer wedges, a 3.7 mm leg and a 2.2 mm roof

**Effect claimed.** At a 1000 N pull the hook carries 245 to 740 N of uplift on the grip's first 0.65 mm. The lips peel at 7 to 17 MPa across layers, the outer legs bend at 11.5 to 25 MPa across layers and the groove roofs at 32 to 39 MPa in-plane, so the legs open, the lips whiten and peel and the tail rides up (S-03). The lip is three good first layers that the printer controls least, so the hook may catch late, shear or stop the grip releasing (P-07). Cluster severity: major.

**Test.** Every number in this section is calculated (`verify_C2.py` beside this file: arithmetic on `build.py` parameters and the cluster's given numbers; no mesh read, nothing sliced). Geometry taken as given: lip 11.0 mm long, 0.886 mm under the rail head, catch after 1.15 mm, leg 3.7 mm, roof 2.2 mm.

1. **Which front support applies: the sled's end, at all four settings, at nominal geometry.**
   - Seated, tooth 1's tip is on the notch floor (`index_notch_floor_z_mm` 13.0, build.py:51) and the legs are 0.2 mm above the deck (`hold_base_bottom_z_mm` 11.2 against `sled_deck_top_z_mm` 11.0, build.py:19-20). `tail_recess` (build.py:45-46, 155-159) leaves deck under the legs only at Y 46 to 55, so the only front bearing is the sled's end edge.
   - Rocking front-down about tooth 1's forward edge (local Y -19), the legs land on that edge after 0.2/(74 - hp): 0.48 / 0.60 / 0.82 / 1.27 degrees at settings 50 / 55 / 60 / 65. The hook's tail end, 26 mm behind the tooth edge, would need 1.15/26 = 2.53 degrees. The front lands first every time. The rock then continues about the sled's end to 1.55 / 1.72 / 1.93 / 2.21 degrees, which is C-06's table.
   - The hook catches before the front lands when (free lift at the tail end)/26 is less than (gap under the legs)/(74 - hp). With tooth 1 standing e proud of nominal, that is e > (1.15 d - 5.2)/(26 + d), d = 74 - hp: **0.45 / 0.37 / 0.27 / 0.15 mm**. At setting 65 the 0.15 mm is within what a supported underside commonly droops (judgement, not measured; tooth 1 prints on support, K-15).
   - That threshold is where the uplift starts to rise, not a step to the tooth-tip value. At the catch the legs are (0.2 + e) - d (1.15 - e)/26 above the deck, and the front lands again once the hook has given 26 (0.2 + e)/d - (1.15 - e) at the tail: zero at the threshold, then 2.1 / 2.4 / 2.9 / 3.9 mm of give per mm of extra proudness at settings 50 / 55 / 60 / 65. The hook does give (point 4), so the full 490 to 615 N needs tooth 1 proud by more than the threshold, by an amount the opening bracket cannot pin down.

2. **Uplift at 1000 N: 218 to 410 N, not up to 740 N.** R = F (z_f - 14)/(95 - hp). The lever from the sled's end to the hook centre is 45 / 40 / 35 / 30 mm, not "35 to 40". Finger line: S-03 takes Z 23.8 to 28.8, but the crimp face is flat only to Z 26.8 (2 mm top radius, build.py:199), so a resultant at 28.8 cannot happen. I use 23.8 (mid-face) to 26.3 and keep 28.8 as a bound.

   | Setting | Lever (mm) | R, z_f 23.8 to 26.3 (N) | R bound, z_f 28.8 (N) |
   |---|---|---|---|
   | 50 | 45 | 218 to 273 | 329 |
   | 55 | 40 | 245 to 308 | 370 |
   | 60 | 35 | 280 to 351 | 423 |
   | 65 | 30 | 327 to 410 | 493 |
   | tooth-tip case, any setting | 20 | 490 to 615 | 740 |

   S-03's "245 to 370 N" is setting 55 only. Friction on the tooth face helps: the tooth must slide 0.15 to 0.45 mm up the notch wall under the full pull, which takes mu F (74 - hp) off the couple. At mu 0.2 to 0.3, R falls to 58 to 167 N at setting 50 but only to 237 to 350 N at setting 65. No mu is sourced, so the verdict uses mu = 0.

3. **S-03's formulae.**
   - **Peel is not peel.** 7 to 17 MPa is R divided by the projected overlap (4 x 12 x 0.89 mm2). The rail presses down on the lip's top face and nothing above that strip is in tension, so the figure is the mean bearing pressure, compressive: 5.6 to 10.5 MPa on 39.0 mm2 in the lower case. The lip joins its leg sideways, on a vertical plane 0.87 x 11 mm per lip (38.3 mm2 in all), in shear through layers 1 to 4: 5.7 to 10.7 MPa. Each of those layers is the leg's own wall loops stepped out 0.27 mm; the fourth layer's 0.23 mm is an offset of the wall, not a separate bead narrower than a line (reasoned from the section; not sliced).
   - **The strip is not uniform.** In the loaded pose the grip is rocked 1.55 to 2.21 degrees, so when the tail end of a lip touches, its forward end is 11 x tan(rock) = 0.30 to 0.42 mm clear. The lips bear at their tail-end corners and spread forward only as the legs open and the corner crushes. S-03's 14.5 MPa bearing is a lower bound, and the short end of its 12 to 22 mm effective length L is the likelier one.
   - **Outer leg root (Z 16.6, across layers): S-03 left out the uplift's own moment.** Its 25 MPa is the wedge force times 5.1 mm: M = 0.73 V x 5.1 = 3.72 V per lip, V = R/4. But V acts at the lip, 2.59 mm inboard of the leg's centre line (contact centre 6.56 mm from the rail centre, leg centre 9.15 mm), and its moment has the same sign: M = V (0.733 x 5.075 + 2.593) = 6.32 V, 1.70 times S-03's. With the direct tension V/(3.7 L): **sigma = 0.76 R/L**.
   - **Groove roof corner (in-plane).** About the roof's mid-plane M = V (0.733 x 6.175 + 0.743) = 5.27 V, 1.42 times S-03's. With the wedge tension 0.733 V/(2.2 L): **sigma = 1.72 R/L**.

   | Setting | R (N) | Leg root, L 22 to 12 (MPa, across) | Roof corner, L 22 to 12 (MPa, in-plane) |
   |---|---|---|---|
   | 50 | 218 to 273 | 7.5 to 17.3 | 17.0 to 39.1 |
   | 55 | 245 to 308 | 8.5 to 19.5 | 19.1 to 44.1 |
   | 60 | 280 to 351 | 9.7 to 22.2 | 21.9 to 50.2 |
   | 65 | 327 to 410 | 11.3 to 25.9 | 25.5 to 58.7 |
   | tooth-tip case | 490 to 615 | 16.9 to 38.9 | 38.2 to 88.0 |

   **So the lower case still exceeds 9 MPa across layers**, everywhere except settings 50 and 55 with the finger line at mid-face and L = 22 mm (7.5 and 8.5 MPa). By S-03's own formula the lower case would read 4.0 to 13.9 MPa at the leg and 11.4 to 21.5 MPa at the roof (L 22). The corrected lower case lands in the band S-03 quoted for the upper case.
   - Flank friction of 0.3 would cut the wedge force by half and these two stresses by 28 and 45 percent (leg 0.55 R/L, roof 0.95 R/L). Not relied on.
   - All of these are bending stresses set against the brief's tensile strengths. The strength review's own table lists flexural 64 MPa in-plane and 48 MPa across layers, about twice as much; the corners at the leg root and roof are sharp (S-07), which works the other way. I keep 34 and 18.

4. **Legs opening.** Treating the outer leg as turning about the roof corner on a roof strip of length L: the lip moves out 0.0009 mm per newton of uplift (L 22, roof built in at the inner leg) to 0.0032 mm (L 12, both corners turning), E 1810 MPa. At R 218 to 410 N that is 0.20 to 1.31 mm against the 0.886 mm overlap; the overlap is gone at R = 280 to 990 N. The bracket is too wide to move the severity, and the 6.2 mm inner legs would pick up load as the outer ones open. It does show that the opening S-03 describes is the same order as the overlap at the service load.

5. **Pull at which a section reaches strength** (finger line 23.8 to 26.3, L 12 to 22):

   | Section and limit | Uplift at the limit | Pull, front on the sled's end | Same, setting 55 | Pull, front on tooth 1 |
   |---|---|---|---|---|
   | Roof corner, 34 MPa in-plane | 238 to 436 N | 580 to 2000 N | 770 to 1780 N | 390 to 890 N |
   | Outer leg root, 18 MPa across | 284 to 521 N | 690 to 2390 N | 920 to 2130 N | 460 to 1060 N |

   Contest forces are 250 to 400 N (untrained), 400 to 600 N (recreational climber), 650 to 900 N (elite), and the sled carries the weaker player's pull. With the front on the sled's end, untrained adults stay under every threshold, and a recreational climber reaches the bottom of the bracket only at setting 65. The 1000 N service load is inside the bracket at every setting and the 2000 N proof is at or past its top. If tooth 1 holds the grip off the deck, the bracket (390 to 890 N) sits inside ordinary contest forces.

6. **Print side (P-07).** Reasoned from the section and the cluster's slicer numbers; I ran no slice.
   - Release needs 0.706 mm of the 1.15 mm lift (build.py:400-404). The 0.444 mm left over is 0.61 mm of extra lip width through the 1.364 flank slope. First-layer compensation moves the lip edge 0.075 or 0.15 mm, so the catch comes 0.055 or 0.11 mm later; an uncompensated foot of that size brings it that much earlier. Neither comes near 0.61 mm. Only a support scar or blob can block the release, which needs support to land on the lips (P-07's own "supports on" slice), not squish or compensation.
   - Layer-1 overlap under the rail head is 0.75 mm as sliced (1.05 - 0.30) and 0.675 or 0.60 mm after compensation: an 8 to 17 percent change in an overlap that bears at one corner anyway.
   - The lip is on the bed, faces up and needs no support. Its bearing face is a stair of 0.2 x 0.27 mm steps.

**Threshold.** The governing number is the uplift R on the hook, R = F (z_f - 14)/(95 - hp) with the front on the sled's end. Outer leg root across layers = 0.76 R/L MPa: under 9 MPa only below R = 142 N (L 12) to 261 N (L 22); 18 MPa at R = 284 to 521 N. Roof corner in-plane = 1.72 R/L MPa: 17 MPa at R = 119 to 218 N; 34 MPa at R = 238 to 436 N. R at 1000 N is 218 to 410 N.
- In lever terms, which is what a re-measured pose gives (lever = front bearing to hook centre, R = 1000 (z_f - 14)/lever): at 1000 N the leg root is under 9 MPa only with a lever of at least 38 to 47 mm (L 22) or 69 to 87 mm (L 12), and the roof corner is under 34 MPa only with a lever of at least 22 to 28 mm (L 22) or 41 to 52 mm (L 12). The levers available are 45 / 40 / 35 / 30 mm at settings 50 / 55 / 60 / 65, and 20 mm in the tooth-tip case.
- The front lands on the sled's end before the hook catches as long as tooth 1 is less than 0.45 / 0.37 / 0.27 / 0.15 mm proud at settings 50 / 55 / 60 / 65. Past that the uplift starts to rise toward the tooth-tip value.
- The release is blocked only when a lip grows by 0.61 mm (0.44 mm of lift).

**Verdict: confirmed. Severity supported: major.**
- The strength claim follows in the lower case too: the smaller uplift is offset by the moment S-03 left out and by the corner bearing. At 1000 N the leg root is at 7.5 to 26 MPa across layers and the roof corner at 17 to 59 MPa in-plane, over both targets and at or near strength; the 2000 N proof fails.
- It is not shown to break at ordinary contest forces on a nominal print, so not critical. Past the tooth-1 thresholds above the uplift starts to rise toward the tooth-tip value, soonest at setting 65. With the full tooth-tip uplift the strength bracket (390 to 890 N) sits inside contest forces and the finding would be critical.
- Overstated inside the cluster: the "peel" of layers 1 to 3 (it is bearing pressure, and the lip is the leg's own wall), and P-07's blocked release (needs a 0.61 mm blob). The rating rests on the roof corner and the outer leg root, not on the lips.
- Fix type: more section and radii at the groove-roof corner and outer leg root (or a grip printed on its side, which puts the leg root in-plane), a lip that bears along its length in the rocked pose, and a front support that does not depend on tooth 1's printed length.

**Not checked.** No FEA, slice, print or pull test; the effective length along Y, the load share between inner and outer lips and both friction coefficients are bracketed, not solved; the measure skeptic's pose and section numbers were not seen.

## K-17 Grip body between the teeth and the crimp

**Effect claimed.** The hollow 80 x 7.6 mm base between tooth 1 and the crimp carries 10.0 to 12.5 N.m at 1000 N: +23 to +28 MPa on top at the crimp's sharp inner root and -36 to -46 MPa at the leg bottoms, against 34 MPa. The grip bows visibly, a crack can start at the root corner, the grip can take a permanent hog, and it fails the 2000 N proof (S-04). Cluster severity: major.

**Test.** Every number in this section is calculated (`verify_C2.py`).

1. **Section and arithmetic hold.** The dimensions in build.py:190-197 (a 31 x 2.8 mm channel roof, two 6.2 x 7.6 and two 3.7 x 7.6 mm legs, two 14.6 x 2.2 mm groove roofs) give A = 301.5 mm2, centroid Z 16.27, I = 1292 mm4, S-04's numbers. Per 1000 N, with M in N.m: top = 3.32 + 1.958 M, leg bottom = 3.32 - 3.924 M. M = 10.0 to 12.5 gives +23 to +28 and -36 to -46 MPa as claimed.

2. **The moment is the top of the range, not the range.** 10.0 to 12.5 N.m is F (z_f - 16.27) with z_f 26.3 to 28.8: the whole couple, with the finger resultant in the top quarter of the crimp.
   - Finger line. S-03 uses 23.8 to 28.8 for the same hold and the face is flat only to 26.8 (build.py:199). With 23.8 to 26.3 the full moment is 7.5 to 10.0 N.m.
   - "Full moment" needs the front support behind the section at local Y -7. In the governing pose (K-14, point 1) the support is the sled's end at local 55 - hp = +5 / 0 / -5 / -10, so the section carries 33/(95 - hp) of the couple: M = (z_f - 14) x share - 2.27.

   | Setting | Share of the couple | M (N.m) | Top (MPa) | Leg bottom (MPa) | Finger line that gives 17 MPa on top |
   |---|---|---|---|---|---|
   | 50 | 0.73 | 4.9 to 6.8 | 12.9 to 16.5 | -16.0 to -23.2 | Z 26.6 |
   | 55 | 0.83 | 5.8 to 7.9 | 14.7 to 18.7 | -19.5 to -27.6 | Z 25.2 |
   | 60 | 0.94 | 7.0 to 9.3 | 17.0 to 21.6 | -24.0 to -33.3 | Z 23.8 |
   | 65 | 1.00 | 7.5 to 10.0 | 18.1 to 23.0 | -26.2 to -36.0 | Z 23.3 |

   S-04's +23 to +28 MPa is the setting-65 row (or K-14's tooth-tip case, which gives the full moment at every setting) with the resultant between three-quarter height and the top edge. The crimp's finger face is beyond the sled's end only at setting 65 (Y 58 against 55); at setting 60 it is 2 mm inside. S-04's "35 to 50 percent less at setting 50" is 33 percent less moment and 28 percent less stress here.

3. **Nothing in this section reaches strength at 1000 N.**
   - Top tension reaches 34 MPa at a pull of 1480 to 2630 N (1220 N at the z_f 28.8 bound). At 400 / 600 / 900 N it is 5 to 9 / 8 to 14 / 12 to 21 MPa.
   - The -36 to -46 MPa is compression set against a tensile strength. Compression does not open a bead or a layer bond. The nearest figure in the strength review's table is the 47 MPa tensile yield (Prusament), used here as a stand-in for compressive yield; on that figure the leg bottoms yield at 1300 N or more (47/36.0). "Compression is past strength" does not follow.
   - Proof load: at 2000 N the top is 26 to 46 MPa and the leg bottoms -32 to -72 MPa. It fails at settings 60 and 65, and at 55 with a high finger line.

4. **The bow is small.** Integrating M/(E I) from the hook to the crimp root (E 1810 MPa), the base hogs 0.18 to 0.36 mm over 33 mm and the crimp turns 2.2 to 4.8 degrees at 1000 N; 0.11 to 0.22 mm and 1.3 to 2.9 degrees at 600 N; 0.07 to 0.15 mm and 0.9 to 1.9 degrees at 400 N. A hog of 0.1 to 0.2 mm is not visible. The turn is about the size of the 1.55 to 2.21 degree rigid rock the grip makes before the hook catches (less than it at 400 N, about equal at 600 N), so a player sees the crimp tip forward a few degrees, not a bow.

5. **The corner is sharp.** The crimp's 0.5 mm root fillets (build.py:199) start at Z 18.5, 0.3 mm inside the base, so the finger face meets the top at a sharp corner (the face is at local Y -6.96 at Z 18.8, a 0.04 mm undercut). The same corner carries 2.0 to 2.9 MPa across layers from the crimp's own bending. The nominal top tension passes S-08's 12 to 14 MPa allowable for 2 x 10^3 to 10^4 cycles at pulls above 520 to 770 N at setting 65 and 730 to 1090 N at setting 50. A fatigue crack there is plausible for strong players at the short reaches over many rounds, and not for untrained adults. Permanent set needs yield, which on that figure starts above 1300 N.

6. A and I assume a solid print (the strength review asks for 8 walls and 100 percent infill in the grips). With sparse infill in the 3.7 and 6.2 mm legs the stresses rise.

**Threshold.** Top tension at the crimp root = F/A + M c_top/I, with A = 301.5 mm2, c_top = 18.8 - 16.27 = 2.53 mm, I = 1292 mm4 and M the body moment at local Y -7: 3.32 + 1.958 M MPa per 1000 N, M in N.m. It reaches the 17 MPa target at M = 7.0 N.m per 1000 N and 34 MPa at 15.7 N.m. M is 4.9 to 6.8 at setting 50, 5.8 to 7.9 at 55, 7.0 to 9.3 at 60 and 7.5 to 10.0 at 65. As a pull: 34 MPa on top at 1480 N or more.

**Verdict: overstated. Severity supported: major, at its low end.**
- The stress is +13 to +23 MPa, not +23 to +28: 0.4 to 0.7 of strength. It is over the 17 MPa target only at settings 60 and 65, by up to 35 percent, and at setting 55 only with the finger line above Z 25.2.
- The compression is not past any strength that applies to compression, the bow is 0.4 mm or less, and no section reaches strength at 1000 N or at any contest force.
- What is left is a miss of the v19 target and of the 2000 N proof at the two short reaches, with a sharp corner at the peak tension. That needs a radius and a pull test, which is why it stays major and not minor.
- Fix type: a radius at the crimp's finger-face root; more depth only if the 17 MPa target must hold at settings 60 and 65.

**Not checked.** No FEA and no stress concentration factor at the root corner; sparse-infill section properties; where the finger resultant really sits on the crimp; the measure skeptic's section numbers were not seen.
