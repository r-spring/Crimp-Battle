## K-35 The pocket between each crimp and its palm wall closes flat to 0 mm at the win stop

**Claim as understood.** At each reach setting the gap between the grip's terminal face and the palm inner wall runs from 54.8 / 49.8 / 44.8 / 39.8 mm (sled centred) to 0 at the win stop, where 879.52 mm2 of flat grip face lies on flat wall. The pocket is 82.5 mm wide between the lips and 23.8 mm deep, the crimp top stops 3 mm below the top of the wall's flat, and only a hand that stays hooked over the bar is clear of the closing faces.

**Method.** `verify_M6.py K-35` on v18's five assembly STLs, both players. The stop is found twice. Planes: the grip's outermost flat face looking at its own player, and the nearest frame face that looks back at it and overlaps it in the XZ view; gap = wall Y minus face Y (the face moves with the setting), and the flat contact is the intersection of the two outlines. Solids: sled and both grips moved 0.001 mm short of that travel (all 16 pairs of settings) and 0.1 mm past it, intersected with both frame halves. Pocket width is read from the frame's inner side faces at the middle of the gap, depth from the level face under it. The win travel in model.json equals the measured gap to 0.0001 mm. Hand side: brief lines 77, 78 and 82 against those sizes; a hooked finger is taken to pass over the bar top and nothing more is modelled. Cells that say calculated are arithmetic on measured values.

| quantity | claimed | measured | unit |
|---|---|---|---|
| palm inner wall plane, both ends (`palm_front_y_mm`, build.py:68) | Y 111.787 | Y -111.787 and +111.787 | mm |
| gap, grip terminal face to palm wall, sled centred, reach 90 / 85 / 80 / 75 (`win_travel`, build.py:75) | 54.787 / 49.787 / 44.787 / 39.787 | 54.787 / 49.787 / 44.787 / 39.787 | mm |
| the same gap at the win stop (typed as `palm_clearance=0.0` at build.py:562) | 0.0002 | 0.000 | mm |
| overlap of sled and both grips with the frame 0.001 mm short of the stop, all 16 pairs of settings, both players | 0.000 (M-11) | 0.000 | mm3 |
| travel spent with the gap between 25 and 0, every setting | 25.0 | calculated, 46 / 50 / 56 / 63 percent of the win travel: 25.0 | mm |
| flat face that meets flat wall at the stop (the two outlines intersected) | 879.52 | 879.52 | mm2 |
| its upper part, the bar's flat strip (bar profile typed at build.py:199 and build.py:200) | 78 x 7.8 mm at Z 19.0 to 26.8 | 78.0 x 7.8 mm at Z 19.0 to 26.8, 608.40 mm2 | - |
| its lower part, the grip base face (Z 11.2 to 18.8) | 271.1 | 271.12 | mm2 |
| contact by the volume method: overlap 0.1 mm past the stop, divided by 0.1 | 930 (M-11) | at every setting: 930.41 | mm2 |
| pocket width between the guide lips (`channel_upper_width_mm`, build.py:16) | 82.545 | 82.545 | mm |
| pocket width below the lips (`channel_lower_width_mm`, build.py:16) | 92.738 | 92.738 | mm |
| pocket side walls above the guide tops (Z 16) | open at the top | none: above Z 16 the pocket is open at both sides as well as at the top | - |
| pocket depth, crimp top to channel floor (`crimp_top_z_mm`, build.py:22; `floor_thickness_mm`, build.py:16) | 23.8 (Z 28.8 to Z 5) | Z 28.8 to Z 5.0: 23.8 | mm |
| crimp top below the top of the wall's flat | 3.0 | wall flat ends at Z 31.8: 3.0 | mm |
| crimp top below the palm crest (`crimp_to_palm_height_difference_mm`, build.py:64) | 5.0 | crest at Z 33.8, Y 113.787: 5.0 | mm |
| sled end to backup stop at the win, reach 90 / 85 / 80 / 75 (`backup_stop_clearance_mm`, build.py:17, plus the 5 mm setting pitch) | 0.5 / 5.5 / 10.5 / 15.5 | 0.5 / 5.5 / 10.5 / 15.5 | mm |
| bar width (`crimp_width_mm`, build.py:22) | 78 | 78.0 | mm |
| what can enter the pocket at the start (brief lines 77, 78, 82) | finger 16.5 to 20.4 mm broad, pad 14 to 18 mm thick, thumb joint 22 to 26 mm broad | calculated: each is smaller than the smallest start gap (39.787 mm), the width between the lips and the depth, so each fits; each is thicker than 4 mm, so each is caught before the stop | - |
| a finger hooked over the bar | 0.0 mm3 of hand proxy between the faces; lowest skin 4.2 to 16.4 mm above the crimp top | geometry only, proxy not rerun: it crosses the gap at or above the bar top (Z 28.8), 2.0 mm above the top of the flat band (Z 26.8), so it is over the closing faces, not between them. The wall stands 5.0 mm above the crimp top, so skin lower than that over the gap meets the wall's top round as the gap closes | - |
| win travel with a 25 mm stop nose, reach 90 / 85 / 80 / 75 | 29.8 / 24.8 / 19.8 / 14.8 | calculated: 29.787 / 24.787 / 19.787 / 14.787 | mm |
| win travel with a 20 mm stop nose | 34.8 / 29.8 / 24.8 / 19.8 | calculated: 34.787 / 29.787 / 24.787 / 19.787 | mm |
| sled left in the loser's half at a win, 25 mm nose | 25.2 to 40.2 | calculated: 25.2 to 40.2 | mm |
| flat stop left with a nose at deck height | about 580 mm2 | calculated from the measured base face (76.0 x 7.6 mm): 577.6 mm2 if the nose end is solid, 271.12 mm2 if it keeps the present slots; the bar's 608.40 mm2 strip then stops 25 or 20 mm short of the wall | - |

**Verdict: confirmed.** Every stated dimension reproduces on the meshes to 0.001 mm at both ends: the grip face and the palm wall are flat and coplanar at the stop over 879.52 mm2 with nothing else touching first, and the gap closes from 39.8 to 54.8 mm down to 0. By geometry a finger hooked over the bar is above the closing faces, not between them.

**Not checked.** The 48-posture hand proxy and its four-finger spans were not rerun; no nose grip was modelled (its travel and stop area are arithmetic); the 351 to 576 N and the energies are the brief's and the reviewer's figures, not measured.

## K-39 Only the players' palms hold the device down: no feet, slides at 41 to 83 N with both palms pressing, tips when one palm comes off

**Claim as understood.** The underside is one flat face at Z = 0 (17,483.9 and 17,162.0 mm2) with no recess for a pad, and the device weighs at most 689.9 g. On an assumed friction of 0.2 to 0.4 it slides at 41 to 83 N with both palms pressing 100 N each, and an upward pull of 31 to 38 N at the crimp rocks it when only the puller's palm is on it.

**Method.** `verify_M6.py K-39`. Flat area: the faces of each frame's print STL that lie at Z = 0 and face straight down, summed. Downward faces between Z 0.05 and 4.9 are counted two ways, level ones (a recess ceiling) and sloped ones. Mass = STL volume x 1.27 g/cm3. Lever arms from the assembly STLs: the outermost Y of the Z = 0 faces, the palm wall plane, the crest line (highest vertices) and the bar's flat face that looks at the opponent. Statics, calculated: rigid device, vertical forces only, the table can only push up. An end leaves the table when the upward pull F at Y_F reaches F (Y_F - Y_p) = W (Y_cg - Y_p) + sum of P_i (Y_i - Y_p), with the pivot Y_p at the other end of the footprint; both ends are tried and the smaller F governs. F is taken on the finger face at settings 50 and 65. Sliding force = friction x (W + palm loads). Pad pockets: E-07's five rectangles intersected with the measured Z = 0 outline; the first layer is taken as the section at Z 0.1.

| quantity | claimed | measured | unit |
|---|---|---|---|
| flat area at Z = 0, half A | 17,483.9 | 17,483.9 | mm2 |
| flat area at Z = 0, half B | 17,162.0 | 17,162.0 | mm2 |
| level downward faces between Z 0.05 and 4.9 (a recess ceiling) | none | 0 in the two halves; the lowest level downward face above the bed is at Z 9.9 | - |
| sloped downward faces in that band | none, as worded | 801 (A) and 802 (B) facets, 1,190.8 mm2 each half, Z 0.03 to 2.0, all at absolute X of 55 or more: the rounded lower edges of the thumb walls, braces and roots (`rounded_block` typed at build.py:127, build.py:129 and build.py:131 with radii 1.5, 2 and 2). They are edge rounds, not recesses | - |
| mass at 1.27 g/cm3: half A / half B / sled / grip / grip | 264.6 / 256.8 / 100.5 / 34.0 / 34.0 | 264.56 / 256.80 / 100.50 / 33.98 / 33.98 | g |
| volume: half A / half B / sled / grip / grip | not stated | 208,316.8 / 202,201.5 / 79,133.7 / 26,759.7 / 26,759.7 | mm3 |
| whole device | 689.9 g, 6.77 N | 689.83 g (689.9 g as the sum of the rounded parts), 6.765 N | - |
| centre of gravity, sled centred, grips at 55 | not stated (taken at the centre) | Y -0.002, Z 9.69 | mm |
| ends of the footprint, the outermost flat contact (`frame_length_mm`, build.py:15; floor typed at build.py:106) | Y +/-133 | Y -133.0 and +133.0 | mm |
| palm block (`palm_front_y_mm`, build.py:68; `palm_rear_y_mm`, build.py:26) | Y 111.787 to 133 | front wall plane Y 111.787, crest line Y 113.787 (Z 33.8), rear Y 133.0 | mm |
| crimp finger face (where the pull is applied) | flat from Z 19.0 to 26.8 | flat from Z 19.0 to 26.8, at hold centre minus 7.0: Y 43 to 58 over the four settings | mm |
| slides with no palm on it (friction 0.2 to 0.4) | 1.4 to 2.7 | calculated: 1.35 to 2.71 | N |
| slides with both palms pressing 100 N each | 41 to 83 | calculated: 41.35 to 82.71 | N |
| upward pull that lifts the puller's own end, no palm | 4.7 to 5.1 | calculated: 4.71 to 5.11 | N |
| upward pull that carries the whole device | 6.8 | calculated: 6.765 | N |
| only the puller's palm, 100 N: upward pull that raises the opponent's end | 31 to 38 | calculated: 31.35 to 37.61 N with the palm load on the crest line; 21.78 to 26.14 N at the middle of the block; 10.00 to 12.00 N at the rear edge; 33.57 to 40.28 N at the front wall plane | - |
| that pull as an angle above level, 400 N | 4.5 to 5.4 | calculated: 4.48 to 5.37 with the palm load on the crest line; at the middle of the block 3.12 to 3.74 | deg |
| both palms 100 N: upward pull that lifts the puller's end | 144 to 156 | calculated, the same wherever the two palm loads sit as long as they mirror each other: 143.98 to 156.25 | N |
| that pull as an angle above level, 400 N | 20 to 21 | calculated: 21.10 to 22.99 if 400 N is the whole pull (asin); if 400 N is its level part (atan) 19.80 to 21.34 | deg |
| both palms 190 N | 269 to 292 | calculated: 269.32 to 292.27 | N |
| the five pad pockets of each half | 2,520 mm2, about 14 percent of the flat contact | 2,520.0 mm2: 14.4 percent of half A, 14.7 percent of half B; all five lie wholly on the flat face | - |
| rim left on each side of the 6 mm strip under a thumb wall | 2 mm (E-07); about 1.0 mm (consolidator) | on the exactly flat face (7.0 wide, Y 124.5 to 131.5) 0.50; in the section at Z 0.1 (8.05 wide) 1.03 | mm |
| smallest rim of the other pockets | 3 mm or more; 4 mm clear of the tooth sockets | palm strip 5.0; seam pads 6.0 in half A and, to the tooth socket in half B, 3.8 | mm |
| section area at Z 0.1, half A and half B (what a 0.2 mm first layer covers) | 17,768 and 17,446 (P-08, slicer) | 17,768.2 and 17,446.3 | mm2 |
| sliding force with both palms at 100 N on pads at the brief's friction of 0.9 to 1.4 (line 266) | not stated | calculated, no friction measured: 186 to 289 | N |

**Verdict: confirmed.** Flat areas, masses and lever arms reproduce, and statics redone from them give the same sliding and lifting forces. The one-palm 31 to 38 N holds only with the palm load on the crest line, its most favourable place; it is 22 to 26 N with the load at the middle of the block, so the device tips at least as easily as claimed.

**Not checked.** No friction, palm force or pad was measured; horizontal forces, the play of grip and sled and anything dynamic are outside this vertical-force statics; the clamp tab was not looked at.

## K-41 Nothing shows which reach setting a grip is on; a grip between notches or past the last one is not latched

**Claim as understood.** Two teeth and six notches give exactly four latched positions (hold centre 50 / 55 / 60 / 65). Past 65 the rib and rails run on to Y 54 with no notch and no stop, so a grip can sit unlatched anywhere from 65 to 88, tilted 5.7 degrees with its front 4.7 mm high while a tooth rides the rib, and slides 17 to 40 mm to the palm wall on the first pull. No part carries a setting mark and the file header still names 90 / 80 / 70 / 60.

**Method.** `verify_M6.py K-41` on the sled and player B's grip from the assembly STLs (A is the mirror image). Notches, lands and rails from the sled's level up-facing faces; teeth and hook lips from the grip's faces. Flat scan: the grip at its seated height moved along the rails from hold centre 48.5 to 105 in 0.05 mm steps; a position is clear when its overlap with the sled is under 0.01 mm3; a seat is a clear run blocked at both ends, and its bearing is the overlap 0.1 mm past the end divided by 0.1. Poses: at hold centres 52.5 (both teeth on rib lands), 70 (2 mm tooth on the rib) and 80 (1 mm tooth on the rib) every combination of tilt (-3 to 14 degrees in 0.05 steps, about the X axis through local Y -40, Z 15.5) and lift (-1.2 to 2.6 mm in 0.02 steps) is tested for overlap with the sled. Rest = the clear pose with the lowest centre of mass (gravity only, no friction). Tail held = lift fixed at 0, the pivot that build.py:400 to build.py:407 and both reviews assume. Lifts are read at the front lower edge (local Y +7), the crimp top centre (0) and the finger face top (-7). Because the flat scan turned up a seat the claim does not have, `verify_M6.py K-41b` repeats the pose search there (hold centre 75.1, tilt -8 to 4 degrees) and at setting 65, takes the rest attitude and slides the grip outboard in it until it is blocked. Marks: every level up-facing face of all five parts by height, pieces and holes, and build.py read for any other feature.

| quantity | claimed | measured | unit |
|---|---|---|---|
| notches in the sled rib, each half (Y; `index_positions_mm`, build.py:40) | 20 to 45 in 5 mm steps | each 2.5 wide, floor Z 13.0, rib top Z 15.0; centres 20 / 25 / 30 / 35 / 40 / 45 | mm |
| teeth on the grip (local Y; `index_teeth_local_y_mm` and `index_tooth_heights_mm`, build.py:49; `index_tooth_width_mm`, build.py:50) | -20 and -30 | bottoms at Z 13.0 and Z 14.0, each 30 wide: -21 to -19 and -31 to -29 | mm |
| end of the rib and of the rails (typed as 54 at build.py:176 and build.py:175) | Y 54, no notch and no stop beyond the last notch | nothing stands above the rib top (Z 15.0) or the rail tops (Z 15.5) between Y 46.25 and the sled end at Y 55.0; rib ends at Y 54.0, rails at Y 54.0 | mm |
| positions where the grip lies flat and is blocked both ways (hold centre) | exactly four: 50 / 55 / 60 / 65 | five: 49.75 to 50.25; 54.75 to 55.25; 59.75 to 60.25; 64.75 to 65.25; 75.00 to 75.25 | mm |
| bearing that blocks the pull at each of those seats (overlap 0.1 mm outboard, divided by 0.1) | 90 at each setting (v18) | 90.0 / 90.0 / 90.0 / 90.0 / 30.0 | mm2 |
| the fifth seat, hold centre 75 (reach 65 mm) | not in the claim, which has nothing latched from 65 to 88 | the 1 mm tooth sits in the last notch and the 2 mm tooth hangs 0 to 0.25 mm past the rib end; blocked inboard on 60 mm2; tail hook 11.0 mm on the rails, the same as at the four settings. It follows from the last entry of `index_positions_mm`, 45 (build.py:40), the teeth at `index_teeth_local_y_mm` -30 and -20 with `index_tooth_width_mm` 2 (build.py:49, build.py:50) and the rib end typed as 54 at build.py:176: 45 + 30 = 75 and 54 + 21 = 75 | - |
| the fifth seat with the grip resting under its own weight (measured at hold centre 75.1) | not stated | centre of mass 8.7 mm past the sled end, so the grip rests 2.1 degrees nose down, front edge 1.18 mm low; at 75.1 it is the 2 mm tooth meeting the rib end (0.001 mm of inboard travel left) that stops the droop. The 1 mm tooth is still 0.86 mm deep in its notch and blocks the pull on 23.0 mm2. Setting 65 treated the same way: 1.3 degrees nose down, blocked on 69.8 mm2 | - |
| the fifth seat at its outboard limit 75.25, where a pull holds the grip and the 2 mm tooth is clear of the rib end | not stated | not measured. Calculated: the nose can drop until the hook lips catch (1.155 mm at local Y -45), pivoting on the sled end with the 0.2 mm under the base taken up: about 3.1 degrees, the 1 mm tooth about 0.72 mm deep, about 22 mm2 | - |
| a tooth rides on the rib top (hold centre) | 65 to 84 | with the 2 mm tooth 65.25 to 75.00; with the 1 mm tooth 75.25 to 85.00 | mm |
| grip lies flat with no tooth engaged (hold centre) | part of 65 to 88 | outward from 85.0 | mm |
| hook lips on the grip (local Y). `hook_local_y0_mm` is -46 (build.py:43) but the base starts at `hold_tail_inner_y_mm` -45 (build.py:21, built at build.py:190); the 12.0 at build.py:524 is computed from the parameters, not from the solid | -46 to -34, 12.0 long (v18) | -45.0 to -34.0, length 11.0 | mm |
| tail fully hooked up to hold centre | 88 | 88.0 | mm |
| hook leaves the rails at hold centre | 100, with 4 mm on at 96 (M-12) | 99.0; lip still under the rails at 96 / 98 / 98.9 / 99.1: 3.0 / 1.0 / 0.1 / 0.0 | mm |
| palm wall as a hold centre, sled centred | 104.8 | 104.787 | mm |
| slide left for an unlatched grip past 65 | 17 to 40 | calculated: 16.8 to 39.8 to the wall; a grip left between 65.25 and 75.00 meets the fifth seat first, after at most 9.75 | mm |
| gap, grip tail to centre bridge, settings 50 / 55 / 60 / 65 | 1.0 / 6.0 / 11.0 / 16.0 | 1.0 / 6.0 / 11.0 / 16.0 | mm |
| least tilt that clears both teeth with the tail held on the hook centre | 6.3 (M-12); 5.7 as the resting tilt (E-10); 6.71 as the release tilt (`release_deg`, build.py:401) | 6.30 | deg |
| lift at that tilt: front lower edge / crimp top centre / finger face top | 5.2 at the terminal face, 4.4 at the crimp centre (M-12) | 5.18 / 4.31 / 3.54 | mm |
| the same three lifts at v18's release tilt of 6.711 degrees | 5.5 at the front, 3.9 at the bar (E-10) | calculated: 5.52 / 4.58 / 3.77 | mm |
| least front lift that frees both teeth when the tail is free to move in the hook | 5.5 (E-10); 5.2 (M-12) | at 3.75 degrees with the hook lips caught: 3.84 | mm |
| resting attitude with the 2 mm tooth on the rib (between notches, and from 65.25 to 75) | 5.7 degrees, front edge 4.7 mm high | free: 3.75 degrees, front edge 3.84 mm high; with the tail held on the hook centre 6.0 to 6.3 degrees, 4.94 to 5.18 mm | - |
| resting attitude with only the 1 mm tooth on the rib (75.25 to 85, measured at 80) | 5.7 degrees, front edge 4.7 mm high, up to 84 | free: 0.5 degrees nose down, front edge 0.69 mm high, tail 1.14 mm high | - |
| largest tilt before the hook jams, and the rise of the 2 mm tooth there | about 4 mm (E-10) | 11.0 to 11.4 degrees; 3.8 to 3.9 mm | - |
| lift before the hook lips catch | 1.2 (v18, in 0.1 mm steps, build.py:484) | 1.155 | mm |
| setting marks on any part | none | none: the guide wall tops (Z 16) are 2 plain faces per half, 1,560.99 mm2 each, 0 holes; of all level up-facing faces only 3 are under 50 mm2: the sled centre line, 36.0 x 0.7 mm at Z 19.1, and on each grip a 0.04 mm sliver where the bar meets the base | - |
| stale text | build.py:2 names 90/80/70/60 mm; build.py:38 says "10 mm fit settings" | as claimed; model.json carries the same string in `reach_revision_status`; build.py:547 gives 90/85/80/75 | - |

**Verdict: partly.** Notches, teeth, rib end, tail gaps, the stale text and the absence of any setting mark are as claimed. But the meshes hold a fifth seat at hold centre 75.00 to 75.25 (reach 65 mm) carried by the 1 mm tooth alone on 30 mm2 (23 mm2 once the grip droops), so 'nothing latched from 65 to 88' and 'never seats' are not exact; and a free unlatched grip rests at 3.75 degrees with its front 3.8 mm up, or almost level and 0.7 mm up beyond 75, not at 5.7 degrees and 4.7 mm.

**Not checked.** Whether a sliding grip really drops into the fifth seat or the next notch under a pull, and whether a print keeps the 0.25 mm window; the fifth seat fully drooped at its outboard limit (75.25) is calculated, not measured; friction, sideways play and the frame were left out of the pose search; only player B's grip was measured.
