# Crimp Battle v18: mechanics and assembly review

19 findings: 1 critical, 8 major, 10 minor. Measured on v18's exported STLs (`v18/assembly/*.stl`), not its `checks.json`.
1. **M-01 (critical):** the only thing that stops the halves parting vertically is the sled, and at the 90 mm setting's win stop only 0.21 mm of sled is left in the losing half. The frame is unlocked at the end of every round there.
2. **M-02 (major):** the seam fit is tighter than documented. Flank clearance is 0.10 mm at the tooth tips, not 0.2; slack is 0.21 mm, not 0.3; the butt faces are line to line; no lead-in, no draft, no elephant-foot relief.
3. **M-03 (major):** the written assembly and opening instructions cannot be followed with the grips on (489 to 13,558 mm3 of overlap). A working order exists and sweeps clean at 0.000 mm3.

Not checked: nothing was printed or sliced; no Bambu Studio run; strength numbers are hand calculations, labelled as such; hand and skin clearance was left to the ergonomics reviewer.

## The disassembly path, step by step

Start: assembled and in use, sled centred, both grips at the default 55 mm setting (start state overlap 0.000 mm3).
Every step was swept on the meshes: 0.25 mm steps in translation, 0.25 degree steps in tilt. Script: `mechanics/paths.py`, results `mechanics/out/paths.json`.

| # | Step | Moves against | Samples | Worst overlap |
|---|---|---|---|---|
| 1 | Grip B: tilt front up to 6.711 degrees | both halves, sled, grip A | 29 | 0.000 mm3 |
| 2 | Grip B: slide outward tilted, 55 to 86 | same | 125 | 0.000 |
| 3 | Grip B: lay flat at 86 | same | 28 | 0.000 |
| 4 | Grip B: slide outward flat, 86 to 101 (hook leaves the rails at 100) | same | 61 | 0.000 |
| 5 | Grip B: lift straight out, 0 to 40 mm | same | 161 | 0.000 |
| 6 to 10 | Grip A: the same five moves | both halves, sled | 404 | 0.000 |
| 11 | Bare sled: slide into half B, 0 to its backup stop at 55.287 | both halves | 223 | 0.000 |
| 12 | Half A: lift straight up 0 to 40 mm (teeth leave the sockets at 19 mm) | half B, parked sled | 161 | 0.000 |
| 13 | Sled: slide out of half B through its open seam end | half B | 502 | 0.000 |

**Worst overlap on the whole path: 0.000 mm3 over 1,694 samples.** Nominally it comes apart. The path is not
robust, though: the closest approach during step 12 is 0.000 mm (the butt faces slide on each other for the whole
19 mm), the flanks have 0.10 mm, and the parked sled clears the seam by 0.287 mm. See M-02 and M-05.

A shorter path also sweeps clean (867 samples, 0.000 mm3): take off only the grip on the parking side, park the
sled in that half, then lift **the half that holds the sled** (it carries the other grip away with it). Equally, the
empty half can drop downward, because the sockets are cut right through.

What fails (M-03): the instruction in `model.json`, "push the sled fully into one half again and lift the other half
straight up", with the grips on.

| As written | Result |
|---|---|
| Push the loaded sled to park, grip B at 50 / 55 / 60 / 65 | first blocked sample at 55.0 / 50.0 / 45.0 / 40.0 mm of 55.287 (the grip face meets the palm wall at 54.787 / 49.787 / 44.787 / 39.787); 489 / 5,867 / 11,064 / 13,558 mm3 |
| Lift half A with the loaded sled at its B stop | blocked from 0.5 mm; worst 2,839 mm3 |
| Grip B off, sled parked, grip A left on, lift half A | blocked from 6.25 mm (A's floor meets grip A's overhang); worst 2,642 mm3 |

---

## M-01 The frame's only vertical lock is the sled, and it lets go at the win stop

- **Severity:** critical
- **Where:** seam teeth and sled; `build.py` lines 83 to 84 (`stop_inner_y_mm`, channel length), 90 to 103 (`seam_teeth`, cut from Z -1 to 20), 476 to 478 (the lock check).
- **Evidence:**
  - With no sled, half A lifts straight out of half B with 0.000 mm3 of overlap at every 0.25 mm from 0.25 to 25 mm. The teeth are vertical prisms in through-cut sockets, so half A is equally free to drop.
  - The sled is the lock. Its length left in the losing half at each player's win stop, and the volume that blocks a 0.5 mm lift after all free play is taken up (`mechanics/sled.py`, `seam.py`):

    | Setting | Reach | Win travel | Sled left in losing half | Blocking volume |
    |---|---|---|---|---|
    | 50 | 90 mm | 54.787 | **0.213 mm** | **9.3 mm3** |
    | 55 (default) | 85 mm | 49.787 | 5.213 mm | 227 mm3 at 5.0 |
    | 60 | 80 mm | 44.787 | 10.213 mm | 457 mm3 at 10.0 |
    | 65 | 75 mm | 39.787 | 15.213 mm | 686 mm3 at 15.0 |
    | sled centred | | 0 | 55 mm | 2,520 mm3 |

  - 0.213 mm equals the seam's own 0.213 mm of Y slack, and the sled's corners are rounded 3 mm, so at the 90 mm setting the lock is nominally gone.
  - It is built in: parking needs `channel half >= sled length` and the lock margin is `sled half - travel`, so the margin at the longest travel can never exceed the 0.5 mm backup clearance.
  - With any grip removed the bare sled slides to 55.287 and the lock is zero. Nothing detents the sled at centre.
  - v18's own check (`centred_sled_blocks_vertical_separation`, 8,067 mm3) holds the sled fixed in space and only tests the centred position. The sled is free to rise 0.50 mm under the lips and sit 0.40 mm off the floor, so the halves shear 0.90 mm vertically even when locked.
- **Effect on a PETG prototype:** on a table, in play, both palms press the halves down and nothing moves. The moment someone picks the device up by one half after a win at the 90 mm setting, or carries it tilted so the sled slides to an end, or has a grip off, the other half falls away. At the default setting it hangs on 5 mm of 4 mm thick flange.
- **Fix:** give the seam a vertical hold that does not depend on the sled. Two options, with numbers:
  - **A (recommended): a snap detent arm on each seam boss.** On half A, an arm along the outer boss face reaching 14 mm past the seam: free length 22 mm, 2.4 mm thick in X, 8 mm tall (Z 0 to 8, printed on the bed, flexing in the layer plane), 1.2 mm slot behind it. A 0.8 mm ridge with 45 degree faces near its tip clicks into a matching groove in half B's outer boss face. Calculated: 0.6 percent strain at 0.8 mm deflection, about 4 N to deflect, about 15 N retention for the pair, against a half that weighs 1 to 2.6 N. Releases with a firm pull, no tool. Needs the boss widened to X = 74 first (M-10). Costs about 7 mm of seam-boss width per side (inside the 117 mm thumb wings) and a test print to tune the ridge.
  - **B: make the sled longer than the travel and park it in pockets under the palm.** Sled 122 mm (61 per half), rails and rib shortened to end at 50, backup stop moved to Y = 122.3 as a pocket 10.5 mm into each palm block for the sled's base and deck (Z 4.8 to 11.3, roof sloped at 55 degrees so it prints). Margin at the 90 mm setting becomes 6.2 mm. Costs the lower 271 mm2 patch of the grip-to-palm contact and makes the drop-in window 50.8 mm, so the sled must be nudged 5 mm aside to drop a grip in.
  - Either way, state in the instructions that the lock needs the sled across the seam.

## M-02 Seam fit is tighter than documented and has no lead-in

- **Severity:** major (needs a test print)
- **Where:** seam teeth and sockets; `build.py` line 101 (the socket offset), 63 (`seam_fit_mm=0.2`), 351 to 352 (halves clipped exactly at Y = 0), 466 to 467 (`bite`).
- **Evidence** (`mechanics/seam.py`, plan section at Z = 10):
  - Tooth: 10.0 mm wide at the seam plane (X 53 to 63), 16.0 at its tip (X 50 to 66), reach 6.0, Z 0 to 19, every wall vertical, no chamfer anywhere.
  - Socket: 10.35 mm at its mouth (X 52.824 to 63.176), 16.4 at Y = 6.2.
  - So the flank clearance in X is 0.176 mm at the seam and **0.102 mm at the tooth's tip corner** (0.09 mm normal to the face). Only the tip face has the stated 0.2 mm. The socket is offset 0.2 mm at Y = -2 and at Y = 6.2, which is not a parallel offset of the flank.
  - Measured free play of half A in half B: 0.213 mm apart in Y (documented as 0.3), **0.000 mm together** (the butt faces are both cut at Y = 0), 0.105 mm in X, 0.70 degrees of hinge, 0.73 degrees of roll.
  - Probes on the lift: half A offset 0.15 mm in X gives 3.5 mm3 of interference; pitched 1 degree gives 1.4 mm3.
  - The joint is a 19 mm long zero-draft slide. A sliding guide binds when the push is offset more than L / (2 x friction) from it: 24 to 32 mm here at full engagement, less while entering. The natural handholds (thumb wings, palm ramp) are 100 to 130 mm away.
- **Effect on a PETG prototype:** four surfaces must each be within about 0.05 mm for the teeth to drop in. PETG elephant foot (0.1 to 0.2 mm on the first layers) lands exactly where the tooth's bed-side edge meets the socket's bed-side edge at full seating, and on both butt faces. Expect the halves not to seat without filing, or to seat and then wedge when lifted by the far end.
- **Fix:**
  - Offset the socket properly: 0.30 mm normal to every flank and 0.30 at the tip. The Y slack rises to about 0.67 mm. That is harmless: in play the seam is in compression (M-11) and the slack only shows in handling.
  - Butt faces: 0.10 mm relief on each half above Z = 1, or simply a 0.6 mm x 45 degree chamfer on every bed-side edge of the seam faces, teeth and sockets.
  - Lead-in: 1.0 mm x 45 degree chamfer on the socket's top edges and the tooth's bottom edges.
  - Optional: 1.5 degrees of draft, tooth wider at the top, so the fit opens as soon as the half moves (then the half with the teeth is the one that lifts).
  - Tell the user to press or pull at the seam bosses, not at the far end.

## M-03 The written assembly and opening instructions do not work

- **Severity:** major
- **Where:** `model.json` `assembly_order` items 1 and 2 and `adjustment_instructions` item 5; `build.py` lines 549 to 551; `DESIGN_DECISIONS.md` lines 32 to 36 says the opposite.
- **Evidence:** tables above (`mechanics/paths.py`, sets D1 and A1).
  - `assembly_order` says fit both grips first, then park the sled and lower the other half. With a grip on the parking side the sled stops 0.5 / 5.5 / 10.5 / 15.5 mm short of park (settings 50 / 55 / 60 / 65), and the grip on the far side overhangs the other half's floor by 1.7 to 16.7 mm, so that half cannot come down from above: 2,839 mm3 of overlap.
  - `DESIGN_DECISIONS.md` has it right ("the grips cannot be on the sled while the frame closes").
  - v18's path checks never caught it: `frame_a_lowers_onto_parked_sled` has no grips in it, and `cartridge_swap_with_frame_open` tests the grip against the sled only.
  - A working order sweeps clean, 1,958 samples, 0.000 mm3 (set A2): bare sled into half B to park; lower half A; centre the sled; lower each grip in at hold position 101; slide it inward flat to 86; tilt 6.7 degrees; slide to the setting; drop.
- **Effect on a PETG prototype:** the builder follows the file, the sled will not park, and the natural response is force.
- **Fix:** rewrite both lists to the working order. Recommended wording of the short form: "Fit one grip. Park the sled in the half at the other end. Join the halves by lowering the half that holds the sled. Centre the sled. Drop the second grip in at the palm end." Add grips to the frame-closing check in `build.py`. No geometry cost.

## M-04 The seam bosses stick into the sled channel

- **Severity:** major
- **Where:** seam boss; `build.py` line 59 (`seam_boss_x_mm=[46.0,70.0]`) against the channel wall at X = 46.369 (line 16, `channel_lower_width_mm=92.738`).
- **Evidence** (`mechanics/boss_channel.py`): the boss's inner face is at X = 46.0, 0.369 mm inside the channel wall, for Y -18 to 18 and the full flange height. 121 mm3 of frame sits inside the nominal lower channel. Sled side play is **0.130 mm within 20 mm of the seam** and 0.4995 mm everywhere else. The seam's own 0.105 mm of X slack can shift one half's boss further in, leaving 0.025 mm.
- **Effect on a PETG prototype:** the sled has 0.26 mm of total side room across 91.7 mm exactly where it starts every round. Normal PETG width error closes that. The sled drags or sticks at centre and runs free elsewhere, which will read as a bad print rather than a design error.
- **Fix:** start the boss at the channel wall or outside it: `seam_boss_x_mm=[46.369, 74.0]` (the 74 also serves M-10). Costs nothing.

## M-05 The parked sled clears the seam by 0.287 mm

- **Severity:** major (needs a test print)
- **Where:** backup stop; `build.py` line 17 (`backup_stop_clearance_mm=0.5`), 83, 116.
- **Evidence:** park is at 55.287, the sled is 110.0 long, so its end sits 0.287 mm inside its own half. Probe: with the sled 0.3 mm proud of the seam, lowering half A gives 126 mm3 of interference; with half A also drawn back by 0.2 mm of its slack, still 41.7 mm3. The whole budget for sled length error, stop position error, elephant foot on both and any string is therefore about 0.5 mm. The backup stop ledge is only 1.5 mm long before the palm block starts (Y 110.287 to 111.787).
- **Effect on a PETG prototype:** the halves seat or do not seat depending on whether the sled was pushed hard home. Looks like the tooth fit being wrong.
- **Fix:** `backup_stop_clearance_mm=2.0`. The stop face then coincides with the palm block face at Y = 111.787 and the parked sled clears the seam by 1.79 mm. The grip face still meets the palm wall first at every setting. Costs nothing, but note it does nothing for M-01.

## M-06 Grip teeth: root bending was never checked (calculation)

- **Severity:** major (calculation, not a measurement; needs a load test)
- **Where:** grip teeth and rib notches; `build.py` lines 148 to 153 and 161 to 164; `DESIGN_DECISIONS.md` lines 17 to 19 ("the teeth only ever see the horizontal pull in bearing").
- **Evidence:** each tooth is a plate 30 mm wide, 2 mm thick along the pull, hanging 3 mm (tall) or 2 mm (short) from the channel roof at Z = 16. The rib top is at Z = 15, so there is a 1 mm free gap and the bearing resultant on the tall tooth is 2.0 mm below its root. v18 checks bearing (11 MPa) and direct shear (8 MPa) only. Bending at the root: stress = 6 F a / (b t2). If the teeth share by depth, the tall tooth takes two thirds: 6 x 667 x 2.0 / (30 x 4) = **67 MPa at the assumed 1000 N**, 33 MPa at 500 N. Printed flat as specified, that is tension across the layers, the weak direction (roughly 25 to 35 MPa for PETG). The lands between notches on the sled see the same kind of load: about 21 MPa across layers at 1000 N.
- **Effect on a PETG prototype:** a strong pull can snap a tooth off the roof, and the grip then slides to the palm wall. Likely threshold 300 to 500 N, well inside what a strong adult crimps.
- **Fix:** four teeth instead of two, at local Y -15, -20, -25, -30, heights 2.0, 2.0, 1.5, 1.0 (calculated to clear the rib at the measured 6.3 degree release tilt, not swept), one more notch at 50. That more than doubles bearing depth and halves the load per tooth. Lower the channel roof to Z = 15.4 forward of local Y -36 to shorten the lever. Add a 0.5 mm fillet at each tooth root. Better still, print the grips on their side (X vertical) so tooth and ledge loads run along the layers; that also cures M-08. Cost: one more notch, a slightly larger tilt to slide past it, an 80 mm tall grip print with a brim.

## M-07 Under load the tail lifts 1.2 mm before the hook catches, and the short tooth nearly leaves its notch

- **Severity:** major (needs a test print)
- **Where:** tail hook and teeth; `build.py` lines 43 (`hook_lip_drop_mm`, `hook_roof_z_mm`), 49, 142 to 146.
- **Evidence** (`mechanics/grip.py`, identical for both players):
  - Seated, unloaded: 0.000 mm3 overlap with sled and frame at all four settings. Free play: up 1.149 mm before the hook lips catch, down 0 (the tall tooth's tip rests on the notch floor; the underside floats 0.2 mm above the deck), 0.25 mm each way along the pull, 0.30 mm sideways, 0.67 degrees of yaw.
  - The pull acts about 10 mm above the teeth, so the grip rocks tail-up until the hook catches. Rocked on the meshes (about the tall tooth's edge until the underside lands on the sled's end, then about that end until the hook lips touch):

    | Setting | Rock | Tall tooth depth (of 2.0) | Short tooth depth (of 1.0) | Bearing area (of 90 mm2) |
    |---|---|---|---|---|
    | 50 | 1.57 deg | 1.52 mm | **0.25 mm** | 51 mm2 |
    | 55 | 1.74 deg | 1.60 mm | 0.30 mm | 54 mm2 |
    | 60 | 1.96 deg | 1.70 mm | 0.35 mm | 58 mm2 |
    | 65 | 2.24 deg | 1.82 mm | 0.43 mm | 62 mm2 |

  - The grip overhangs the sled's end by 2 to 17 mm, so the pivot is the sled's end edge, not the front of the grip.
  - The surfaces that catch are small: each hook lip is a triangle 1.19 mm wide and 0.87 mm tall in section over 12 mm, and it bears on the underside of the rail's dovetail flank, which is a 36 degree-from-horizontal overhang on the sled print.
- **Effect on a PETG prototype:** the documented 90 mm2 and 11 MPa are really 51 to 62 mm2 and 16 to 20 MPa, with the short tooth holding on by one to two layers. The grip visibly tips and clicks each time load comes on.
- **Fix:** the four-tooth layout in M-06 gives about 127 mm2 after the rock (calculated). Reduce the hook's free lift from 1.15 to 0.85 mm (`hook_lip_drop_mm` 0.55 to 0.25; the measured release needs 6.3 degrees, about 0.66 mm at the hook). Change the rail flank to 45 degrees so the catch face prints cleanly. Cost: slightly less tilt margin; test print.

## M-08 Grip teeth start in mid-air in the stated print orientation

- **Severity:** major (print; it decides whether the lock works)
- **Where:** `adjustable_crimp_a/b`; `model.json` `print_orientation` and `print_notes` item 4.
- **Evidence** (`mechanics/grip.py`, slab cuts of the mesh): underside on the bed, the tall tooth is a separate 30 x 2 mm island starting 1.8 mm above the bed and the short one starts at 2.8 mm. Neither touches the channel walls (30 mm tooth in a 31 mm channel). They hang from a 31 mm bridge 4.8 mm up. The note says they "stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers"; they are 2.0 and 1.0 mm deep and recessed 1.8 and 2.8 mm.
- **Effect on a PETG prototype:** without supports the teeth print as loose strands. With supports the bearing faces and the root are the support interface. Either way the lock's only load faces are the worst surfaces on the part.
- **Fix:** print the grips on their side (see M-06), or join each tooth to both channel walls (teeth 31 mm wide) and add supports only under the tooth tips. Correct the note. For the print reviewers to settle.

## M-09 The guide lips are a 5.1 mm flat overhang holding a 0.5 mm clearance

- **Severity:** major (print; flagged here for its mechanical effect)
- **Where:** frame guide lips; `build.py` lines 110 to 112.
- **Evidence** (`mechanics/sled.py`, section at Y = 60): lip underside flat at Z = 9.9 from X 41.27 to 46.37, over about 110 mm per half and closed at the palm end. Sled flange top at 9.4. Measured sled play: up 0.4995 mm, down 0.3999 mm, side 0.4995 mm (away from the bosses), free yaw 0.48 degrees, pitch 0.42, roll 0.50.
- **Effect on a PETG prototype:** an unsupported 5 mm overhang in PETG sags by a few tenths. If it sags 0.5 mm the sled is clamped. With supports, the sliding face is a support scar inside a 4.9 mm slot.
- **Fix:** chamfer the flange's top outer edge 3.0 mm x 45 degrees and make the lip underside a parallel 45 degree face 0.5 mm away. The flat overhang drops to about 1.8 mm. Costs 1.0 mm of flange edge thickness; the capture is unchanged.

## M-10 The seam's weak link is the outer socket wall, not the 151.8 mm2 "interlock" (calculation)

- **Severity:** minor (major if the device is ever used off the table, see M-11)
- **Where:** half B socket walls; `build.py` lines 59, 62, 473 to 475.
- **Evidence:** measured on half B: the wall outboard of each socket is 6.8 mm thick at the seam and **3.8 mm at its root** (X 66.2 to 70), a 6.2 mm cantilever, 19 mm tall, with a sharp inside corner. The inner wall is backed by the floor and lip. The flanks are at 26.6 degrees to the pull, so each wall takes a spreading force of 0.5 to 1.0 times the tooth's tension. At 500 N per tooth that is 18 to 34 MPa of bending at the root, in the layer plane. `DESIGN_DECISIONS.md` quotes 6.6 MPa, from a volume divided by a displacement that used a 0.3 mm bite the geometry does not have.
- **Effect on a PETG prototype:** fine for handling. If the seam ever carries the full pull in tension, the outer wall is the part that opens.
- **Fix:** widen the boss to X = 74 (outer wall 7.8 mm at its root) and round the socket's inside corners 1.0 mm. Costs 4 mm of boss width per side.

## M-11 Load path at the stops: the seam is in compression in play

- **Severity:** minor (a correction to the stated load case, with one real consequence)
- **Where:** `DESIGN_DECISIONS.md` lines 49 and 55 to 58; palm wall, grip face, seam.
- **Evidence:**
  - At each win stop the grip's terminal face meets the palm wall with 0.000 mm3 overlap at the stop and 930 mm2 of contact from Z 11.2 to 27.4, all four settings, both players (`mechanics/grip.py`). The sled is still 0.5 to 15.5 mm short of its backup stop. The backup stop itself is 393 mm2, Z 5.4 to 10.
  - Force balance: each hand is a closed loop (fingers pull the grip toward the palm, the palm pushes the frame toward the fingers). When A wins, the wall carries only the difference between the two pulls; the loser's pull goes sled, winner's grip teeth, palm wall, and returns through the frame as **compression across the seam**. The seam teeth carry nothing in play on a table.
  - The compression acts at about Z 24 to 25 (crimp centre 23.8). The butt faces reach only Z 5 (floor), 16 (walls) and 19 (bosses). On a table the downward part of the palm force and the table hold the halves flat, so this does not open the seam.
  - Held in the air between two players, the same compression acts above the top of the butt faces and folds the frame downward at the seam. The teeth then go into tension of the same order as the pull, and the load lands on M-10's outer wall and on the sled's flanges.
- **Effect on a PETG prototype:** on a table the stop load does not open the seam. Off the table it tries to, through the weakest part of the joint.
- **Fix:** none needed for table use beyond M-01, M-02 and M-10. Say "use on a table" in the instructions, and drop the 1000 N seam tension figure from the design notes or relabel it as a handling case.

## M-12 A lifted grip at the 65 setting can slide right off under a pull (question, not measured under load)

- **Severity:** minor (needs a test)
- **Where:** rib notches and rail length; `build.py` lines 39 to 40.
- **Evidence:** the teeth clear the rib when the front is lifted 6.3 degrees (4.4 mm at the crimp centre, 5.2 mm at the terminal face); only the grip's own weight holds the front down. Outward of the 65 setting there is no further notch. The hook is fully on the rails up to hold position 88, 4 mm on at 96 and off at 100; with the sled centred the palm wall is not reached until 104.8. The removal path in the closed frame sweeps clean (steps 1 to 5 above), so nothing else stops it.
- **Effect on a PETG prototype:** if a player's fingers lift the front as they pull at the 65 (75 mm reach) setting, the grip can travel 40 mm to the palm wall and come off its rails. At the other settings it drops into the next notch, 5 mm out. Whether the pull's own downward couple always re-seats it first is a question for a print.
- **Fix:** raise the last 3 mm of the rib (Y 51 to 54) to Z = 15.8 so a grip needs about 9 degrees of tilt to pass, inside the measured 10.7 degree limit. Cost: fitting a grip needs that larger tilt.

## M-13 The unloaded grip is loose in every direction

- **Severity:** minor
- **Where:** grip on sled; `build.py` lines 43, 50, 195 to 197.
- **Evidence:** measured play, all settings: 1.149 mm up, 0.25 mm each way along the pull, 0.30 mm sideways, 0.67 degrees yaw, front-up tilt free to 10.69 degrees. The grip sits on one tooth tip (zero clearance on the notch floor) with its underside 0.2 mm off the deck, so it rests on a 30 x 2 mm line and rocks.
- **Effect on a PETG prototype:** rattles; feels cheap, as `DESIGN_DECISIONS.md` suspects. The zero-clearance tooth tip means any tooth printed long holds the grip off its seat.
- **Fix:** notch floor 0.3 mm deeper (Z 12.7) so the grip sits on its underside lands, and deck-to-underside gap 0.1 mm. Costs 0.3 mm of rib section at each notch; check against the sled stress screen.

## M-14 Dropping a grip in through the palm end is fiddly

- **Severity:** minor (needs a test print)
- **Where:** drop-in window between sled end and palm wall; `build.py` lines 408, 456 to 460.
- **Evidence:** window 56.8 mm, grip 52.0 mm. At the drop position the grip has 1.0 mm to the sled end and 3.8 mm to the palm wall, and nothing under it: it falls 6.2 mm below rail height onto the channel floor. It must be lifted back, held level and started onto two rails with 0.3 mm side clearance and no lead-in, and the hook does not engage until hold position 100. Sweeps clean nominally (0.000 mm3).
- **Effect on a PETG prototype:** workable with fingers in a 57 mm gap, but the step most likely to annoy.
- **Fix:** move the sled 10 mm away before dropping a grip in (say so in the instructions), and add a 1.5 mm x 30 degree lead-in on the outer end of each rail and of the rib. No functional cost.

## M-15 `checks.json` passes for reasons that do not hold

- **Severity:** minor (so the builder does not trust the same checks again)
- **Where:** `build.py` lines 451 to 478, 572 to 573.
- **Evidence:**
  - The lock check treats the sled as fixed and only at centre (M-01).
  - Frame-closing paths carry no grips; grip paths are tested against the sled without the frame (M-03).
  - `bite` uses `(head - neck) / reach` = 0.667 where the flank's real slope is 0.5 over 8 mm, giving 0.3 mm for a slack that measures 0.213 mm; the interlock area is derived from it.
  - `clearances_mm` holds hard-coded numbers from earlier versions: `frame_half_play_upper_bound` 0.21, `total_seam_opening_upper_bound` 0.42, `cartridge_uplift_upper_bound` 0.61 (measured: 1.149).
  - Nothing measures clearance, only overlap, so the 0.13 mm at the bosses (M-04) and 0.10 mm at the flanks (M-02) pass as "clear".
  - Frame lift is sampled every 2 mm.
- **Fix:** add minimum-clearance assertions (for example 0.25 mm on every sliding pair), put grips in the frame paths, test the lock at each win stop.

## M-16 Documents against geometry: every mismatch found

- **Severity:** minor
- **Where:** `model.json`, `DESIGN_DECISIONS.md`, `checks.json`, `build.py` text.

| # | Where | It says | Geometry or code says |
|---|---|---|---|
| 1 | `model.json` `status`; `build.py` 542 | halves "held by integral snap latches at the seam" | no latch exists; interlocking teeth plus the sled |
| 2 | `model.json` `parameters.fastening`; `build.py` 54 | "two reinforced frame keys retained by the existing horizontal-print D-flat screws" | no keys, no screws |
| 3 | `print_notes` 2 | "cartridges and broad keys print flat" | no keys |
| 4 | `print_notes` 3 | teeth "at 14 mm pitch" | one tooth per side, at X = +/-58 |
| 5 | `print_notes` 3 | "6 mm wide where they leave their own half and 10 mm where they reach into the other" | 10.0 mm at the seam plane, 16.0 mm at the tip |
| 6 | `print_notes` 3 | "0.25 mm clearance per face" | `seam_fit_mm` 0.2; measured 0.176 to 0.102 on the flanks, 0.2 at the tip, 0 at the butt faces |
| 7 | `DESIGN_DECISIONS.md` 50; `checks.json` `neck_width_mm` | tooth "8 mm wide leaving its half" | 8 mm is at Y = -2, inside its own half; 10.0 mm at the seam |
| 8 | `DESIGN_DECISIONS.md` 51, 89 | seam slack 0.3 mm | measured 0.213 mm |
| 9 | `DESIGN_DECISIONS.md` 49 | interlock 151.8 mm2, 6.6 MPa | derived from the 0.3 mm bite; see M-10 |
| 10 | `print_notes` 4 | grip teeth "2.5 and 1.25 mm proud on the underside ... print as the first layers" | 2.0 and 1.0 mm; recessed, starting 1.8 and 2.8 mm above the bed (M-08) |
| 11 | `print_notes` 4 | "the sled keeps its full section at every setting" | notches cut 2 mm into the rib and tail recesses cut 0.8 mm into the deck; `DESIGN_DECISIONS.md` itself reports the section 8 percent worse |
| 12 | `parameters.reach_revision_status` | "Four independent 10 mm fit settings" | 5 mm pitch |
| 13 | `build.py` docstring, line 2 | reaches "90/80/70/60 mm" | 90/85/80/75 |
| 14 | `assembly_order` 1 and 2; `adjustment_instructions` 5 | grips first; lift "the other half" | impossible as written (M-03); `DESIGN_DECISIONS.md` contradicts it |
| 15 | `DESIGN_DECISIONS.md` 30 | "8067 mm3 of it is in the way" | true only with the sled held fixed and centred; 9.3 mm3 at the 90 mm win stop (M-01) |
| 16 | `DESIGN_DECISIONS.md` 52 | "Frame half print size 234 x 139 x 33.8" | half A only; half B is 234 x 133 x 33.8 |
| 17 | `DESIGN_DECISIONS.md` 17 to 19 | "the teeth only ever see the horizontal pull in bearing" | they also bend at the root (M-06) and lose 31 to 43 percent of their bearing when the grip rocks (M-07) |
| 18 | `checks.json` `clearances_mm` | play bounds 0.21, 0.42, 0.61 | stale constants (M-15) |
| 19 | `parameters.palm_front_top_z_mm` | 36.63 | that is the virtual apex; the real crest is 33.8 |
| 20 | `checks.json` `source_files_sha256`, `horizontal_bolt_print_footing_checks` | hashes `threads.py`; an empty bolt check | `build.py` never imports `threads.py`; bolt and key code paths (`print_copy` kinds, `exported_bolt_print_measurements`) are dead |

- **Fix:** correct each line in `build.py` (it writes `model.json`), and delete the dead bolt and key code.

## M-17 Stale v16/v17 STLs sit beside the v18 parts

- **Severity:** minor
- **Where:** `v18/assembly/` and `v18/print/`: `centre_stitch_key_left.stl`, `centre_stitch_key_right.stl`, `frame_key_retainer_left.stl`, `frame_key_retainer_right.stl` in each (8 files).
- **Evidence:** dated 2026-09-28 14:09, nine hours before the five v18 parts (23:42). Not listed in `model.json` `parts`; not referenced by `index.html`, the viewer files or `verify_exported.py`.
- **Effect on a PETG prototype:** someone prints the folder and gets four fasteners for a design that has none.
- **Fix:** have `build.py` clear `assembly/` and `print/` before exporting, and leave them out of v19.

## M-18 The tail recess undercuts the sled's centre bridge

- **Severity:** minor (for the structural reviewer to weigh)
- **Where:** sled deck; `build.py` lines 45 to 46, 155 to 159, 178.
- **Evidence:** the recess runs Y 2 to 46 and the bridge Y -4 to 4, so for 2 mm the recess cuts a slot 0.8 mm tall under the bridge (0.2 mm of it into the bridge itself). Section of the sled mesh at Y = 30: deck top at 10.2 instead of 11.0 over X 15.05 to 24.5 and 33.5 to 40.7, both sides, 33 mm of the 81.5 mm deck width.
- **Effect on a PETG prototype:** a sharp-cornered slot 2 mm deep under the edge of the stiffest section.
- **Fix:** start the recess at Y = 4.5. A grip at the 50 setting has its tail at Y = 5, so nothing is lost.

## M-19 The frame halves hinge and shear a little even when locked

- **Severity:** minor
- **Where:** seam and sled clearances.
- **Evidence:** with the sled centred the halves can shear 0.90 mm vertically (0.40 floor to sled, 0.50 flange to lip) and hinge 0.70 degrees either way before the teeth and butt faces bind, about 1.6 mm at the far end of a half. Roll between the halves is limited to 0.73 degrees by the teeth alone.
- **Effect on a PETG prototype:** carried by one end, the device feels jointed. On a table it does not matter.
- **Fix:** comes free with M-01 option A (the detent arms take the shear). Otherwise accept.

---

## Checked and fine

- All five parts load as single watertight solids; assembled start state has 0.000 mm3 of overlap everywhere.
- Working disassembly path: 0.000 mm3 over 1,694 samples. Working assembly path: 0.000 mm3 over 1,958 samples. One-grip-left-on path: 0.000 mm3 over 867 samples.
- Grip removal and refitting inside the closed frame clears the palm wall, lips and the other grip at every step.
- Horizontal separation: the teeth block it after 0.213 mm (135 mm3 at 1 mm, 258 mm3 at 2 mm). Yaw between the halves: 0.
- The teeth stay clear of the sled's path except for the boss face in M-04.
- Sled racking: free yaw 0.48 degrees; length to width 1.2, so a pull offset by the full 39 mm half-width cannot jam it (it would need more than 110 mm at a friction of 0.5). Near a stop the loaded sled squares up to 0.08 degrees.
- Backup stops: clear at 55.287, blocked at +0.1 mm, 393 mm2 contact, both ends.
- Grip face meets the palm wall before the sled meets its backup stop at every setting (0.5 to 15.5 mm to spare).
- Grip lock, unloaded: seated clear at all four settings for both players; blocked both ways along the pull after 0.25 mm; release tilt 6.3 degrees with a hard limit at 10.7; hook engagement 12 mm at every setting.
- Opposing grip tails: 1 mm from the centre bridge at the 50 setting, no contact through the tilt.
- The stale STLs are not referenced by the viewer or by `verify_exported.py`.

## Scripts

In `v19/review/mechanics/`. Each reads `v18/assembly/*.stl` read-only (set `CRIMP_V18` if v18 is elsewhere) and writes JSON to `mechanics/out/`.

| Script | Measures |
|---|---|
| `common.py` | loaders and the overlap, gap, rotate and bisect helpers |
| `seam.py` | tooth and socket outline, free play in every direction, the sled lock at each win stop |
| `paths.py` | disassembly and assembly paths, as written and as they work; drop-in window; tolerance probes |
| `sled.py` | sled play, racking, stops, park, channel sections, lock volume against sled position |
| `boss_channel.py` | the boss intrusion and socket wall sections |
| `grip.py` | grip play, release tilt, loaded rock, tooth depth, stop contact, mid-air teeth |
