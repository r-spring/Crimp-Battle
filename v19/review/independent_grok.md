# Crimp Battle v18, independent review (Grok)

3 critical, 6 major, 2 minor.
The grip teeth are islands in mid-air, so the lock will not print.
Each guide lip is a 5.1 mm horizontal shelf, 0.5 mm above the sled, so it will sag and jam.
The seam bosses close the sled's running gap from 0.50 mm to 0.13 mm, so the sled will bind at the seam.
Fix those three before worrying about the rest.

Measurements are from the exported STLs in `v18/assembly` and `v18/print`, read with trimesh and manifold3d. The script is [C:/Users/rober/Documents/3D Designs/Crimp Battle/.entomatical/wt/705b93/v19/review/grok/measure_v18.py](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/.entomatical/wt/705b93/v19/review/grok/measure_v18.py) and the numbers are in [C:/Users/rober/Documents/3D Designs/Crimp Battle/.entomatical/wt/705b93/v19/review/grok/measure_v18_results.json](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/.entomatical/wt/705b93/v19/review/grok/measure_v18_results.json). Line numbers are [C:/Users/rober/Documents/3D Designs/Crimp Battle/v18/cad/build.py](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py). `checks.json` was not used as evidence.

## G-01 Grip teeth are floating islands

**Severity**: critical

**Where**: grip lock, [build.py:148](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L148) and [build.py:196](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L196). Print copy does not flip the grip ([build.py:234](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L234)).

**Evidence**: On grip B, a horizontal slice at z=13.5 mm is five separate pieces. One is a 30 by 2 mm island (60 mm²) at x=±15, y=34 to 36, which is the tall tooth. At z=14.5 mm there are two such islands (y=24 to 26 and y=34 to 36). At z=12.5 mm neither island exists, and at z=16.5 mm they have joined the roof. The channel walls are at x=±15.5, so each tooth misses the wall by 0.5 mm. The roof that finally connects them spans that 31 mm channel. The print mesh is only translated: extent z is 17.6 mm, which is 28.8−11.2. The tooth bottoms (assembly z=13 and 14) therefore sit 1.8 mm and 2.8 mm above the bed. The print mesh has 3130 mm² of downward faces within 20° of horizontal. The print note at [build.py:557](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L557) says the teeth are 2.5 and 1.25 mm tall and are the first layers. The mesh has 2.0 and 1.0 mm teeth hanging from the roof.

**Effect on a PETG prototype**: With supports off, as the print note asks, the slicer has nothing to hold those islands. Supports in the channel will weld to a 1–2 mm tooth and tear it off. Either way the lock is not there.

**Fix**: Stand the teeth on the sled rib instead of hanging them from the grip. Pins 2.0 mm and 1.0 mm tall, 2.0 mm in Y, 30 mm in X, the short one nearer the hook, with the same 0.25 mm fit. Cut the matching slots through the grip, open at the bottom, and cut the central channel up through the top of the cartridge so there is no 31 mm bridge. Cost: the tilt angle has to be checked again. The notch also leaves the sled's top flange, which is the 28.4 MPa section in G-07.

## G-02 Guide lips are unsupported horizontal shelves

**Severity**: critical

**Where**: frame channel lips, [build.py:109](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L109).

**Evidence**: Section through frame A at y=−40 and y=−70. The inner wall is x=46.369 mm from z=6.0 through z=9.7, then jumps to x=41.272 mm at z=10.2 and stays there up to z=15.5. The shelf sticks out 5.10 mm with a square corner. A point at (43, 8) is air; (43, 12) is material. Each print mesh has 1112 mm² of downward faces within 20° of horizontal, which is that shelf. The sled flange in the same sections ends at x=45.869 and is still present at z=9.3, under a lip that starts at z=9.9 ([build.py:19](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L19)). Air under the lip is 0.50 mm.

**Effect on a PETG prototype**: A 5 mm cantilever droops. Half a millimetre of sag closes the gap and the sled either will not go in or will not slide. Support under the lip is the sliding surface.

**Fix**: There is no room to chamfer inside the 0.50 mm gap, so lower the sled flange first. Drop the sled base top from 9.4 mm to 7.4 mm. Replace the sharp lip with a 45° slope from the channel wall (x=46.4 at z=7.6) up to a 1.5 mm flat at the current inner edge. The flange is still wider than the opening, so the sled stays captured. Cost: the flange is 2 mm shorter, and the guide wall is no longer one vertical plane.

## G-03 Seam bosses pinch the sled

**Severity**: critical

**Where**: seam boss, [build.py:59](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L59) and [build.py:136](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L136).

**Evidence**: Sections at y=2, 8 and 16 mm, both sides, through the sled flange (z=5.5 to 9.3). The flange ends at x=±45.869. The boss face is at x=±46.000. The gap is 0.131 mm on all six cuts, and the solids do not overlap. Away from the boss the channel wall is at x=46.369, so the designed side gap is 0.500 mm. The boss starts at x=46 and steals 0.369 mm of the channel for the 36 mm it spans (|y|<18).

**Effect on a PETG prototype**: Every stroke runs the flange through that neck. 0.13 mm is inside what a 0.4 mm nozzle holds on PETG. The sled will bind or stop at the seam.

**Fix**: Move `seam_boss_x_mm` from [46, 70] to [47.2, 70]. The channel wall at 46.37 becomes the flange guide again, and the 0.50 mm gap comes back. The tooth, centred at x=58 with a 4 mm half-neck, still has about 7 mm of boss inside it. Cost: 1.2 mm less boss. Do not widen the tooth to make up for it.

## G-04 The frame only opens with the grips off, and the park gap is 0.29 mm

**Severity**: major

**Where**: backup stop and seam, [build.py:83](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L83). The open instructions are [build.py:549](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L549) and the assembly order is [build.py:550](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L550).

**Evidence**: Frame B's backup stop is the low face at y=110.287 mm (6 triangles, z about 6.6 to 10). The sled is 110.000 mm long. Parked against that stop, its other end is at y=+0.287 mm. Bare, that sled overlaps neither half (0 mm³), and lifting frame A off it overlaps nothing at 0.5, 2 and 10 mm. So the bare sled does park and the halves do lift, by 0.29 mm. With a grip on the sled the palm stops the travel first. Palm wall at y=111.787. At hold 50 the parked grip overlaps frame B by 489 mm³; at the default hold 55, by 5867 mm³; at hold 65, by 13217 mm³. The 90 mm reach hits the palm 0.50 mm before the sled reaches the stop. The published order says to hook the grips on, then park the sled, and to open by parking and then lifting, and only then to slide a grip off.

**Effect on a PETG prototype**: Following the sheet, the sled stops on the palm and still crosses the seam, and the half will not lift. Done in the right order it can, but 0.29 mm of clearance will disappear if the sled prints 0.3 mm long.

**Fix**: Shorten `sled_length_mm` from 110 to 106 and `dovetail_end_y_mm` from 54 to 52, and end the rib at 52 too. The stop formula then leaves about 2.3 mm of seam clearance instead of 0.29. Rewrite the order: slide both grips off, park the bare sled, lower or lift the half, then put the grips back through the open top. Cost: 4 mm less rail. The hooks still land on it (they sit between y=4 and y=31). Taking the grips off remains required at the 85, 80 and 75 mm reaches, because those stop the sled earlier.

## G-05 Seam-tooth clearance is 0.10 mm at the wide end

**Severity**: major

**Where**: seam teeth, [build.py:90](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L90). `seam_fit_mm` is 0.2 at [build.py:63](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L63).

**Evidence**: Closed, the halves overlap 0 mm³. Pulled apart along Y, overlap is 0 at 0.2 mm, 6.0 mm³ at 0.3 mm, and 258 mm³ at 2.0 mm. They do lock, and the slack is about 0.25 mm, close to the 0.3 mm in DESIGN_DECISIONS. The flank gap is not the stated 0.2 mm. In the tooth window, the gap between the solids is 0.173 mm at y=0.2 and 0.104 mm at y=5.9, same on the left and the right. `seam_teeth` adds `clear` to the corner coordinates, which does not offset the wall by a constant amount. The wide end is also the end that includes the floor, so it is the first layers.

**Effect on a PETG prototype**: Elephant's foot on a 0.10 mm gap welds the tooth in the socket, or the tooth will not enter. The halves then will not mesh.

**Fix**: Build the socket by moving each flank out 0.30 mm along its normal, not by adding 0.2 mm to the corners. Chamfer the bottom 0.4 mm of the tooth so the first layer is not the fitting surface. Slack will grow toward about 0.5 mm. That is the same kind of slack the notes already accept. Do not widen the head; G-03 has already used the boss width.

## G-06 Dovetail flanks are 36 degrees, with 0.30 mm to spare

**Severity**: major

**Where**: sled rails [build.py:166](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L166), grip slot [build.py:193](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L193).

**Evidence**: Section at y=15 (hook) and y=40 (plain slot), grip B at its exported hold. At z=13, 14 and 15.2 the rail runs x=22.0 to 36.0 and the grip wall is at x=21.7 and x=36.3. Gap is 0.30 mm per side, both places, and the solids do not overlap. From z=11.4 to z=13.0 the half-width grows from 4.82 mm to 7.00 mm over 1.6 mm of height, which is 36° from horizontal. The sled print mesh has 1353 mm² of downward faces between 35° and 45°. Above the rail the grip roof is at z=16.6 and the rail top is z=15.5, so the 14.6 mm bridge has 1.1 mm of air under it.

**Effect on a PETG prototype**: The flare prints fat and rounded. The 0.30 mm is gone and the grip will not slide on. A sagging bridge also meets the rail top.

**Fix**: Cut the flare from 3.0 mm over 2.2 mm of rise to 1.5 mm over 2.2 mm, which is 56° from horizontal, and keep 0.30 mm per side in the slot. Drop the rail top from 15.5 mm to 14.5 mm so the bridge has 2.1 mm of air. Cost: the hook catches on a smaller lip. The catch is 1.2 mm of lift today and has to be measured again.

## G-07 The notched rib is the weak section, and the note says it is not

**Severity**: major

**Where**: rib notches, [build.py:161](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L161) and [build.py:184](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L184). The denial is [build.py:557](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L557).

**Evidence**: The sled section at y=20 (inside a notch) is 645.9 mm² and 28.4 MPa at 1000 N on the solid, using the same F/A + F·y/S screen as `structural_screen.py`. At y=22.5, in the wall beside the notch, it is 705.9 mm² and 20.8 MPa. The notch removes 60 mm², which is 30 mm across by 2 mm deep, off the top of the rib. At y=0 the bridge is 1144 mm² and 7.6 MPa. A horizontal slice at z=14 shows notch openings and rib walls alternating at 2.5 mm. The tooth is 2.0 mm, so the fit is 0.25 mm per side, and point samples put each tooth in its notch with the wall beside it solid. The print note says nothing is bored through the deck and the sled keeps its full section.

**Effect on a PETG prototype**: Generic PETG at a normal infill does not have that solid section. The rib is where a hard pull will crack it. Printed solid, 28 MPa at the assumed 1000 N is near the top of what PETG can repeat. This is not a load rating.

**Fix**: Print the sled at 100% infill and at least 6 perimeters until G-01 moves the index off the top of the rib. Say so in the print notes. Cost: more plastic and time on one small part. The frame and the grips can stay at a normal infill except the seam bosses, which should be solid too.

## G-08 The notes describe a different joint

**Severity**: major

**Where**: strings written at [build.py:2](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L2), [build.py:54](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L54), [build.py:542](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L542), [build.py:554](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L554) and [build.py:572](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L572).

**Evidence**: The status calls the seam "integral snap latches". The teeth do not deflect; they are a clearance fit that locks only in Y. The print notes say the teeth are at 14 mm pitch, 6 mm widening to 10 mm, with 0.25 mm per face, and that "broad keys" print with the frames. The mesh has one tooth per side, 8 mm at the neck and 16 mm at the tip, reach 6 mm, and no keys. `fastening` still says "two reinforced frame keys retained by the existing horizontal-print D-flat screws". `threads.py` is never imported. `female_rail_profile` at [build.py:169](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L169) is never called. `clearances_mm` hardcodes frame play 0.21 mm, seam opening 0.42 mm and cartridge uplift 0.61 mm. DESIGN_DECISIONS line 91 says 0.21 mm was the old keyed seam. The hook on this mesh first touches at 1.2 mm of lift (0 below that, 1.9 mm³ at 1.2 mm). The docstring still says the reaches are 90/80/70/60. The parameter string says "10 mm fit settings"; the pitch is 5 mm.

**Effect on a PETG prototype**: A builder who follows the print notes will look for keys, set the wrong tooth size, and keep supports off a part that cannot print without a geometry change. The 0.61 mm uplift figure hides the 1.2 mm of rattle.

**Fix**: Replace those strings with the measured joint: one tooth a side, 8 to 16 mm, 0.30 mm flank target after G-05, hook catch 1.2 mm, no keys, no screws, grips off before the frame opens. Delete the 0.21/0.42/0.61 constants or compute them. Cost: none.

## G-09 The hand the research sized will not fit the holds

**Severity**: major

**Where**: crimp and thumb, [build.py:22](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L22), [build.py:38](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L38), [build.py:78](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L78).

**Evidence**: The crimp bar on the mesh is 78.0 mm wide, top at z=28.8. The palm crest is z=33.8, so the palm stands 5.0 mm above the crimp. Grip B's terminal face is y=62.0 at the default hold; the thumb contact on frame A is the upright face at y=−133, so the thumb is 71 mm behind that face. v04's anthropometrics digest gives a 50th percentile male four-finger PIP span of 86 mm and a 95th of 96 mm, and puts an abducted thumb 25 to 60 mm behind the hook. The same digest's palm target is on the order of 25 mm above the crest. v16's hand study, which was not re-run here, already found that 90 mm is about 7 mm short of a 95th percentile male and that a flat hand on this 5 mm step is the pinch case. Those two sentences are the earlier study, not a new measurement.

**Effect on a PETG prototype**: A medium hand crowds or spills off a 78 mm bar, the thumb rest is at the wrist rather than beside the fingers, and the grip is a flat drag rather than a half crimp. The mechanism can still be tested.

**Fix**: Widen the crimp prism from x=±39 to x=±45 (90 mm). That covers the 50th percentile span and stays 3 mm inside the brace root at x=48. Leave the palm and the thumb for a later pass: raising the crest by 20 mm and moving the thumb face from y=133 to about y=102. Cost of the widen: check the 75 mm reach against the brace root. Cost of the palm: a different frame, not needed to prove the sled.

## G-10 The print folder still contains the old keys

**Severity**: minor

**Where**: `v18/print` and `v18/assembly`. [build.py:347](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L347) makes the folders and never clears them.

**Evidence**: `model.json` lists five parts. The folders also hold `centre_stitch_key_left`, `centre_stitch_key_right`, `frame_key_retainer_left` and `frame_key_retainer_right`. The left stitch key measures 9.6 by 28 by 13 mm, 3112 mm³, watertight. Nothing in v18's build writes those names.

**Effect on a PETG prototype**: A person who slices the folder prints four parts this design does not use.

**Fix**: Delete the eight stale STLs (four names, two folders) and have `build.py` remove `*.stl` in those folders before export. Cost: none.

## G-11 The centre mark is thinner than a perimeter

**Severity**: minor

**Where**: sled centreline, [build.py:180](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L180). Width 0.7 mm and height 0.3 mm at [build.py:52](C:/Users/rober/Documents/3D%20Designs/Crimp%20Battle/v18/cad/build.py#L52).

**Evidence**: The sled's top is z=19.1 against a bridge top of 18.8, which is the 0.3 mm rib. A 0.4 mm nozzle lays about 0.45 mm, so 0.7 mm is under two lines and 0.3 mm is one or two layers.

**Effect on a PETG prototype**: The "align this with the seam" mark may not show.

**Fix**: Make it 1.2 mm wide and 0.6 mm tall. Cost: none.

## Checked and fine

- Five meshes, each watertight, one component, winding consistent. Print beds are flat and at z=0. Volumes: frame A 208317 mm³, frame B 202202 mm³, sled 79134 mm³, each grip 26760 mm³.
- Print size: frame A 234.0 by 139.0 by 33.8 mm, frame B 234.0 by 133.0 by 33.8 mm, sled 91.7 by 110.0 by 13.7 mm, grips 80 by 52 by 17.6 mm. All sit inside 256 mm. The frames have 22 mm to spare on the 234 mm axis, so a brim has to stay within about 5 mm a side. Not sliced.
- Seam closes with 0 overlap. Teeth are vertical and block a pull: no contact at 0.2 mm, contact by 0.3 mm, 258 mm³ at 2 mm. A centred sled blocks a lift (504 mm³ at 0.5 mm, 8067 mm³ at 2 mm, which matches the design note) and is clear again only after it has been forced off, at 40 mm.
- Bare sled, parked, lifts clear of the other half. See G-04 for the 0.29 mm margin and the grips.
- Hook catches at 1.2 mm of straight lift. A 6.71° tilt of grip B overlaps neither the sled nor the closed frame.
- Teeth sit in the notches. Notch and wall are both 2.5 mm; the tooth is 2.0 mm.
- Rail cap gap is 0.30 mm per side in the hook and in the plain slot. See G-06 for the angle.
- Crimp top 28.8, palm crest 33.8, default terminal faces at y=±62.
- No fastener solids in the five parts. The pull is along Y and the parts print Z-up, so the pull is in the layers. That choice is sound. The overhangs in G-01, G-02 and G-06 are the price.

Not done: no Bambu slice, no rebuild, no re-run of the 16-configuration suite, no re-run of the v16 hand model, nothing printed.
