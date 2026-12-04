# Crimp Battle v18: PETG strength and load-path review (S-)

Reviewer card: v18 PETG Strength Review. Design reviewed: `C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\` (read only).
Scripts and their outputs: [strength/](strength/). Hand calculations on the exported meshes, not FEA.

**Summary**
1. 12 findings: **3 critical, 5 major, 4 minor**. Every critical and most major findings sit in the grip lock (grip teeth, sled notch lands, tail hook, grip body). The frame halves, seam, palm and thumbs are sound in their planned orientation.
2. **S-01 (critical).** The grip teeth are 2 mm fins that bend at a root lying on a layer line. At 1000 N the root sees 67 to 100 MPa against about 18 MPa across-layer strength. The lock lets go at roughly 270 to 525 N total, which is in the range of an untrained adult's squeeze (250 to 400 N). Printing the grip flat or on its side does not change this: even with the layers lying along the load, 67 MPa is twice PETG's in-plane strength.
3. **S-03 (critical).** The tail hook carries 245 to 740 N of uplift on a strip 1.1 mm wide that lies entirely in the grip's first 0.65 mm of print, i.e. layers 1 to 3. The dovetail wedge pushes the 3.7 mm outer leg outward and bends the 2.2 mm roof above it, which puts 0.6 to 1.4 times the across-layer strength on the leg root.
4. **S-04 / S-05 (major).** The grip body between its teeth and the crimp is a hollow 7.6 mm shell carrying a 10 to 12.5 N·m couple, with 23 to 28 MPa tension and 36 to 46 MPa compression in-plane. The notched sled rib carries 28.4 MPa nominal in-plane plus a sharp notch. Both have under 1.5x margin and will not meet the 2000 N proof load in the project's own brief.
5. Recommended: print the grips on their side so that every grip stress lies along the layers. Change the index geometry (S-01 lists both paths and their numbers). A 10 mm index pitch is the only option found that keeps the sled lands under half their strength. Fillet the 9 corners listed in S-07. Frame and sled print flat as planned, with the settings in "Print settings".

---

## Basis

### Loads
The 1000 N pull per hold is the design's assumption (`structural_screen.py`). It matches the project brief's service load: `v04\research\DESIGN_BRIEF.md` lines 139 to 148 give a service load of 1000 N, a 2000 N working/proof load ("no yield, set under 0.2 mm") and a 3000 N ultimate. The same lines give contest forces of 250 to 400 N for an untrained male hand, 400 to 600 N for a recreational climber and 650 to 900 N for an elite one. Thumbs are rated at 110 N nominal and 200 N design. Palm heel down-force is 100 to 190 N at a 400 N pull. The sled is a rope between the holds, so in steady play its tension equals the **weaker** player's force (brief line 58), and the strength loads below scale with that.

### PETG strength used (all printed specimens)

| Property | Value | Source |
|---|---|---|
| Tensile, in-plane (XY) | 34 ± 4 MPa | Bambu Lab PETG HF TDS (bblcdn.com) |
| Tensile, across layers (Z) | 23 ± 4 MPa | Bambu Lab PETG HF TDS |
| Flexural XY / Z | 64 / 48 MPa | Bambu Lab PETG HF TDS |
| Modulus XY / Z | 1810 / 1540 MPa | Bambu Lab PETG HF TDS |
| Charpy unnotched XY / Z; notched XY | 31.5 / 10.6; 6.2 kJ/m² | Bambu Lab PETG HF TDS |
| Tensile yield XY | 47 ± 2 MPa | Prusament PETG TDS |
| Interlayer adhesion | 18 ± 4 MPa | Prusament PETG TDS (Prusa's method) |
| Tensile XY / Z (PETG Basic) | 51 / 35 MPa | Bambu PETG Basic TDS as reproduced on 3dfilamentprofiles.com (secondary) |
| HDT 0.45 MPa / Tg | 71 / 69 °C | Bambu PETG Basic TDS (secondary, as above) |
| Fatigue, tension-tension, 10^6 cycles | about 15 to 25 % of UTS | MDPI *Polymers* FFF-PETG fatigue literature (search summary; paper not read in full) |
| Creep | non-linear and accelerating above about 50 % of UTS | NIH/PMC FDM-PETG creep literature (search summary) |
| Project allowables | 40 MPa in-plane, 15 MPa across layers; sustained under 50 % | `v04\research\DESIGN_BRIEF.md` line 258 |

The TDS values were read from web-search extracts of the documents; I did not open the PDFs in this session. Bambu Studio's "Generic PETG" is not a specific resin, so **this review uses the low end: 34 MPa in-plane and 18 MPa across layers.** The *ratio* column below is stress at 1000 N divided by that strength. A ratio over 1 breaks at the service load. A ratio over 0.5 fails the brief's 2000 N proof. A ratio over about 0.35 fails a 10^4-cycle life (S-08).

### Orientation
`model.json` `parts[].print_orientation`: all five parts print flat, assembled Z up. Layers are XY planes, so any stress along X or Y is in-plane. Stress along Z, or any root that lies on a horizontal plane and is loaded in bending or peel, is **across layers**.

---

## Load paths

```mermaid
flowchart LR
  FA["Player A fingers"] -->|"pull -Y, z 23.8-28.8"| CA["Crimp A"]
  CA -->|"bending + shear across layers at z 18.8"| GA["Grip A body (hollow shell)"]
  GA -->|"horizontal F, bearing"| TA["Grip A teeth (root z 16, across layers)"]
  GA -->|"couple: hook R up / front R down"| HA["Tail hook lips (layers 1-3)"]
  TA --> LA["Sled notch lands (root z 13, across layers)"]
  HA --> RA["Sled rails (neck z 11, across layers)"]
  LA --> S["Sled body: tension F + bending, in-plane"]
  RA --> S
  S --> LB["Sled lands B"] --> TB["Grip B teeth"] --> GB["Grip B"] --> CB["Crimp B"] --> FB["Player B fingers"]
  PA["Player A palm / thumbs"] -->|"push +Y at z 20-28"| FRA["Frame half A (compression, in-plane)"]
  FRA -->|"bearing faces; seam teeth only if the seam opens"| FRB["Frame half B"]
  PB["Player B palm / thumbs"] -->|"push -Y"| FRB
```

The table follows player B (at +Y); player A is the mirror image. "Both" means both players squeezing at once, which is normal play.

| Step | Member | Load | Mode | Crosses layers? |
|---|---|---|---|---|
| 1 | Crimp face (local y −7, the vertical hook face) | F, +Y, at z 23.8 to 28.8 | bearing | no |
| 2 | Crimp root on grip top, z = 18.8 | F, plus F × (5 to 10 mm) | shear + bending | **yes**, but low (S-checked fine) |
| 3 | Grip body, local y −20 to −7 | axial F plus couple F × (z_f − 14) = 9.8 to 14.8 N·m | bending σ_y | no (S-04) |
| 4 | Grip teeth, root z = 16 | F in Y at z 13 to 15 | bending + shear | **yes** (S-01) |
| 5 | Tail hook lips (grip) / rails (sled) | R = couple / lever = 245 to 740 N, uplift, with a 0.73 R outward wedge per side | bearing, peel, leg bending | **yes** (S-03) |
| 6 | Front reaction: tooth-1 bottom on the notch floor (zero gap), or grip underside on the deck (0.2 mm gap) | R down | compression | yes, harmless |
| 7 | Sled notch lands, root z = 13 | F in Y at z 13 to 15 | bending + shear | **yes** (S-02) |
| 8 | Rib to deck, plane z = 11 | F shear over 30 × 50 mm | shear | yes, 0.7 MPa, fine |
| 9 | Sled body between the grips | tension F with its line at the finger height, i.e. 14.5 to 19.5 mm above the sled centroid | tension + bending | no (S-05) |
| 10 | Palm ramp / thumb walls | F, +Y toward the seam, at z ≈ 20 to 28 (palm) or z ≈ 7 (thumb) | compression, in-plane bending | ramp shear across layers, 1.2 MPa, fine |
| 11 | Frame half between the palm and the seam | compression F with its line above the section, plus bending | compression + bending | no |
| 12 | Seam | bearing faces carry the compression. The load line (z 20 to 28) is above the 19 mm-tall seam section, so the bottom of the seam tends to open. | compression; seam teeth in tension only if the seam opens | no (S-06) |

With both players squeezing, the two hands load the device as two loops in series: the sled is in tension and the frame is in compression. **Nothing in a normal squeeze pulls the frame halves apart.** On a table, the palm down-force times about 120 mm of lever (250 to 475 N scaled to 1000 N, i.e. 30 to 57 N·m) is more than the 17 to 21 N·m moment that would open the seam, so the seam teeth carry almost nothing. They carry 400 to 1000 N only if the device is hand-held or lifted, or the palms push straight along the pull with no down-force.

At the win stop, the winner's grip face hits the palm wall (880 mm² of contact, 1.1 to 2.3 MPa at 1000 to 2000 N). The winner's grip teeth still carry the loser's force through the sled.

---

## Section stresses at 1000 N

Measured with [measure_sections.py](strength/measure_sections.py) ([sections.json](strength/sections.json)) and [option_sled_rib.py](strength/option_sled_rib.py), and from v18's own `structural_screen.json`. Strengths: 34 MPa in-plane, 18 MPa across layers.

| Section | Mode | Layers | σ (MPa) | Ratio | Finding |
|---|---|---|---|---|---|
| Grip tooth root, z 16 (30 × 2 mm) | bending | **across** | 67 (2/3 share) to 100 (one tooth) | **3.7 to 5.6** | S-01 |
| Sled notch land root, z 13 (30 × 2.5 mm) | bending | **across** | 21 (2/3) to 32 (one tooth) | **1.2 to 1.8** | S-02 |
| Hook lip, first 0.65 mm of the print | peel | **across** | 7 (R 300 N) to 17 (R 740 N) | 0.4 to 0.9 | S-03 |
| Grip outer leg root, z 16.6 (3.7 mm) | bending | **across** | 6 to 25 | 0.3 to 1.4 | S-03 |
| Grip roof over the groove (2.2 mm) | bending σ_x | in-plane | 16 to 39 | 0.5 to 1.15 | S-03 |
| Grip body, tooth 1 to crimp | bending σ_y | in-plane | +23 to +28 top, −36 to −46 legs | 0.7 to 1.35 | S-04 |
| Sled at the notched rib, y 20 | tension + bending | in-plane | 21.5 to 28.4 nominal, 2 to 3x that at the notch-floor corner | 0.63 to 0.84 nominal | S-05 |
| Seam socket outboard wall root (half B) | bending | in-plane | about 0 on a table; 16 to 39 hand-held | 0 to 1.15 | S-06 |
| Sled rail neck, z 11 | tension | across | 1.5 to 3.6 (acute corner) | 0.1 to 0.2 | S-07 |
| Crimp root, z 18.8 | bending / shear | across | 2.9 to 3.9 / 0.9 | 0.2 | fine |
| Seam tooth necks at y 0 (2 × 10 × 19 mm) | tension | in-plane | 0 to 2.6 | < 0.1 | fine |
| Seam bearing faces (1034 mm²) | compression | in-plane | 1 to 2 | – | fine |
| Frame channel section, y 60 (866 mm²), off the table | compression + bending | in-plane | −12 to −14 top, +4.4 to +5.6 bottom | 0.4 | fine |
| Palm ramp, z 15 | bending | across | 1.2 | 0.07 | fine |
| Channel lip (screen: 300 N uplift) | bending σ_x | in-plane | 6.2 | 0.18 | fine |
| Thumb wall, 200 N design push | bending | in-plane | 9.0 | 0.26 | fine |
| Thumb wing, 100 N down at the tip | bending | in-plane | 18.4 / 26.0 isolated (screen); about 9 to 13 shared | 0.3 to 0.75 | S-11 |
| Sled centre bridge, y 0 | tension + bending | in-plane | 7.6 | 0.22 | fine |

---

## Findings

### S-01 Grip teeth snap at the root: bending across the layer line
- **Severity:** critical
- **Where:** `adjustable_crimp_a/b`, index teeth. `build.py` lines 47 to 51 (parameters) and 148 to 153 (`index_teeth`): 30 mm (X) × 2 mm (Y) fins hanging from the channel roof at z 16, with tips at z 13 (tooth 1, local −20) and z 14 (tooth 2, local −30).
- **Evidence:** The horizontal section at z 15.9 of `assembly/adjustable_crimp_b.stl` gives two 30 × 2 mm roots totalling 120 mm², at y 24 to 26 and 34 to 36. Tooth 1 bears over z 13 to 15, so its resultant is at z 14, 2 mm below the root. Root section modulus is S = 30·2²/6 = 20 mm³.
  - Two thirds of 1000 N on tooth 1: σ = 667 × 2 / 20 = **67 MPa**. All of it on tooth 1: **100 MPa**. If tooth 2 touches first (arm 1.5 mm): **75 MPa**. Shear is only 8 to 17 MPa.
  - The 0.25 mm fit per face and FDM pitch error (±0.05 to 0.1 mm) make it likely that one tooth carries the whole load. That tooth deflects only about 0.07 mm at 500 N, so it never brings the second tooth into contact.
  - The root lies on a horizontal plane, so this is tension across layers, against 18 to 23 MPa. Using the 18 to 35 MPa range of the sources, tooth 1 cracks at 180 to 350 N, so **the lock holds roughly 270 to 525 N total.**
  - In print orientation the teeth start 1.8 mm (tooth 1) and 2.8 mm (tooth 2) above the bed, under a 31 mm open channel. They print in mid-air on support, and their roots fuse into the roof's first bridged layer, which slicers print with bridge flow and fan, i.e. the weakest bond in the part. The v18 note that the teeth "print as the first layers" (`build.py` line 557) is wrong.
  - `DESIGN_DECISIONS.md` checked only bearing (11 MPa) and root shear (8 MPa), never root bending.
- **Effect on a PETG prototype:** Two untrained adults at full effort (250 to 400 N each, and the sled carries the weaker one's force) are at the failure load. Recreational climbers are past it. Tooth 1 shears off flush with the roof along a layer line, then tooth 2 goes. The grip then slides outward until its face reaches the palm wall, and the round is void. Even side-printed with the root in-plane, 67 MPa is twice the in-plane strength, so changing the orientation alone does not fix it.
- **Fix:** The tooth and land must share one 5 mm pitch, minus 0.5 mm of fit. That is about 4.5 mm of thickness between them, and it caps both.
  - **Path A** keeps the 5 mm steps and the 5 parts, and reaches roughly the 1000 N service load:
    1. Print the grip on its side (X vertical). Widen the crimp from 78 to 80 mm so its end is flush with the 80 mm base and lies on the bed.
    2. Raise the rib top from 15.0 to 15.8 mm, which leaves a 0.2 mm gap to the 16.0 roof. Keep the roof at 16.6 over local −46 to −32, where the tail drops 0.7 mm during release.
    3. Make the engagement shallower: notch floor at 14.0 instead of 13.0, i.e. 1.8 mm deep.
    4. Taper the teeth and notches like gear teeth, 14° per flank. Tooth about 2.7 mm at the roof; land about 2.7 mm at the notch floor; 0.25 mm fit kept.
    - Result: tooth arm 1.1 mm and S ≈ 36 mm³, giving **20 MPa in-plane at a 2/3 share (ratio 0.59) and 30 MPa with one tooth (0.88)**.
    - The 14° flank pushes the tooth upward with 0.25 F = 250 N, less than the 490 to 740 N couple pressing the front down, so the teeth stay seated under load.
    - Release: tilt = atan(1.8/20) + 1° = 6.1°, needing 0.64 mm of hook lift against the 1.15 mm catch.
    - Cost: a sideways print with supports in the channel and groove ceilings (check with the "v18 PETG Printability Review" card), and a rerun of the release checks. It does **not** clear S-02.
  - **Path B** meets the brief's proof load: index pitch 10 mm, teeth and lands 4.75 mm (S = 113 mm³), 1.8 mm engagement, rib top 15.8.
    - Result: **tooth 9.7 MPa** (ratio 0.29 in-plane if side-printed, 0.54 across layers if flat) and **land 8.0 MPa across layers (0.44)**, both with all 1000 N on one tooth.
    - Cost: the steps become 10 mm. To keep 90/85/80/75, add a second grip per player with the crimp 5 mm further out, i.e. four grips. That changes the part list, so it is the user's call.

### S-02 Sled notch lands bend across the layer line at the notch floor
- **Severity:** critical (at the 1000 N service load it is at its strength, and it fails the 2000 N proof)
- **Where:** `low_captured_sled`, rib notches. `build.py` line 176 (rib, z 10.8 to 15) and lines 161 to 164 (`index_notches`: 2.5 mm slots at 5 mm pitch, y 20 to 45, floor z 13, cut right through the 30 mm rib).
- **Evidence:** The z 14 section of `assembly/low_captured_sled.stl` gives lands at y 21.25 to 23.75, 26.25 to 28.75 … 41.25 to 43.75: 2.5 mm thick, 30 mm long, 2 mm tall, each a free cantilever off the z 13 plane. With 667 N at z 14: σ = 6 × 667 × 1 / (30 × 2.5²) = **21 MPa**. With one tooth taking 1000 N: **32 MPa**. Shear 9 to 13 MPa. Across layers, against 18 to 23 MPa. The notch-floor corners are sharp 90° steps (S-07). The sled must print flat, because standing it up would put its main tension across layers, so the orientation cannot fix this.
- **Effect on a PETG prototype:** Once the teeth are fixed, the land loaded by tooth 1 is next to crack. It delaminates at z 13 and folds over, the grip jumps one notch (5 mm) under load, and the land next to it then takes the full load.
- **Fix:** Only Path B in S-01 (10 mm pitch, 4.75 mm lands, 1.8 mm engagement) brings the land under half its across-layer strength (8.0 MPa, ratio 0.44). Path A tapering gives lands about 2.7 mm at the root and a 0.9 mm arm, i.e. 16 MPa at 2/3 share (ratio 0.9). That is better than now but still at strength. Add 0.5 mm radii at the notch floor corners in both cases (S-07). Cost: as in S-01.

### S-03 Tail hook: uplift carried on layers 1 to 3, with a wedge that splays a 3.7 mm leg
- **Severity:** critical (fails the brief's 2000 N proof; at 1000 N it is near strength on several sections)
- **Where:** grip `hook_female_profile` (`build.py` lines 142 to 146) against the sled `male_rail_profile` (lines 166 to 167); grip legs and roof (`cartridge()`, lines 189 to 201).
- **Evidence:**
  - **Uplift R.** The couple is F × (z_f − 14) = 9.8 to 14.8 N·m. The front reaction is first at the tooth-1 bottom, which seats on the notch floor with zero gap, 20 mm from the hook centre: R = 490 to 740 N. If the reaction is instead at the deck, 35 to 40 mm away: R = 245 to 370 N.
  - **Contact.** The flanks of the grip lip and the rail are parallel (dx/dz = 1.364, i.e. 36.3° above horizontal). The lip catches after 1.15 mm of lift, matching build.py's measured 1.2 mm. The contact then covers rail z 12.35 to 13.0, a 1.10 mm strip on each flank. In the grip's own print that strip is z 11.20 to 11.85, **the first 0.65 mm of the print, i.e. layers 1 to 3**. Horizontal engagement is only 0.89 mm per flank. Contact area: 4 flanks × 12 mm × 1.10 mm = 52.8 mm². At R = 615 N: normal load 763 N, bearing 14.5 MPa.
  - **Peel.** The bottom three layers are pulled down off the leg above them: 7 to 17 MPa across layers (R 300 to 740 N).
  - **Wedge.** Each flank pushes its leg outward with 0.73 R / 4 = 55 to 136 N. The outer leg (x 36.2 to 40.0, measured 3.7 to 3.8 mm thick, hanging 5.4 mm) bends at its root, z 16.6, a horizontal plane: **11.5 to 25 MPa across layers** at R 615 to 740 N, for an effective length of 22 mm or 12 mm.
  - **Roof.** The roof above each groove is measured at 2.2 mm (z 16.6 to 18.8). It carries the same corner moment as the top of a portal frame: **32 to 39 MPa in-plane** at R 615 to 740 N.
  - **Elephant foot.** Bambu Studio's elephant-foot compensation trims layer 1 inward, and layer 1 is exactly the flank that bears.
- **Effect on a PETG prototype:** Under a hard squeeze the outer legs open, the first layers at the lip whiten and peel, and the tail rides up. With the teeth already weak (S-01), the grip tips out of the rib and the tail can lift off the rails.
- **Fix:**
  1. Side-print the grip, as in S-01 Path A. Peel and leg-root bending then lie along the layers, and the lip no longer sits on layer 1.
  2. Make the grip top 2 mm thicker: top from 18.8 to 20.8, raising the crimp to 30.8 and the palm crest to 35.8 so the 10 mm crimp and 5 mm palm offsets stay. The roof over the grooves goes from 2.2 to 4.2 mm, and its bending falls by (2.2/4.2)² to 9 to 11 MPa. The same change helps S-04.
  3. Put 0.8 mm radii at the roof-to-leg corners of each groove (x ±21.7 and ±36.3 at z 16.6). The rail-top corner stays more than 0.25 mm clear.
  4. If the grip stays flat, set elephant-foot compensation to 0 for the grips.
  - Cost: 2 mm more stack height (frame 35.8 mm tall, well inside the bed), and the release and motion checks must be rerun.

### S-04 Grip body between teeth and crimp is a thin hollow shell carrying the whole couple
- **Severity:** major (needs a test print; under 1.5x in-plane margin at 1000 N, and fails the 2000 N proof)
- **Where:** grip base, local y −20 to −7 (`build.py` lines 190 to 197: an 80 × 7.6 mm base hollowed by the 31 mm channel and two 14.6 mm grooves).
- **Evidence:** Sections of `assembly/adjustable_crimp_b.stl` at local y −12 and −25: A = 301.5 mm², centroid z 16.27, I = 1292 mm⁴, top 18.8, bottom 11.2. Legs measure 6.2 and 3.7 mm; the roof is 2.8 mm over the channel and 2.2 mm over the grooves. Moment = couple minus the offset of the axial force = 10.0 to 12.5 N·m. With fingers at z 26.3 to 28.8: **+23 to +28 MPa tension** on the top surface, at the crimp root, and **−36 to −46 MPa compression** at the leg bottoms. In-plane, against 34 MPa tensile. At hp 60 and 65 (80 and 75 mm reach) the crimp overhangs the end of the sled, so the full moment applies. At hp 50 the deck under the crimp can take part of the front reaction once the grip has bent 0.2 mm, cutting the stress by 35 to 50 %. The highest tension is at the sharp corner where the crimp's inner (finger) face meets the top, which also carries the crimp root's own bending (S-07).
- **Effect on a PETG prototype:** The grip may visibly bow under a hard squeeze. A crack can start at the crimp's inner root corner and run across the top. Over many rounds the grip may take a permanent hog, so it no longer seats flat.
- **Fix:**
  - Make the grip top 2 mm thicker (S-03 fix 2). I goes from 1292 to 2651 mm⁴, giving **18.8 MPa tension and −29.4 MPa compression** with fingers at the new crimp top (30.8): −35 %.
  - Add a 1.5 mm radius at the crimp inner-face root. Keep the 10 mm hook face vertical above that radius.
  - The section cannot get wider (the frame channel between the lips is 82.5 mm) or deeper downward (rib and rails), so the 2 mm added on top is the only cheap gain.

### S-05 Sled tension section at the notched rib: 28.4 MPa nominal in-plane plus a sharp notch
- **Severity:** major
- **Where:** `low_captured_sled` at the notch stations y ±20 to ±45 (`build.py` lines 173 to 187; `structural_screen.json`).
- **Evidence:** My section of the exported sled agrees with the screen: at y 20, A = 645.9 mm², centroid z 9.33, I = 4473 mm⁴. With the finger force line at z 23.8 to 28.8: **21.5 to 28.4 MPa** at the top fibre (rail top, z 15.5) and 13.4 to 17.5 MPa at the notch floor (z 13). That is in-plane tension along Y (good orientation), but 0.63 to 0.84 of 34 MPa. The notch floor is a sharp 90° step across the whole rib, which adds a stress concentration of typically 2 to 3x for a printed corner (my estimate, not computed). Free, the sled would bow about 0.48 mm over the 40 mm between the 90 mm-reach teeth (E 1810 MPa), against a 0.5 mm clearance to the lips, so the frame does not relieve the 90 mm setting. At longer tooth spans (75 mm reach, 70 mm span) the lips start to share the bending.
- **Effect on a PETG prototype:** It survives a few squeezes at 1000 N, but a crack can start at a notch-floor corner and grow over rounds (S-08). It fails the brief's 2000 N proof (ratio 1.7 nominal).
- **Fix:**
  - Rib top 15.8 and notch floor 14.0, as in S-01 Path A/B: [option_sled_rib.py](strength/option_sled_rib.py) gives **24.7 MPa** (−13 %).
  - 0.5 mm radii at the notch-floor corners.
  - 8 walls and solid infill running along Y (see Print settings).
  - Beyond that, the top fibre is the rail top. A deeper rail and rib (more height above the centroid) is the next lever, which is the same 2 mm stack increase as S-03.

### S-06 Seam socket outboard wall (half B) is pushed outward by the dovetail wedge when the seam opens
- **Severity:** major (no load on a table; overloaded if hand-held or lifted)
- **Where:** `compact_frame_b`, seam sockets at x ±58 (`build.py` lines 58 to 63 and 90 to 103; the boss spans x 46 to 70).
- **Evidence:**
  - The z 2 and z 12 sections of `assembly/compact_frame_b.stl` show the outboard wall is 6.68 mm thick at y 0.3, 5.36 at y 3 and **3.90 at y 6** (its root, where it joins the boss). The inboard side is backed by the floor and lip.
  - The flank taper is 4/8, i.e. 26.6° off the pull axis, so each flank pushes sideways with a force equal to the whole tooth tension.
  - Seam opening, hinged near the boss top: palm load line at z 20 to 28 against the seam section (A = 1430 mm², centroid z 7.4, top z 19), with the tooth tension resultant at z ≈ 6.3. Total tooth tension 80 to 970 N, i.e. 40 to 490 N per tooth and per outboard wall. Wall root bending (3.8 × 19 mm, arm 3.7 mm): **3 to 39 MPa in-plane**. The likely case (palm at z 24) is 16 to 25 MPa.
  - On a table, the palm down-force closes the seam first (Load paths), so the teeth carry almost nothing.
  - The socket's inner corners at y 6.2 are sharp.
- **Effect on a PETG prototype:** In normal table play, nothing. If someone plays it in their lap, or lifts it by the palm ends while squeezing, the outboard wall can crack at its root and the teeth can unzip sideways.
- **Fix:**
  - Extend the seam boss outward from x 70 to 73 mm, which makes the wall 6.9 mm at its root (bending ×0.31). The frame stays inside the 234 mm footprint set by the thumbs.
  - 1.0 mm radii at the socket inner corners, with 1.2 mm on the matching tooth-head corners to keep the 0.2 mm fit.
  - 1.0 mm radii at the tooth-root corners on half A. The free-space wedge there is 63°, sharper than 90°.
  - Cost: about 5 g of PETG.

### S-07 Sharp internal corners at stressed sections: fillets to add
- **Severity:** major (each one multiplies the local stress by 2 to 3x and starts fatigue cracks)
- **Where / fix:**

| Corner | Part, `build.py` line | Stress there | Radius | Print note |
|---|---|---|---|---|
| Grip tooth root at the channel roof (both Y faces) | grip, 148 to 153 | S-01, across layers | 0.8 mm | in-plane if side-printed |
| Notch floor corners (z 13) | sled, 161 to 164 | S-02 and S-05 | 0.5 mm; chamfer the tooth bottom edges 0.6 mm to match | prints as a slightly narrowing slot, no support |
| Groove roof to leg corners (x ±21.7, ±36.3, z 16.6) and channel roof corners (x ±15.5, z 16) | grip, 195 to 197 | S-03 | 0.8 mm (rail top corner stays clear) | – |
| Crimp inner-face root (local −7, z 18.8) | grip, 199 to 200 | S-04 plus crimp root | 1.5 mm | below the 10 mm hook face |
| Rail foot at the deck (z 11; 36° acute free wedge under the dovetail) | sled, 166 to 175 | rail neck tension, 1.5 to 3.6 MPa across layers | 0.5 mm | clear of the seated lip by more than 1 mm |
| Seam socket inner corners (y 6.2) | frame B, 90 to 103 | S-06 | 1.0 mm (tooth-head corners 1.2 mm) | vertical edges, free |
| Seam tooth root corners on half A (y 0) | frame A | S-06 | 1.0 mm | vertical edges, free |
| Channel lip underside to side wall (x ±46.37, z 9.9) | frame, 110 to 112 | lip bending, and helps the lip print | 0.8 mm (sled base corner stays clear) | partly self-supporting |
| Thumb wing junctions (wall / brace / root block to frame, in plan) | frame, 126 to 133 | S-11 | 3 mm | vertical edges, free |

- **Evidence:** All of these are boolean box or prism corners with no radius in `build.py`. In a print they come out with the bead radius of about 0.2 mm, which is effectively sharp.
- **Effect on a PETG prototype:** Cracks start at these corners first, and whitening shows there after hard rounds.
- **Cost:** a few lines in `build.py` each. The interference and motion checks must be rerun.

### S-08 Fatigue over many rounds: the grip lock is far above a 10^4-cycle stress
- **Severity:** major
- **Where:** all grip-lock sections (S-01 to S-05).
- **Evidence:**
  - The brief (`DESIGN_BRIEF.md` line 190) allows about 10 maximal rounds per player per session. Each round loads both grips, the sled and the frame once, so 100 sessions is about 2 × 10^3 cycles and 1000 sessions about 2 × 10^4.
  - FFF-PETG tension-tension fatigue at 10^6 cycles is about 15 to 25 % of UTS (literature summary above).
  - My interpolation, a Basquin line from UTS at N = 1 to 20 % at 10^6, puts the allowable at about **41 % of UTS at 2 × 10^3 cycles and 34 % at 10^4**: about 12 to 14 MPa in-plane and 6 to 7 MPa across layers.
  - Over that line: everything in S-01 to S-05, even after the Path A fixes. Under it: the frame halves (≤ 0.4) and the crimp root.
- **Effect on a PETG prototype:** The sled and grips are consumables. Expect whitening at the notches and the hook within dozens to hundreds of hard rounds, then cracks.
- **Fix:**
  - Path B in S-01, together with the fillets in S-07.
  - Treat the grips and sled as replaceable (they are small: 34 g and 100 g).
  - Write a check into the instructions: whitening at a notch floor or at the hook lip means reprint.

### S-09 Creep and heat
- **Severity:** minor
- **Where:** whole device.
- **Evidence:**
  - v18 has no preloaded joint (no fasteners, no snap preload), so nothing is stressed at rest and there is no static creep or relaxation. That is a real gain over v16 and v17.
  - Rounds last seconds. Under load, though, the grip-lock stresses exceed 50 % of strength, which is where PETG creep turns non-linear (literature summary) and above the brief's limit for sustained stress (line 258).
  - The "Endurance: hold 50 % of own max" mode in the brief (O11) would hold that for minutes.
  - HDT is 68 to 71 °C, and a parked car exceeds that in summer.
- **Effect on a PETG prototype:** Tooth and land edges round over and the index gets sloppy, which is permanent set rather than creep rupture. Left in a hot car, the 234 mm frame halves can warp and the sled can bow.
- **Fix:** Covered by S-01 and S-02. Add to the instructions: "do not leave in a car or in sun; no endurance holds above half effort until the index is redesigned".

### S-10 Drop and impact
- **Severity:** minor
- **Where:** whole device.
- **Evidence:**
  - Masses from the exported volumes at 1.27 g/cm³: frame A 264.6 g, frame B 256.8 g, sled 100.5 g, grip 34.0 g; about 690 g assembled. A drop from 0.75 m is about 5 J.
  - Across-layer Charpy is a third of in-plane (10.6 against 31.5 kJ/m², PETG HF TDS).
  - The frame's exposed features (thumb wings, palm, seam teeth) take a fall in-plane.
  - The across-layer features exposed to a fall are all on the grips: the hanging teeth, the first-layer hook lips and the crimp root.
  - An unloaded grip is not held down: its front lifts 6.7° freely, so it can fall out in a drop and land on its 2 mm teeth.
- **Effect on a PETG prototype:** The frame survives table-height drops. A loose grip may chip a tooth.
- **Fix:**
  - None needed beyond S-01 and S-03.
  - 0.5 mm chamfers on the outer corners of the thumb wings and the palm ends, to avoid chipped corners.
  - Store the grips off the sled.

### S-11 Thumb wings under a downward push (someone leaning on them)
- **Severity:** minor
- **Where:** frame thumb walls and braces (`build.py` lines 126 to 133).
- **Evidence:**
  - The screen's isolated values for a 100 N downward load at the tip: wall 18.4 MPa, brace 26.0 MPa (`structural_screen.json`).
  - The wall and brace share a tip, so each carries roughly half: about 9 to 13 MPa in-plane, ratio 0.3 to 0.4.
  - Someone pushing up off a wing to stand (about 300 N) gives 28 to 40 MPa, at or past the in-plane strength.
  - In normal use (a 200 N thumb push along −Y) the wall sees 9 MPa in-plane bending, fine. Euler buckling of the brace in compression is 2450 N, also fine.
- **Effect on a PETG prototype:** In normal play, fine. A wing can crack at its root if leaned on hard.
- **Fix:**
  - Raise the brace and root block from 14 to 18 mm between x 48 and 73. This stays outside the thumb contact patch at z 1.5 to 12.5, x 58 to 115.5, and raises S by 1.65x.
  - 3 mm plan radii at the junctions (S-07).
  - Cost: about 4 g each.

### S-12 Strength-relevant notes in v18 are stale or wrong
- **Severity:** minor
- **Where:** `build.py` lines 54, 542 and 555 to 557 (copied into `model.json` `parameters.fastening`, `status` and `print_notes`); `DESIGN_DECISIONS.md` line 50.
- **Evidence:**
  - "Grip teeth stand 2.5 and 1.25 mm proud … print as the first layers". The geometry has teeth of 2.0 and 1.0 mm hanging from the roof, starting 1.8 and 2.8 mm above the bed.
  - "Seam teeth … 14 mm pitch, 6 mm wide … 10 mm … 0.25 mm clearance". The geometry has one tooth per side, 10 mm wide at the seam plane, 16 mm at the head, 0.2 mm fit.
  - DESIGN_DECISIONS says "8 mm wide leaving its half". The prism starts 2 mm inside half A, so the neck at the seam plane is 10 mm (measured: 399 mm² for both teeth at y 0.5).
  - `status` says "held by integral snap latches"; there are none.
  - `fastening` says "two reinforced frame keys retained by … D-flat screws"; there are none.
- **Effect on a PETG prototype:** A builder following the print notes would expect no supports under the teeth and the wrong fit.
- **Fix:** Regenerate those strings from the parameters in v19.

---

## Print settings the builder should state

Generic PETG, 0.4 mm nozzle, A1 / P1S / X1C class.

| Part | Orientation | Layer | Walls | Top / bottom | Infill | Notes |
|---|---|---|---|---|---|---|
| Frame halves | flat as planned, Z up (all frame loads are in-plane) | 0.20 mm | 6 (about 2.6 mm) | 5 / 5 | 100 % (about 265 g each), or 40 % gyroid with a 100 % modifier over the seam boss (x 40 to 75, \|y\| < 20) and the palm block | brim for warp; seam walls vertical, no supports in the sockets |
| Sled | flat as planned (standing it up would put its tension across layers) | 0.16 to 0.20 mm | 8, so the rib, lands and rails are solid perimeter | 6 / 6 | 100 %, solid infill direction along the sled's long (pull) axis (Bambu Studio: Strength, infill direction; confirm in the preview) | slow outer walls on the rails and notches |
| Grips | **on the side, X vertical**, after widening the crimp to 80 mm (S-01). Grip loads then all lie along the layers | 0.12 to 0.16 mm | 8 | – | 100 % | supports only in the channel and groove ceilings, kept off the hook flanks and tooth faces. If printed flat: elephant-foot compensation 0, and the teeth need supports |

All parts:
- Dry the PETG first (the brief: 70 °C for 8 h, line 257).
- Print at the top of the filament's nozzle range, with part cooling at about 30 to 40 % outside bridges and overhangs, for layer adhesion. This is shop practice, not a sourced number.
- No ironing on sliding faces.
- Before trusting a set, do the brief's acceptance test (line 269): a grip and sled coupon proof-loaded through a finger bar. A luggage scale and a strap will show S-01 within one pull.

---

## Checked and fine

- **Crimp bar root** (z 18.8): bending 2.9 to 3.9 MPa and shear 0.9 MPa across layers at 1000 N; 2.3 MPa at a 2000 N stop impact.
- **Win stop.** Grip face on the palm wall: 880 mm², 1.1 to 2.3 MPa. Hand-mass impact goes from the crimp face straight into the solid palm wall.
- **Palm ramp.** Solid block. Bending 1.2 MPa at z 15 (section 2612 mm²); shear on horizontal planes under 1 MPa.
- **Frame halves in compression.** Off the table, at y 60 (866 mm², I 18160 mm⁴): −12 to −14 MPa at the top, +4.4 to +5.6 MPa at the bottom, all in-plane. On a table, lower.
- **Seam in a normal squeeze.** Compression on the 1034 mm² bearing faces (1 to 2 MPa). Neck tension 0 to 2.6 MPa on 380 mm², in-plane. Flank bearing 2.6 to 6.6 MPa on the measured 151.8 mm².
- **Channel lips.** 6.2 MPa in-plane under 300 N uplift (screen). Lip roots are vertical planes, so bending is along the layers.
- **Sled centre bridge** (y 0): 7.6 MPa. **Rib-to-deck shear** at z 11: 0.7 MPa. **Sled base flanges** under the lips: bending in-plane.
- **Sled rail neck** at z 11: 1.5 to 3.6 MPa across layers (fillet in S-07).
- **Thumb walls and braces under the design thumb push** (200 N): 9 MPa in-plane. Brace Euler load 2450 N.

**Not checked:** no FEA, so frame and sled contact sharing and the true tooth and lip contact are idealised. No slicing, no physical test. Hand, skin and printability questions are left to the other reviewers. The TDS figures come from search extracts, not from the PDFs.
