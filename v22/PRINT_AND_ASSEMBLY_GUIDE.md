# Crimp Battle v22 — Bolt-Together Edition

The v21 game with a bolted frame. The printed hook-and-socket seam is replaced by two ordinary M6 screws, and the two frame halves are now **one identical part printed twice**. Sled, grips, lock keys, reach settings and travel are unchanged from v21.

![Exploded view with hardware](renders/v22_exploded.png)

## 1. Hardware to buy

| Qty | Part | Standard | Notes |
|---:|---|---|---|
| 2 | **M6 × 30 mm socket-head cap screw** | ISO 4762 / DIN 912 | M6 × 35 also fits. Any M6 machine screw with a head up to 12 mm across works (button head, pan head). M6 × 25 is too short. |
| 2 | **M6 nyloc nut** | ISO 10511 / DIN 985 | Recommended: they hold their setting as the PETG relaxes. Plain M6 hex nuts (DIN 934) also fit but need re-snugging. |
| 4 | **M6 flat washer** | ISO 7089 / DIN 125 | Standard size: 12 mm outside diameter, 1.6 mm thick. Two go under the screw heads, two in the grooves in front of the nuts. Wide "fender" washers do not fit. |

Tool: one **5 mm hex key**. Steel grade does not matter (zinc-plated 8.8 or stainless A2 are both far stronger than the plastic around them).

## 2. What to print

**Print the seam test coupon first.** `print/seam_test_coupon.stl` (or `bambu/CrimpBattle_v22_Bolt_*_SeamTestCoupon.3mf`) is just the two mating seam bosses: 101 × 37 × 20 mm, about 35 g, roughly an hour. Turn one block 180°, push the two together, and check that the tongue enters its socket, a washer and nut drop into the slot, and the screw passes through and tightens. If anything is tight on your printer you find out before the 7-hour halves.

| Plate | Parts | Size | Est. time (P1S/X1C) | Est. PETG |
|---|---|---|---|---|
| — | Seam test coupon (optional, recommended) | 101 × 37 × 20 mm | about 1 h | about 35 g |
| 1 | Frame half (`print/frame_half_a.stl`) | 234 × 146 × 40 mm | about 6h 45m | about 190 g |
| 2 | Frame half again (same STL) | 234 × 146 × 40 mm | about 6h 45m | about 190 g |
| 3 | Sled, 2 grips, 2 lock keys | — | 6h 45m | 183 g |

Ready-made Bambu Studio projects:

- P1S / X1C / P1P: `bambu/CrimpBattle_v22_Bolt_Bambu_P1S_X1C_PETG.3mf`
- A1: `bambu/CrimpBattle_v22_Bolt_Bambu_A1_PETG.3mf`
- Single plates: `bambu/CrimpBattle_v22_Bolt_*_Plate1.3mf` (print twice) and `..._Plate3.3mf`

Settings are the v21 settings unchanged: Generic PETG, 0.4 mm nozzle, 0.20 mm layers, textured PEI at 80 °C, nozzle 255 °C, supports off, 5 walls and 25 % gyroid on the frame halves, 6 walls and 40 % gyroid on plate 3, aux fan off on P1S/X1C. The frame halves have 0.2 mm mouse ears; `print/frame_half_a_no_ears.stl` omits them.

**About the time and weight figures.** Bambu Studio was not available where these files were generated, so the v22 projects have not been sliced in Bambu Studio. Plate 3 is identical to v21, so its figures are Bambu Studio's own. The frame-half figures come from a PrusaSlicer slice of the new half, scaled by the PrusaSlicer-to-Bambu ratio measured on v21 parts (0.948). Press Slice in Bambu Studio for exact values.

**Supports.** The screw holes are teardrop-shaped and the tongue socket has a 45° roof, so nothing in the new seam needs support. A PrusaSlicer slice of the frame half and of the coupon with automatic supports switched on generated none above the first layers.

## 3. Assembly

![Bolting step](renders/v22_bolt_step.png)

1. **Park the bare sled in one frame half.** Slide the sled fully in until it meets the palm wall. It clears the seam by 2.8 mm.
2. **Push the two halves together on a flat table.** The second half is the same part turned 180°. Each half's tongue slides into the other's socket and lines up the screw holes.
3. **Drop a washer, then a nut, into each of the two slots** on top of the seam bosses. The washer goes in the thin groove nearest the seam; the nut sits behind it, flat side down. The slot stops the nut turning.
4. **Insert the two screws**, each with a washer, into the round counterbores at the back of the bosses (one from each side of the seam), and tighten with the 5 mm hex key, a little at a time in turn.
   **Snug only: firm finger pressure on the short arm of the key, roughly 0.7 N·m.** With nyloc nuts you will feel steady drag before the screw seats; keep going until it stops, then stop. This is plastic, and overtightening gains nothing.
5. **Centre the sled, slide on the grips, drop in the lock keys** exactly as on v21 (reach table in the v21 guide).

To take it apart, undo the two screws. With plain nuts, re-snug after the first few sessions; PETG relaxes slightly under a clamped joint.

The nut slots stay open on top. That is what lets the washer and nut drop straight in, and once a screw is threaded neither can come out.

## 4. How the joint works

![Cross-sections](renders/v22_cross_sections.png)

- Each screw runs horizontally along the pull axis at mid-height of a 20 mm seam boss: head and washer in a counterbore in one half, 9 mm of wall, the seam, 9 mm of wall, then a washer and the captive nut in the other half. With an M6 × 30 screw, 2.8 mm of thread projects past a nyloc nut.
- There is one screw on each side of the channel, 140 mm apart, clamping 1,584 mm² of boss pad face to face. The channel faces between the bosses stand back 0.25 mm per half so only the pads touch.
- The washer in front of each nut matters: it spreads the nut's load over 79 mm² of plastic instead of 52 mm².
- An 8 mm tongue with a 45° gabled top sits just outboard of each screw and fits a socket in the other half with 0.25 mm clearance. It sets sideways and vertical alignment so the sled channel lines up across the seam.
- In play both players push their own half toward the centre, so the seam is in compression and the screws carry only their preload.

## 5. What was checked, and what was not

Measured on the exported meshes by `cad/build.py` (results in `checks.json`):

- All assembly and print STLs watertight, single body, no steep overhangs, no floating islands.
- Halves seated: 0 mm³ overlap, pads in contact, tongue play 0.25 mm sideways and 0.35 mm vertically.
- The two test-coupon blocks mate with 0 mm³ overlap.
- Half A slides onto Half B over the parked sled with 0 mm³ interference.
- All 8 pieces of hardware sit in clearance; screws insert along their axis; washers and nuts drop in from the top; a 55 mm straight lane behind each counterbore is clear for the screw and hex key; the nut cannot rotate in its slot.
- All 16 reach combinations × 3 sled positions: 0 mm³ interference. Hardware never meets the sled, grips or keys.

Calculated by `cad/verify_math.py`:

| Case | Per screw | PETG under washers |
|---|---:|---:|
| Seam compression in play, 1 kN | preload only | — (pads: 0.6 MPa) |
| Straight pull-apart of the halves, 1 kN | 500 N | 6 MPa |
| Prying the palm crests apart in mid-air, 1 kN | 1,000 N | 13 MPa |

The plastic under the washers is the limit, at about 2.7 kN per screw (34 MPa in-plane PETG). That is about 5.4 kN of straight pull-apart or 2.7 kN of crest prying across the two screws. The M6 screws themselves are good for 9 kN each.

**Not done:** no part of v22 has been printed or load-tested (hence the coupon), and the projects have not been sliced in Bambu Studio. Horizontal printed holes come out slightly tight on some printers; if a screw will not pass, run a 6.5 mm drill through by hand.

One note on the unchanged plate 3: PrusaSlicer's automatic supports do prop the flat roofs of the grip grooves (short bridges, same geometry as v21, which is printed with supports off). Leave supports off as in v21.

## 6. Rebuilding

```
pip install manifold3d trimesh numpy shapely matplotlib
python cad/build.py                  # STLs, model.json, checks.json
python cad/verify_math.py            # seam calculations
python cad/render_views.py           # cross-section drawing
python bambu/build_bambu_projects.py # .3mf projects (+ PrusaSlicer check if installed)
python build_viewer.py               # offline interactive viewer, index.html
```

Seam dimensions live in the `P` dictionary at the top of `cad/build.py` (`bolt_*`, `nut_*`, `tongue_*`).
