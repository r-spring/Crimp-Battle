# Crimp Battle v22 — Bolt-Together Edition

The v21 game with a bolted frame and reach settings sized from real hand measurements. The two frame halves are **one identical part printed twice**, held together by two ordinary M6 Allen bolts.

**Every printed part except the seam test coupon changed in this revision.** Do not mix these parts with v22 parts printed earlier or with v21 parts. Bolts, nuts and washers are the same as before.

![Exploded view with hardware](renders/v22_exploded.png)

## 1. Measure your hand and pick a size

![How to measure your hand](renders/v22_measure_your_hand.png)

Lay your hand flat and measure from the **wrist crease nearest the palm** to the **tip of the middle finger** (the flesh, not the nail). That is your hand length. Your size is the bar position nearest to **half of it**:

| Hand length | Size | Reach | Who that is |
|---|:---:|---:|---|
| 145 to 160 mm | **S** | 75 mm | children from about 10, very small adult hands |
| 160 to 180 mm | **M** | 85 mm | the smaller half of women, about one man in ten |
| 180 to 200 mm | **L** | 95 mm | the larger half of women, about two men in three |
| 200 to 220 mm | **XL** | 105 mm | about one man in four |

If your hand is right on a boundary, take the smaller size. Reach is measured from the wrist edge of the palm block to the pulling face of the bar (the far side, where the fingertips press). Each player sets their own size.

**Why half, and not the full hand length.** The fingers have to hook over the bar, so the full length is never usable. With the heel of the hand planted, hooked fingers can hold the bar from about 27 % to about 69 % of the hand length; past that the little finger lets go first. Half sits in the middle, with room to pull in and room to be pulled out.

**Every size pulls the same distance.** The sled meets a stop on the channel floor after 27 mm each way, so a smaller setting is not a shorter game.

![Which hands fit which setting](renders/v22_hand_fit.png)

What to know about the fit:

- It is calculated from body-measurement surveys and published joint limits, and has not been tried with real hands yet.
- All six adult hands in the chart keep the whole stroke if the skin is slippery (friction 0.3 instead of 0.5), if every joint is 10° stiffer, or if the fingers are 5 % shorter for the same hand length. With slippery skin *and* stiff joints, the smallest woman loses the last 1.5 mm.
- S is marginal for children: with stiffer joints or shorter fingers they can lose up to 3 mm of the stroke. Hands shorter than about 145 mm (younger than about 10) are too small even for S.
- At the win, the bar stops 48 mm (XL), 38 mm (L), 28 mm (M) or 18 mm (S) from the palm block. ISO 13854 asks for 25 mm to keep a finger from being crushed. **S is below that**, and its grip body comes within 16 mm, so at S keep the thumb and any spare finger out of the channel.
- There is a thumb wing on both sides, so left and right hands both work. The thumb can press its wing from start to loss in all eight hands; the smallest man's thumb comes off it just before the win.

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
| 1 | Frame half (`print/frame_half_a.stl`) | 234 × 161 × 40 mm | about 7h 15m | about 9h 05m | about 203 g |
| 2 | Frame half again (same STL) | 234 × 161 × 40 mm | about 7h 15m | about 9h 05m | about 203 g |
| 3 | Sled, 2 grips, 2 lock keys | — | about 7h 25m | about 9h 15m | about 201 g |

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

1. **Slide the bare sled into one frame half** until it meets the stop on the channel floor. About 41 mm of it stays sticking out; that is correct.
2. **Slide the second half over the sled on a flat table** until the two faces touch. It is the same part turned 180°. Each half's tongue slides into the other's socket and lines up the bolt holes.
3. **Drop a washer, then a nut, into each of the two slots** on top of the seam bosses. The washer goes in the thin groove nearest the seam; the nut sits behind it, flat side down. The slot stops the nut turning.
4. **Fit the two Allen bolts**, each with a washer under its head, into the round recesses at the back of the bosses (one from each side of the seam). Put the **short arm** of the Allen key in the bolt and swing the **long arm up and over**; there is room for a third of a turn at a time. (The other way round does not fit: the long arm runs into the thumb wing.) Tighten the two bolts a little at a time in turn.
   **Snug only: a light one-finger push at the end of the long arm, about 9 N, which is roughly 0.7 N·m.** With nyloc nuts you will feel steady drag before the bolt seats; keep going until it stops, then stop. This is plastic, and overtightening gains nothing.
5. **Fit the grips, one player at a time.** Push the sled all the way toward the other player, drop the grip into the gap with the bar nearest your palm, and slide it onto the sled. Then do the other side.
6. **Set each player's size** as in section 5.

To take it apart, undo the two bolts. With plain nuts, re-snug after the first few sessions; PETG relaxes slightly under a clamped joint.

The nut slots stay open on top. That is what lets the washer and nut drop straight in, and once a bolt is threaded neither can come out.

## 5. Setting the size

1. Centre the sled: the raised line across its middle sits at the arrows on the seam.
2. Slide the grip until the **pulling face of the bar** lines up with the tick beside your letter on the rail.
3. Drop the lock key into the grip. It has a close pair of lugs on one face and a wide pair on the other, and all four sit along one long edge:

| Size | Hand length | Lugs facing down | Lug edge of the key faces |
|:---:|---|---|---|
| **S** | 145 to 160 mm | wide pair | the middle of the game |
| **M** | 160 to 180 mm | wide pair | your palm |
| **L** | 180 to 200 mm | close pair | the middle of the game |
| **XL** | 200 to 220 mm | close pair | your palm |

Each way of turning the key fits at one position only. If it does not drop in flush, the bar is off its mark or the key is turned the wrong way.

4. **Tug the bar before you play.** If the grip has been pushed about 19 mm past the S mark, the key can drop in behind the end of the sled and hold nothing. A tug shows it at once.

To change size, lift the key out by the lugs that stick up.

## 6. How the joint works

![Cross-sections](renders/v22_cross_sections.png)

- Each bolt runs horizontally along the pull axis at mid-height of a 20 mm seam boss: head and washer in a round recess in one half, 9 mm of wall, the seam, 9 mm of wall, then a washer and the captive nut in the other half. With an M6 × 30 bolt, 2.8 mm of thread projects past a nyloc nut.
- There is one bolt on each side of the channel, 140 mm apart, clamping 1,584 mm² of boss pad face to face. The channel faces between the bosses stand back 0.25 mm per half so only the pads touch.
- The washer in front of each nut matters: it spreads the nut's load over 79 mm² of plastic instead of 52 mm².
- An 8 mm tongue with a 45° gabled top sits just outboard of each bolt and fits a socket in the other half with 0.25 mm clearance. It sets sideways and vertical alignment so the sled channel lines up across the seam.
- In play both players push their own half toward the centre, so the seam is in compression and the bolts carry only their preload.

## 7. What was checked, and what was not

Measured on the exported meshes by `cad/build.py` (results in `checks.json`):

- All assembly and print STLs watertight, single body, no steep overhangs, no floating islands.
- All 16 pairings of sizes × 3 sled positions: 0 mm³ interference. Hardware never meets the sled, grips or keys.
- The lock key drops in at the four marks and nowhere else on the sled. The second grip can be fitted with the first at any size.
- The sled meets the stop on 388 mm² after exactly 27 mm, and the grips pass 1.2 mm above it.
- Halves seated: 0 mm³ overlap, pads in contact, tongue play 0.25 mm sideways and 0.35 mm vertically. They slide together over the parked sled without touching it.
- All 8 pieces of hardware sit in clearance, washers and nuts drop in from the top, the nut cannot rotate, and a 5 mm Allen key swings 120° at both bolts.

Checked by `cad/hand_fit.py` (results in `hand_fit.json`): for eight hands from a 10-year-old to a 95th-percentile man, all four fingers hold the bar over the whole stroke at the recommended size, the finger gaps are wider than the finger, four fingers fit side by side on the bar, and the thumb pad reaches its wing at the start.

Calculated by `cad/verify_math.py`, counting the real walls and infill. 1,000 N is about twice the 477 N that male climbers averaged with one hand in a half-crimp test.

| Load case | Stress at 1,000 N | PETG limit used |
|---|---:|---:|
| Bolted seam, in play | 0.6 MPa | 34 MPa |
| Under the washers, halves pulled apart | 6.3 MPa | 34 MPa |
| Under the washers, palm crests pried apart in mid-air | 12.7 MPa | 34 MPa |
| Sled at its lock pockets | 9.8 MPa | 34 MPa |
| Lock key lug | 6.1 MPa | 17 MPa |
| Grip body beside the key, size S (worst size) | 16.6 MPa | 34 MPa |
| Grip dovetails, size S (worst size) | 5.2 MPa | 18 MPa |
| Crimp bar root, all load on the top edge | 8.0 MPa | 18 MPa |
| Thumb wing, 200 N thumb push | 13.6 MPa | 17 MPa |
| Thumb wing tip, leaned on with 300 N while held clear of the table | 30.0 MPa | 34 MPa |

All of the 1,000 N cases also stay inside the limit at 2,000 N; the closest is the size S grip at 33.1 of 34 MPa. The wing tips are the part to be gentle with: play on a table, and do not lean on a wing that hangs over the edge.

**Not done:** no part of v22 has been printed, load-tested or tried by a real hand, and the projects have not been sliced in Bambu Studio. Horizontal printed holes come out slightly tight on some printers; if a bolt will not pass, run a 6.5 mm drill through by hand.

## 8. Rebuilding

```
pip install manifold3d trimesh numpy shapely scipy matplotlib
python cad/build.py                  # STLs, model.json, checks.json
python cad/hand_fit.py               # hand model: does every size fit? hand_fit.json
python cad/hand_figures.py           # the two hand figures, hand_poses.json for the viewer
python cad/verify_math.py            # reach, travel and strength calculations, strength.json
python cad/render_views.py           # cross-section drawing
python bambu/build_bambu_projects.py # .3mf projects (+ PrusaSlicer check if installed)
python build_viewer.py               # offline interactive viewer, index.html
```

All dimensions live in the `P` dictionary at the top of `cad/build.py`: `reach_mm`, `win_travel_mm`, `palm_*`, `crimp_*` and `thumb_*` for the hand, `bolt_*`, `nut_*` and `tongue_*` for the seam, `print_walls_infill` for the print recipe.

Sources for the hand model: [ANSUR II hand sizes](https://ergoassessment.cam/ansur-2-data-explorer/) (US Army, 2012), [AnthroKids](https://math.nist.gov/~SRessler/anthrokids/data1975/99.htm) (children, 1975), [joint positions along the hand](https://doi.org/10.1080/00140139208967812) (Buchholz 1992), [finger thickness](https://stacks.cdc.gov/view/cdc/188402/cdc_188402_DS1.pdf), joint ranges for the [fingers](https://pubmed.ncbi.nlm.nih.gov/2324451/), [wrist](https://pubmed.ncbi.nlm.nih.gov/1861019/) and [thumb](https://pmc.ncbi.nlm.nih.gov/articles/PMC3653006/), [skin friction](https://pmc.ncbi.nlm.nih.gov/articles/PMC6756432/), [half-crimp pull force](https://www.mdpi.com/2076-3417/15/13/7161) and [ISO 13854 finger gaps](https://cdn.standards.iteh.ai/samples/66459/46ce3b47790e4526802912dbbd921354/ISO-13854-2017.pdf).
