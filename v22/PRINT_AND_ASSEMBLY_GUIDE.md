# Crimp Battle v22 — Bolt-Together Edition

The v21 game with a bolted frame. The two frame halves are **one identical part printed twice**, held together by two ordinary M6 Allen bolts.

**Changed in this revision: both frame halves, the sled and both grips.** The ridge on the channel floor is gone, so you now pull all the way to the rear wall. The game is 274 mm long instead of 306, and two XL grips touch each other in the middle. Do not mix these five parts with ones printed earlier. The lock keys and the seam test coupon are the same as before, and so are the bolts, nuts and washers. v21 parts do not fit.

![Exploded view with hardware](renders/v22_exploded.png)

## 1. Lay your arm down, measure your hand and pick a size

![How to measure your hand and how to hold the game](renders/v22_measure_your_hand.png)

**How to hold it.** Your forearm lies on the table with the wrist right behind the game. The palm leans on the sloped block, four fingers reach over the bar with their tips on its far side, and the thumb presses on the wrist side of its wing.

**Measure** with your hand flat, from the **wrist crease nearest the palm** to the **tip of the middle finger** (the flesh, not the nail).

| Your hand length | Size | Reach | Pull to win |
|---|:---:|---:|---:|
| 160 to 170 mm (6¼ to 6¾ in) | **S** | 75 mm | 27 mm |
| over 170, up to 180 mm (7⅛ in) | **M** | 80 mm | 32 mm |
| over 180, up to 190 mm (7½ in) | **L** | 85 mm | 37 mm |
| over 190, up to 200 mm (7⅞ in) | **XL** | 90 mm | 42 mm |

Every 10 mm of hand is one size, and every size moves the bar 5 mm. The reach runs from the wrist edge of the palm block to the pulling face of the bar (the far side, where the fingertips press). Each player sets their own size.

**You pull all the way to the rear wall.** Nothing stops the sled on the way. You win when your grip lands on the rear wall, the inside of your palm block. A bigger size starts farther from that wall, so it has farther to pull.

At its own size, every hand starts with the forearm on the table and the wrist about 2 cm above it. This is the gap under the wrist when the game starts, with each hand's own size in bold:

| Hand length | S, 75 mm | M, 80 mm | L, 85 mm | XL, 90 mm |
|---|---:|---:|---:|---:|
| 160 mm | **24 mm** | 29 mm \* | 33 mm \* | 38 mm \* |
| 170 mm | **18 mm** | 24 mm | 28 mm \* | 34 mm \* |
| 180 mm | 12 mm | **18 mm** | 24 mm | 29 mm |
| 190 mm | 7 mm | 12 mm | **18 mm** | 23 mm |
| 200 mm | 3 mm | 7 mm | 12 mm | **17 mm** |

\* The fingers slip off the bar before it is dragged out 27 mm, the shortest pull an opponent can win with.

**Want the wrist lower? Go one size down.** Each step brings it about 5 mm closer to the table.

![Which hands fit which setting](renders/v22_hand_fit.png)

What to know about the fit:

- It is calculated, with a jointed 3D hand posed on the CAD, and has not been tried with real hands yet. Fingers 5 % longer or shorter for the same hand length, or finger joints 10° stiffer, change the wrist height by up to 4 mm.
- As you win, your wrist comes down to the table. As you are dragged out it rises about another 3 cm. The elbow stays down.
- At its own size, a hand can follow the bar 29 mm (160 mm hand) to 38 mm out. Past that the fingers slip off over the top. That is enough when two S, two M or two L hands play each other. Against an XL opponent, who pulls 42 mm, every hand slips 4 to 13 mm before the end, and the last bit snaps home.
- XL is the largest size. A hand slightly longer than 200 mm plays at XL too, with the wrist a little lower.
- Hands shorter than 160 mm play at S, but may lose the bar sooner.
- **Keep the thumb and any spare finger out of the channel.** The nose of the grip closes right up to the rear wall. It lands first and holds the bar 17 mm off the wall, so the pulling fingers, which pass over the top, keep their room. ISO 13854 asks for 25 mm to keep a finger from being crushed, so do not count on that gap.
- There is a thumb wing on both sides, so left and right hands both work. The thumb can stay on its wing from win to loss at every size.

## 2. Hardware to buy

| Qty | Part | Standard | Notes |
|---:|---|---|---|
| 2 | **M6 × 30 mm Allen bolt** (socket-head cap screw) | ISO 4762 / DIN 912 | M6 × 35 also fits. M6 × 25 is too short. A button head or pan head up to 12 mm across fits too. |
| 2 | **M6 nyloc nut** | ISO 10511 / DIN 985 | Recommended: they hold their setting as the PETG relaxes. Plain M6 hex nuts (DIN 934) also fit but need re-snugging. |
| 4 | **M6 flat washer** | ISO 7089 / DIN 125 | Standard size: 12 mm outside diameter, 1.6 mm thick. Two go under the bolt heads, two in the grooves in front of the nuts. Wide "fender" washers do not fit. |

Tool: one ordinary L-shaped **5 mm Allen key**. Steel grade does not matter (zinc-plated 8.8 or stainless A2 are both far stronger than the plastic around them).

## 3. What to print

**Print the seam test coupon first.** `print/seam_test_coupon.stl` (or `bambu/CrimpBattle_v22_Bolt_*_SeamTestCoupon.3mf`) is just the two mating seam bosses: 101 × 37 × 20 mm, about 35 g, roughly an hour. Turn one block 180°, push the two together, and check that the tongue enters its socket, a washer and nut drop into the slot, and the bolt passes through and tightens. If anything is tight on your printer you find out before the 7-hour halves. The coupon has not changed, so one you already printed still counts.

| Plate | Parts | Size | Est. time (P1S/X1C) | Est. time (A1) | Est. PETG |
|---|---|---|---|---|---|
| — | Seam test coupon (optional, recommended) | 101 × 37 × 20 mm | about 1 h | about 1 h | about 35 g |
| 1 | Frame half (`print/frame_half_a.stl`) | 234 × 145 × 40 mm | about 6h 45m | about 8h 30m | about 190 g |
| 2 | Frame half again (same STL) | 234 × 145 × 40 mm | about 6h 45m | about 8h 30m | about 190 g |
| 3 | Sled, 2 grips, 2 lock keys | — | about 7h 55m | about 9h 55m | about 215 g |

Ready-made Bambu Studio projects:

- P1S / X1C / P1P: `bambu/CrimpBattle_v22_Bolt_Bambu_P1S_X1C_PETG.3mf`
- A1: `bambu/CrimpBattle_v22_Bolt_Bambu_A1_PETG.3mf`
- Single plates: `bambu/CrimpBattle_v22_Bolt_*_Plate1.3mf` (print twice) and `..._Plate3.3mf`

Settings, already in the projects: Generic PETG, 0.4 mm nozzle, 0.20 mm layers, textured PEI at 80 °C, nozzle 255 °C, supports off, aux fan off on P1S/X1C.

| Part | Walls | Infill |
|---|---:|---|
| Frame halves | 5 | 25 % gyroid |
| Sled | 6 | 40 % gyroid |
| **Grips and lock keys** | **12** | 40 % gyroid (the walls fill nearly all of it) |

If you slice the STLs yourself, keep the 12 walls on the grips and lock keys. They carry the whole pull in small sections, and the strength figures below count on them. The frame halves have 0.2 mm mouse ears; `print/frame_half_a_no_ears.stl` omits them.

**About the time and weight figures.** Bambu Studio was not available where these files were generated, so the v22 projects have not been sliced in it. The figures come from PrusaSlicer slices of the new parts, scaled by the PrusaSlicer-to-Bambu ratio measured on v21 parts (0.948). Press Slice in Bambu Studio for exact values.

**Supports stay off.** PrusaSlicer's automatic supports find nothing to hold up on the frame halves or the coupon. On plate 3 they would prop the flat roofs of the grip grooves; those are bridges of up to 9.6 mm, which PETG spans without help.

## 4. Assembly

![Bolting step](renders/v22_bolt_step.png)

1. **Slide the bare sled into one frame half**, all the way to the rear wall. It then sits just inside the joint.
2. **Slide the second half up to the first on a flat table** until the two faces touch. It is the same part turned 180°. Each half's tongue slides into the other's socket and lines up the bolt holes.
3. **Drop a washer, then a nut, into each of the two slots** on top of the seam bosses. The washer goes in the thin groove nearest the seam; the nut sits behind it, flat side down. The slot stops the nut turning.
4. **Fit the two Allen bolts**, each with a washer under its head, into the round recesses at the back of the bosses (one from each side of the seam). Put the **short arm** of the Allen key in the bolt and swing the **long arm up and over**; there is room for a third of a turn at a time. (The other way round does not fit: the long arm runs into the thumb wing.) Tighten the two bolts a little at a time in turn.
   **Snug only: a light one-finger push at the end of the long arm, about 9 N, which is roughly 0.7 N·m.** With nyloc nuts you will feel steady drag before the bolt seats; keep going until it stops, then stop. This is plastic, and overtightening gains nothing.
5. **Fit the grips, one player at a time.** Push the sled all the way toward the other player, drop the grip into the gap with the bar nearest your palm, and slide it onto the sled. Then do the other side.
6. **Set each player's size** as in section 5.

To take it apart, undo the two bolts. With plain nuts, re-snug after the first few sessions; PETG relaxes slightly under a clamped joint.

The nut slots stay open on top. That is what lets the washer and nut drop straight in, and once a bolt is threaded neither can come out.

## 5. Setting the size

1. **Line up the center arrows.** They stand 2 mm proud, so you can see them and feel them: one on the frame on each side of the sled, right on the seam, and two arrowheads on the sled. Push the sled until the arrowheads meet the frame arrows, tip to tip.
2. Slide the grip until the **pulling face of the bar** lines up with the tick beside your letter on the rail. XL is the tick nearest the middle of the game, S the one nearest your palm.
3. Drop the lock key into the grip. It has a close pair of lugs on one face and a wide pair on the other, and all four sit along one long edge:

| Size | Reach | Lugs facing down | Lug edge of the key faces |
|:---:|---:|---|---|
| **S** | 75 mm | wide pair (outer lugs) | the middle of the game |
| **M** | 80 mm | close pair (center lugs) | the middle of the game |
| **L** | 85 mm | wide pair (outer lugs) | your palm |
| **XL** | 90 mm | close pair (center lugs) | your palm |

Flipping the key end over end changes one size (S to M, L to XL). Turning it around flat, so its lug edge faces the other way, changes two (S to L, M to XL).

Each way of turning the key fits at one position only. If it does not drop in flush, the bar is off its mark or the key is turned the wrong way.

4. **Tug the bar before you play.** If the grip has been pushed about 24 mm past the S mark, the key can drop in behind the end of the sled and hold nothing. A tug shows it at once.

To change size, lift the key out by the lugs that stick up.

### Before each battle

![Center arrows lined up, and not lined up](renders/v22_center_arrows.png)

**Line up the arrows again, tip to tip, on both sides.** The sled is then in the exact middle. Each bar then also sits at its own size letter; if one does not, that grip is locked at another size.

**At XL, use the edge of the grip.** An XL grip covers its half of the sled arrows, and its edge is the center line. Two XL grips touch each other right on that line, so the frame arrows must point at the joint between them. Once you both pull, the play in the lock keys opens that joint by about 1 mm.

## 6. How the joint works

![Cross-sections](renders/v22_cross_sections.png)

- Each bolt runs horizontally along the pull axis at mid-height of a 20 mm seam boss: head and washer in a round recess in one half, 9 mm of wall, the seam, 9 mm of wall, then a washer and the captive nut in the other half. With an M6 × 30 bolt, 2.8 mm of thread projects past a nyloc nut.
- There is one bolt on each side of the channel, 140 mm apart, clamping 1,584 mm² of boss pad face to face. The channel faces between the bosses stand back 0.25 mm per half so only the pads touch.
- The washer in front of each nut matters: it spreads the nut's load over 79 mm² of plastic instead of 52 mm².
- An 8 mm tongue with a 45° gabled top sits just outboard of each bolt and fits a socket in the other half with 0.25 mm clearance. It sets sideways and vertical alignment so the sled channel lines up across the seam.
- In play both players push their own half toward the center, so the seam is in compression and the bolts carry only their preload.

## 7. What was checked, and what was not

Measured on the exported meshes by `cad/build.py` (results in `checks.json`):

- All assembly and print STLs watertight, single body, no steep overhangs, no floating islands.
- All 16 pairings of sizes × 3 sled positions: 0 mm³ interference. Hardware never meets the sled, grips or keys.
- The lock key drops in at the four marks and nowhere else on the sled. The second grip can be fitted with the first at any size.
- Nothing touches the sled between the two rear walls. At every size the nose of the grip lands flat on the wall, on 747 mm², after 26.8 mm (S), 31.8 mm (M), 36.8 mm (L) or 41.8 mm (XL). At the longest pull 15 mm of the sled is still in the other half.
- Two XL grips touch in the middle with 0.00 mm between them, exactly on the center line. Each smaller size leaves 5 mm more on its side.
- The center arrows stand 2.0 mm proud, and with the sled in the middle the tips on sled and frame sit exactly opposite each other. A grip pressed down and pushed sideways as far as its play allows still passes 0.6 mm above the frame arrows and touches no arrow anywhere in the stroke.
- Halves seated: 0 mm³ overlap, pads in contact, tongue play 0.25 mm sideways and 0.35 mm vertically. They slide together with the sled pushed to the wall (1.8 mm clear of the joint) without touching it.
- All 8 pieces of hardware sit in clearance, washers and nuts drop in from the top, the nut cannot rotate, and a 5 mm Allen key swings 120° at both bolts.

Checked by `cad/hand_fit.py` (results in `hand_fit.json`): a jointed hand in 9 lengths from 160 to 200 mm, at 29 bar positions from the win to an XL player dragged all the way out. In all 261 poses the thumb pad is on its wing. At its own size every hand keeps all four fingers on the bar for its whole pull to the wall and until it is dragged out 29 mm or more, and no skin goes deeper into the plastic than a soft palm or fingertip flattens (2 to 3 mm).

Calculated by `cad/verify_math.py`, counting the real walls and infill. 1,000 N is about twice the 477 N that male climbers averaged with one hand in a half-crimp test.

| Load case | Stress at 1,000 N | PETG limit used |
|---|---:|---:|
| Bolted seam, in play | 0.6 MPa | 34 MPa |
| Under the washers, halves pulled apart | 6.3 MPa | 34 MPa |
| Under the washers, palm crests pried apart in mid-air | 12.7 MPa | 34 MPa |
| Sled body across its lock pockets | 14.3 MPa | 34 MPa |
| Lock key lug | 6.1 MPa | 17 MPa |
| Lock key lug, grip slammed into the rear wall at 3 m/s | 13.1 MPa | 17 MPa |
| Nose of the grip on the rear wall | 1.3 MPa | 17 MPa |
| Grip body beside the key, size S (worst size) | 14.2 MPa | 34 MPa |
| Grip dovetails, size S (worst size) | 4.0 MPa | 18 MPa |
| Crimp bar root, all load on the top edge | 8.0 MPa | 18 MPa |
| Thumb wing, 200 N thumb push | 6.3 MPa | 17 MPa |
| Thumb wing tip, leaned on with 300 N while held clear of the table | 29.2 MPa | 34 MPa |

All of the 1,000 N cases also stay inside the limit at 2,000 N; the closest is the crimp bar root at 16.1 of 18 MPa. The slam is an estimate of a slide snapping home when the other player's fingers slip; it goes through the winner's lock key, so look that key over now and then and print a spare. The wing tips are the part to be gentle with: play on a table, and do not lean on a wing that hangs over the edge.

**Not done:** no part of v22 has been printed, load-tested or tried by a real hand, and the projects have not been sliced in Bambu Studio. Horizontal printed holes come out slightly tight on some printers; if a bolt will not pass, run a 6.5 mm drill through by hand.

## 8. Rebuilding

```
pip install manifold3d trimesh numpy shapely scipy matplotlib
python cad/build.py                  # STLs, model.json, checks.json
python cad/hand_fit.py               # poses the 3D hand: hand_fit.json, hand_poses.json (about a minute)
python cad/hand_figures.py           # the two hand pictures
python cad/verify_math.py            # reach, travel and strength calculations, strength.json
python cad/render_views.py           # cross-section drawing
python bambu/build_bambu_projects.py # .3mf projects (+ PrusaSlicer check if installed)
python build_viewer.py               # offline interactive viewer, index.html
```

All dimensions live in the `P` dictionary at the top of `cad/build.py`: `reach_mm`, `hold_positions_mm`, `palm_*`, `crimp_*` and `thumb_*` for the hand, `frame_length_mm` and `grip_nose_y_mm` for the pull, `bolt_*`, `nut_*` and `tongue_*` for the seam, `arrow_*` for the center arrows, `print_walls_infill` for the print recipe.

The 3D hand is the "generic hand" of the [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles) project (MIT licence, `cad/hand_model/LICENSE.md`) with a forearm added. Sources: [finger proportions](https://doi.org/10.1080/00140139208967812) (Buchholz 1992; the model's fingers are 2 to 7 % shorter), joint ranges for the [fingers](https://pubmed.ncbi.nlm.nih.gov/2324451/), [wrist](https://pubmed.ncbi.nlm.nih.gov/1861019/) and [thumb](https://pmc.ncbi.nlm.nih.gov/articles/PMC3653006/), [skin friction](https://pmc.ncbi.nlm.nih.gov/articles/PMC6756432/), [half-crimp pull force](https://www.mdpi.com/2076-3417/15/13/7161), [finger speed](https://pmc.ncbi.nlm.nih.gov/articles/PMC10296280) and [ISO 13854 finger gaps](https://cdn.standards.iteh.ai/samples/66459/46ce3b47790e4526802912dbbd921354/ISO-13854-2017.pdf).
