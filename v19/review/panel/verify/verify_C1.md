## K-11 Grip tooth roots bend across the layer line

**Effect claimed.** Printed flat, tooth 1 (root 30 x 2 mm on the plane Z 16, S = 20 mm3) sees 67 MPa with two thirds
of 1000 N and 100 MPa with all of it, across the layers. It cracks at 180 to 350 N on the tooth, so the lock lets
go at 270 to 525 N of pull (S-01) or 300 to 500 N (M-06), and the grip slides to the palm wall.

**Test.**

1. *Formula and direction.* sigma = 6 P a / (b t^2) is the gear-tooth form and is the right nominal stress for a
   stubby fin. b = 2 x `index_tooth_half_x_mm` = 30, t = `index_tooth_width_mm` = 2.0 (`build.py:50`). Player B
   pulls the grip outward (+Y), the land pushes the tooth's outward face inward, so the outward root corner is in
   tension normal to the plane Z = 16 (`index_channel_roof_z_mm`, `build.py:51`). That plane is a layer plane in
   the flat print `model.json` states. Nothing else stops the grip along the pull: the hook and the front contact
   only carry the couple. The reviews read the load path correctly.
2. *Where the load sits.* Both reviews put it at Z 14 (seated grip, uniform bearing, arm 2.0 mm). Under load the
   grip is rocked tail-up 1.57 to 2.24 degrees (M-07, re-run). Tooth 1 lifts off the notch floor, its root rises to
   Z 16.45 (setting 50) or 16.14 (setting 65), and its face leans back from the land wall, so it meets the land at
   the land's top edge first (contact band Z 14.92 to 15.00). With 0.02 to 0.05 mm of interference the resultant
   is at Z 14.41 to 14.83 (measured, `verify_C1.py rocked`; 0.02 to 0.05 mm is my estimate, calculated, of the
   local contact compression at 250 to 600 N). Arm on the tooth root: **1.3 to 2.0 mm**, against 2.0 claimed. The
   claim sits at the top of the range, not outside it.
3. *Share.* In the nominal loaded pose tooth 2 touches 0.004 to 0.008 mm after tooth 1, with only 0.28 to 0.47 mm
   of depth in the rib: one to two layers of a tip that prints on support (measured, `verify_C1.py rocked`). A
   rigid-interference split gives tooth 1 67 to 79 % (measured, same run). The loaded contact gives about 0.13 to
   0.16 mm at 400 N (calculated: tooth
   0.07, land 0.04, local 0.02 to 0.05), so a pitch error of 0.05 to 0.1 mm between the 10 mm tooth spacing and
   the notches puts about 80 to 100 % on the tooth that leads. Share on the leading tooth: two thirds to all, as
   claimed. The 0.25 mm fit does not decide this; it is taken up equally at both teeth.
4. *Strength of this root.* Grip sliced flat with supports, the only way the teeth print (P-02). Each tooth is
   five beads along X, 93 % full. The first roof layer over it, the layer the root hangs from, is a Bridge
   feature: lines along X, bead 0.072 mm2 (`thick_bridges` 0), 50 mm/s, fan 90 % against 40 % on the other
   layers. Above it is one solid layer, then 15 % grid infill (measured, `verify_C1.py slice`). So 18 MPa is not a
   pessimistic figure for this bond, and in the Standard profile the root hangs from 0.4 mm of skin, which no
   review rated and this check does not rate either.
5. *Stress at the pulls adults reach* (calculated, sigma = share x F x a / 20, MPa):

   | Pull F (N) | Share 2/3, a 1.31 (best corner) | Share 2/3, a 2.0 (M-06, S-01) | Share 1, a 2.03 (worst corner) |
   |---|---|---|---|
   | 250 | 10.9 | 16.7 | 25.4 |
   | 400 | 17.5 | 26.7 | 40.6 |
   | 600 | 26.2 | 40.0 | 60.9 |
   | 1000 | 43.7 | 66.7 | 101.5 |

6. *After the break.* Tooth 2 has the same root and takes the load next. With both gone nothing stops the grip
   before the palm wall, 40 to 55 mm away with the sled centred (`win_travel`, `build.py:75`), with a full squeeze
   behind it.

Sensitivities, kept out of the headline. Friction at the hook lips and the front contact could carry 0.15 to 0.3
of the pull at a coefficient of 0.3 (calculated), which raises the threshold by up to 1.4 times. An off-centre
pull raises the stress at one end of the tooth by 1 + 6e/30. The across-layer bending strength in S-01's table
(48 MPa, another resin, a clean specimen) would double the threshold, but it does not describe a bridged root
with a square corner.

**Threshold** (all calculated, on the measured arms). The root holds while P x a <= sigma x b x t^2 / 6 =
90 t^2 N mm at 18 MPa: **360 N mm** for the 2 mm root (180 N mm at the 9 MPa target). With a = 1.3 to 2.0 mm that
is 180 to 275 N on the tooth: a pull of **180 N** (one tooth carries all, a 2.03) **to 410 N** (two-thirds share,
a 1.31). This is an outer bracket: 180 N pairs the smallest pull with the arm from the larger interference; with
the 0.02 mm arm at setting 50 (1.69 mm) the low end is 210 N. At 1000 N on one tooth the effect stops following
only if a <= 0.36 mm, or the root is at least 3.8 to 4.75 mm thick at the present arm (5.4 to 6.7 mm for 9 MPa),
or the root bond holds 65 to 100 MPa. Side-printed (34 MPa in-plane, 680 N mm) the same root lets go at 335 to
780 N of pull, still under 1000 N.

**Verdict: confirmed. Severity supported: critical.** The threshold at 18 MPa is 180 to 410 N; the claim's 270 to
525 N uses 18 to 35 MPa and the two-thirds share. Either range lies in or under the 250 to 400 N that the weaker
of two untrained adults pulls and under the 400 to 600 N of recreational climbers. It breaks in use, and it misses
the 9 MPa target by a factor of 5 to 11.

**Fix kind.** Cut P x a / t^2: a contact close under the root (rib top just below the roof, and less hook play so
the grip does not rock), a thicker root, teeth that provably share, a root that is in-plane and under solid
layers. A thicker root alone cannot do it inside a 5 mm pitch (5.4 to 6.7 mm needed for 9 MPa, 4.5 mm available
for tooth and land together; calculated); the other levers were not rated here.

**Not checked.** No load test and no FEA. The bond strength of the bridged root layer and the tear-out strength
of the 0.4 mm roof skin were neither measured nor calculated. The contact height is a rigid-interference bracket,
not an elastic contact solution. Only grip B, settings 50 and 65.

## K-12 Sled notch lands bend across the layer line at the notch floor

**Effect claimed.** The 2.5 mm land that tooth 1 bears on (30 mm long, 2 mm tall, S = 31.25 mm3, root on the plane
Z 13) sees 21 MPa with 667 N at Z 14 and 32 MPa with 1000 N, across the layers at a sharp corner, against 18 to
23 MPa. Once the teeth are fixed it is the next part to crack, the grip jumps a notch, and it fails the 2000 N
proof.

**Test.**

1. *Formula and direction.* sigma = 6 P a / (b t^2) with b = 30 (rib, `build.py:176`) and
   t = `hold_pitch_mm` - `index_tooth_width_mm` - 2 x `index_tooth_fit_mm` = 2.5 (`build.py:23`, `build.py:50`).
   6 x 667 x 1.0 / (30 x 6.25) = 21.3 MPa, and 32.0 MPa at 1000 N: the arithmetic is right. The tooth pushes the
   land outward, so the tension corner is the notch-floor corner beside the tooth, normal to the plane Z = 13
   (`index_notch_floor_z_mm`, `build.py:51`): a layer plane in the flat print, and the sled has no better
   orientation. The notches are cut 31 mm wide through the 30 mm rib (`build.py:163`), so each land is free at
   both ends.
2. *The arm is not 1.0 mm.* The claim puts the load at mid-height of the land, which needs a seated grip bearing
   over the full 2 mm. The loaded grip is rocked: the tooth is lifted, leans back, and bears from the land's top
   edge downward (K-11, item 2). At setting 50 the resultant is at Z 14.76 (0.02 mm of interference) to 14.41
   (0.05 mm), so a = 1.41 to 1.76 mm above the notch floor (measured, `verify_C1.py rocked`); the same wedge at
   settings 55 and 60 gives up to 1.81 mm (calculated from M-07's rock angles). Even 0.10 mm of interference
   leaves 1.29 mm. Arm: **1.4 to 1.8 mm**, so the stress per newton on the land is 1.4 to 1.8 times the claim's.
3. *One setting is exempt.* At setting 65 (75 mm reach) tooth 1 sits in the last notch and bears on the solid end
   of the rib, Y 46.25 to 54, 7.75 mm thick (measured contact at Y 46.25; `index_positions_mm`, `build.py:40`;
   rib end, `build.py:176`). Only tooth 2's land is thin there. The claim holds at settings 50, 55 and 60.
4. *Stress at the pulls adults reach* (calculated, sigma = share x F x a / 31.25, MPa; share on the loaded land
   two thirds to all, as in K-11):

   | Pull F (N) | Claim's basis: share 2/3 to 1, a 1.0 | Loaded pose: share 2/3, a 1.41 | Loaded pose: share 1, a 1.81 |
   |---|---|---|---|
   | 250 | 5.3 to 8.0 | 7.5 | 14.5 |
   | 400 | 8.5 to 12.8 | 12.0 | 23.2 |
   | 600 | 12.8 to 19.2 | 18.0 | 34.8 |
   | 1000 | 21.3 to 32.0 | 30.1 | 57.9 |

   Shear along the same layer plane is P / 75 mm2: 5.3 MPa at 400 N on the land, 13.3 MPa at 1000 N.
5. *Can a flat PETG sled hold 18 MPa at that corner?* About that, and not more. The 2 mm tooth slices as four
   walls and a gap fill (measured), so the 2.5 mm land is an all-wall feature standing on the rib and its root is
   an ordinary layer bond, not a bridge (inferred; the sled was not sliced). A clean across-layer specimen bends
   at about twice its tensile figure (48 against 23 MPa in S-01's table). A square corner with a bead-size radius
   takes back a factor of 2 to 2.5 (handbook shoulder factor at r/t about 0.05; estimate). So 18 MPa nominal at
   the corner is a fair expectation, neither safe nor pessimistic, and only if the layers under the land root
   are solid.
6. *Order of failure.* With 18 MPa on both and the arms above (settings 50 to 60), the tooth root lets go at 45
   to 80 % of the land's load, so in v18 as built the land is masked by K-11. With the tooth root in-plane at 34 MPa (grip
   printed on its side, nothing else changed) the tooth holds 335 to 465 N and the land 310 to 400 N: the land
   then governs or ties. "Next to crack once the teeth are fixed" is right, and the gap between the two is small.
7. *What happens then.* The broken land is pushed into the next notch and the next land takes the same load plus
   the jolt, so one notch is the least the grip jumps.

**Threshold** (all calculated, on the measured arms). The land holds while P x a <= 90 t^2 N mm at 18 MPa:
**562 N mm** for the 2.5 mm land (281 N mm at the 9 MPa target). With a = 1.4 to 1.8 mm that is 310 to 400 N on
the land: a pull of **310 N** (one tooth carries all) **to 600 N** (two-thirds share). The verdict does not rest on
the 0.02 to 0.05 mm estimate: at 0.10 mm of interference the arm is still 1.29 mm (measured), and the land cracks
at a pull of 435 to 655 N. On the claim's 1.0 mm arm it would be 560 to 845 N. At 1000 N on one land the effect
stops following only if a <= 0.56 mm, or the land is at least 4.0 to 4.5 mm thick at the present arm (5.6 to
6.3 mm for 9 MPa).

**Verdict: confirmed. Severity supported: critical.** The effect follows at a lower pull than claimed. The
threshold, 310 to 600 N, covers the 400 to 600 N of recreational climbers and touches the top of the 250 to 400 N
of untrained adults. At 1000 N the land is at 30 to 58 MPa, not 21 to 32, and at 2000 N twice that. Two untrained
adults at 250 N put 7.5 to 14.5 MPa on it: under 18, over the 9 MPa target. It is critical for v19 because it
governs as soon as the tooth root alone is made stronger.

**Fix kind.** A thicker land or a lower contact (a tooth that stays seated and bears over the land's full height:
no rock, clearance under the tooth tip), plus a radius at the notch floor; the orientation cannot help. Any fix
rated with uniform bearing (S-01 Paths A and B) needs re-rating with the edge-biased arm while the hook has play.

**Not checked.** No load test and no FEA. The sled was not sliced, so solid layers under the land root are
assumed. The corner factor is a handbook estimate. The arms at settings 55 and 60 are calculated from the
setting 50 measurement, not measured.

## Measurements (both clusters)

Script: `v19\review\panel\verify\verify_C1.py`. It reads v18 and writes only to
`v19\review\panel\work\verify_C1\` (`rocked_contact.json`, `grip_slice_root.json`). The rocked run ran once. The
slice ran twice with identical output: the first run left the slicer's own `result.json` in the worktree root, so
that file was removed, the script now starts the slicer inside the scratch folder, and the second run confirmed
nothing lands outside it.

**`python verify_C1.py rocked`** (the K-12 measurement; it also gives the K-11 arm). Grip B in the loaded pose
that `v19\review\mechanics\grip.py` builds: teeth backed 0.12 mm off the notch wall, rock about the tall tooth's
tip until the underside lands on the sled, then about the sled's end edge until the hook lips catch. The grip is
then pushed outward onto the notch wall. "Interference" is how far the rigid grip is pushed past first contact;
the centroid of the solid that tooth and land then share is where a contact whose pressure grows with penetration
puts the resultant. Millimetres.

| | Setting 50 | Setting 65 |
|---|---|---|
| Rock, stage 1 + stage 2 | 0.486 + 1.080 = 1.566 deg | 1.321 + 0.920 = 2.241 deg |
| Tooth 1 outward tip edge Z; depth in the rib | 13.449; 1.551 | 13.142; 1.858 |
| Tooth 1 outward root corner Z | 16.448 | 16.140 |
| Tooth 1 face lean over its engaged depth | 0.042 | 0.073 |
| Tooth 2 depth in the rib | 0.278 | 0.468 |
| Tooth 2 touches after tooth 1 by | 0.0037 | 0.0077 |
| Tooth 1 bears on | land Y 31.25 to 33.75 | rib end, from Y 46.25 |
| Contact band at 0.002 interference, Z | 14.922 to 15.000 | 14.945 to 15.000 |
| Resultant Z at 0.02 / 0.05 / 0.10 interference | 14.755 / 14.414 / 14.294 | 14.828 / 14.573 / 14.248 |
| Tooth root arm at 0.02 / 0.05 / 0.10 | 1.69 / 2.03 / 2.15 | 1.31 / 1.57 / 1.89 |
| Height above the notch floor at 0.02 / 0.05 / 0.10 | 1.76 / 1.41 / 1.29 | 1.83 / 1.57 / 1.25 |
| Tooth 1 share of the shared volume at 0.02 / 0.05 | 68 % / 79 % | 72 % / 67 % |

The wedge formula Z = 15 - interference / (3 tan(rock)) reproduces the measured resultants to 0.002 mm while the
band is shorter than the engaged depth. Calculated with it for setting 60 (rock 1.96 degrees, depth 1.73):
resultant Z 14.805 at 0.02 and 14.513 at 0.05, root corner Z 16.268.

**`python verify_C1.py slice`** (the K-11 slicer run). Grip B flat on the bed, supports on (normal, auto), Bambu
Lab A1 0.4 nozzle, 0.20mm Standard @BBL A1, Generic PETG @BBL A1: 2 walls, 15 % grid infill, 5 top and 3 bottom
layers, `thick_bridges` 0, `bridge_flow` 1, `bridge_speed` 50, `enable_overhang_bridge_fan` 1,
`overhang_fan_speed` 90, `fan_min_speed` 40. Extrusions clipped to the 30 x 2 mm footprint of tooth 1 and to the
channel roof between the teeth. Print Z is the top of the layer; assembly Z = print Z + 11.2.

| Print Z | Over tooth 1 | Channel roof between the teeth |
|---|---|---|
| 1.4 to 1.6 | support interface | support |
| 2.0, first tooth layer | Overhang wall 82 %, gap infill 18 %; 0.96 full | support below |
| 2.2 to 4.8 | inner wall 41 %, outer wall 40 %, gap infill 19 %, all along X; 0.93 full | support, interface at 4.35 and 4.6 |
| 5.0, first roof layer (root plane at 4.8) | Bridge 100 %, lines along X, bead 0.072 mm2; 1.08 full | Bridge 100 %; 0.99 full |
| 5.2 | internal solid infill; 0.95 full | internal solid infill; 0.95 full |
| 5.4 | sparse infill; 0.24 full | internal solid infill; 0.95 full |
| 5.6 to 5.8 | sparse infill; 0.14 full | sparse infill; 0.14 full |

Tooth 2 is the same from print Z 3.0. In the G-code the fan is at S102 (40 %) on ordinary layers and S229.5
(90 %) for the Bridge feature of the layer at print Z 5.0.
