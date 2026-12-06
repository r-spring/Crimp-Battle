# verify_C7: consequence check of K-36, K-37, K-38 (hand on the frame)

All three rest on E-02/E-05/E-06's rigid v04 hand proxy in two postures. `verify_C7.py` (this folder) re-poses the
same rigid hand over the whole range between those postures. It sweeps knuckle (MCP) flexion from 0 to 75 degrees in
1 degree steps, for 4 hands, 4 reach settings and PIP 45 / 60 / 70 / 75, with two fingertips: 9728 postures, all
placed. It was run once (method and copy check at the end). Numbers marked "proxy" come from that sweep; numbers
marked "calculated" are hand calculations. Palm classes used below: C = palm on the crest arc, S = heel on the slope
or wrist edge, K = knuckle pads on the crest or slope (fingers almost flat), "-" = wrist on the table before the palm
meets the block.

## K-36 Thumb rest out of reach; front face a catch

**Claimed.** The thumb cannot reach the rest face (Y = 133) without 61 to 86 degrees of abduction (flat) or 92 to
119 (heel on the slope). It lies on the wall and brace or hooks the front face (Y = 123), which turns the grip toward a
pinch. Having no home for the thumb makes the pocket hazard (K-35) more likely. Rated major.

**Test.**

1. *Not an artefact of the two postures.* In every posture where the palm braces on the crest or slope (C and S:
   1694 postures with the review's fingertip, 2851 with a hooked fingertip), touching the face needs more than
   60 degrees of abduction (proxy): 61 to 113.5 degrees in the flat band, 71 to 110.5 in the middle band, 86.5 to 120
   arched. The natural pad (48 degrees) sits in front of the face by:
   - flat crest postures: 14.5 to 51.1 mm, centre 4.6 to 20.3 mm above the 14 mm wall top;
   - arched postures: 40.8 to 79.3 mm, and 21 to 52.6 mm above the wall top.

   The one exception is 66 knuckle-perch postures (K, MCP 0 to 10, PIP 45 to 60). The fingers lie almost flat with the
   knuckle pads on the crest or slope. There the thumb reaches the face at 52.5 to 60 degrees and the knuckle contact
   braces (contact normal 32.8 to 45 degrees, friction 0.36 to 0.62 at 400 N with 190 N down). G-09 points the same
   way: the face is 75 to 90 mm behind the hook face, against the brief's 40 to 60. The review's own rows put the
   natural pad 48 to 75 mm behind the hook face flat and 11 to 43 mm behind it heel-on-slope.
2. *What the rigid hand leaves out (calculated).*
   - **Hand yaw.** The proxy keeps the hand square to the bar. A hand that reaches from the shoulder to the device's
     centreline turns 15 to 25 degrees, wrist toward the shoulder. That turn moves the thumb side back:
     dy = x_pad sin(psi) - y_pad (1 - cos psi), which gives 15.7 mm at 10 degrees and 28.8 mm at 20
     (x_pad 96.6, y_pad 70). Beyond about 15 to 20 degrees a 5th percentile pad moves inboard of the face's inner
     end (X 58).
   - **In-plane thumb extension**, which the proxy thumb cannot do:
     (p1 + p2/2)(cos 60 - cos(60 + e)) = 7.0 mm at 10 degrees and 14.5 mm at 20.

   How many flat crest postures this brings to the face (proxy): within 16 mm (about 10 degrees of yaw), 22 of 587
   with the review's fingertip and 11 of 1056 hooked. Within 29 mm (about 20 degrees), 358 of 587 and 350 of 1056.
   Arched: no. The pad is 41 to 79 mm in front of the face and 21 to 53 mm above the wall, and the thumb base sits
   over the slope, ahead of the face. A thumb cannot push forward on a face that is behind its own base.
3. *The catch does not do what is claimed.*
   - The front face is on the frame and the fingers are on the sled. The thumb and the fingers act on different
     bodies, so no pinch on the crimp is possible. A thumb pulling the front face toward the player only subtracts
     from its own palm's brace.
   - Nothing closes there: the grip runs inside |X| 41.3 and the wall stands at X 55 to 117.
   - In the review's rows the hook is reachable flat (21 of 22) and in none of the 16 heel rows.
   - When the winner's hand rides back with the sled, a thumb tip 3 to 4 mm below the 1.5 mm radius top edge slides
     over that edge.
4. *Pocket link.* The natural pad sits at X 81.5 to 105.2, which is 40 to 64 mm outboard of the pocket edge
   (X 41.3). An unsupported thumb lies on the wall and brace (E-02: 19 of 22 postures); it does not tuck under the
   palm. The proxy gives no support for "more likely".
5. *If the thumb does reach the face* (flat, with yaw): the patch is 2.4 to 2.9 cm2 and 110 N gives 385 to
   455 kPa (E-02, calculated). That is above the 100 kPa discomfort level and below the 505 kPa pain level, and
   the pad overhangs the 1.5 mm top edge. A comfort issue that limits itself: the player pushes less.

**Threshold.** The governing number is the distance along Y from the natural thumb pad skin to the face plane
(Y = 133), with the pad at the face's height (Z up to 12.5).

- The face is usable when the pad is no more than about 16 mm (10 degrees of yaw) to 29 mm (20 degrees) in front
  of it, or 7 to 14 mm more with thumb extension.
- Claimed flat range, 15.4 to 41.9 mm: the effect follows for part of the range.
- Claimed heel range, 46.6 to 63.9 mm with the pad 27 to 39 mm above the wall top: the effect follows.
- For an arched hand the effect stops only if a face stands at the pad's height (Z 41 to 53) and no more than
  about 30 mm behind the natural pad, which sits 11 to 43 mm behind the hook face.

**Verdict.** Overstated; minor is supported.

- The rest is out of reach in every arched posture. That is where the brace works (K-37), and there the thumb is
  not needed.
- In the flat posture a natural reach-across yaw probably brings the face into reach for a third to two thirds of
  the range.
- The catch cannot add force to the sled or crush anything, and the pocket link is not supported.
- Outcome on a prototype: a feature that may go unused. Nothing fails and nobody is hurt.
- Kind of fix: the brief's thumb-landing test (M2) on the first print. Keep the feature until then.

**Not checked.** No real hand. Yaw and thumb extension are hand calculations, not posed. No thumb force measured.

## K-37 Flat palm on the 2 mm crest; heel posture with a 45 degree wrist; half crimp disputed

**Claimed.**

- Flat: the palm meets only the crest. Bracing 400 N needs friction 0.78 to 1.66, or 185 to 426 N of down-force.
  Crest pressure 568 to 1136 kPa.
- Heel on the slope: wrist extended 45 degrees, a 2 mm edge under the heel.
- Dispute: G-09 says the 5 mm step gives a flat drag, not a half crimp. E-05 and E-06 say the heel posture gives a
  half crimp.

Rated major.

**Test.**

1. *Formula.* The palm contact has its normal tilted theta from vertical toward the player, with push P and
   down-force D. The friction needed is mu = tan(atan(P/D) - theta). E-05's figures follow from it.
   - Soft tissue does not change theta. A palm modelled as a bed of springs (Winkler), pressed straight onto the
     crest arc and slope, has its resultant exactly along the palm normal at every indentation from 1 to 5 mm
     (calculated in `verify_C7.py`). So the rigid contact angle, which equals the palm pitch, is the right input.
   - Ploughing of a ridge sunk 3 to 5 mm into the palm is not modelled. It helps the player.
2. *The whole range (proxy).*
   - Flat band (MCP 0 to 20): crest only, theta 5.8 to 30.2 degrees. Friction 0.68 to 1.65 at 400 N with 190 N
     down; 0.42 to 1.07 at 250 N. The exception is the knuckle-perch postures noted under K-36 (84 and 24), where
     the knuckle pads, not the palm, sit on the crest or slope.
   - Arched band (MCP 45 to 75): crest at 31 to 45 degrees (friction 0.36 to 0.66), or slope and wrist edge at 45 to
     54 degrees (0.18 to 0.36).
   - Between them, for most hands, a band where the palm does not touch at all: the wrist meets the table first and
     the palm can be up to 26 mm off.
3. *Thresholds on theta, from theta = atan(P/D) - atan(mu).*
   - 400 N push, 190 N down: 25.9 degrees (mu 0.8), 38.0 (0.5), 47.9 (0.3).
   - 250 N push: 14.1, 26.2, 36.1.

   Skin on printed PETG is about 0.3 to 0.8 (not measured). A flat hand therefore holds an untrained 250 N pull
   at mu 0.5 to 0.8 in its steeper postures. At 400 N it slips unless mu is at least 0.8 with theta at least 26, or
   the palm presses down 273 to 600 N (theta 17) or 185 to 426 N (theta 26.5). A seated adult can press that hard,
   but it loads the crest further. The flat limb follows at recreational-climber forces.
4. *Where a working brace appears (proxy, least palm pitch for mu up to 0.5 at 400 N with 190 N down).*
   - Small hands (5th female and male) at reach 90 to 80: 37.8 to 39.4 degrees.
   - 50th male: 38.0 to 38.3 at reach 90, 38.7 to 48.0 at 85 to 75.
   - 95th male: 42.4 to 51.5.
   - Below 40.8 degrees there is no brace even at mu 0.8 for the 50th at 85 to 75 and the 95th at 90 to 75 (review's
     fingertip). Their contact jumps from the flat band straight to the arched one.
   - Only the slope or wrist edge contact (S) is left in some cases, which is the 45 to 54 degree heel posture with
     the 2 mm edge under the heel: 50th at reach 75 and 95th at 80 and 75 (review's fingertip); 50th at 80 and 75 and
     95th at 85 to 75 (hooked fingertip).

   So "wrist bent back 45 degrees with a 2 mm edge under the heel" is right for large hands and short settings.
   Small hands at the long settings can brace at about 38 degrees (mu 0.5) or about 26 (mu 0.8). Wrist extension
   equals the palm pitch only with the forearm level on the table. In general it is 45 + asin(h/250): 30 degrees
   with the elbow 65 mm below the table top, 60 with it 65 mm above (calculated).
5. *Crest pressure (calculated).* The contact band across the crest widens as the palm indents:
   - palm pitch 17 degrees: 4.1 / 6.3 / 8.1 / 10.0 / 11.9 mm at 1 to 5 mm of indentation;
   - palm pitch 26.5 degrees: 5.0 / 8.3 / 11.3 / 14.3 / 17.3 mm.

   400 N over an 88 mm wide hand gives 263 to 454 kPa at 4 to 5 mm of indentation and 403 to 726 kPa at 2 to 3 mm.
   That takes the whole push as the normal load, which is 13 to 25 percent too high. E-05's 4 to 8 mm band is only
   1 to 3 mm of indentation. Pain (576 kPa) is passed only below about 2 to 3 mm, and distal palm tissue under
   300 kPa or more compresses further than that. Result: above the 200 kPa discomfort level, at or under pain, not
   568 to 1136 kPa.
6. *The dispute.* The brief's half crimp (MCP 13 to 15, PIP 66 to 75, DIP -9, wrist 14 to 17), placed on v18
   (96 postures per fingertip):
   - knuckle skin 8.3 to 17.9 mm above the crimp top (11.0 to 17.0 hooked), against the brief's +25 to +41;
   - palm on the crest at 18 to 28 degrees, friction 0.75 to 1.05 at 400 N.

   The knuckle reaches +25 only at MCP 26 or more (27 hooked). With palm contact as well it needs MCP 33 or more
   (31 hooked) and a palm pitch of 27 to 54 degrees.
   - The half-crimp finger fold (PIP 66 to 75) is reachable at every setting in both postures, so G-09's "flat drag"
     is not forced.
   - The brief's half-crimp hand (knuckle +25 to +41 at MCP 13 to 15, wrist 14 to 17) is not reachable on v18. At
     that knuckle angle the palm sits 7 to 33 mm lower than the brief puts it; G-09's +20 mm falls in that range.
   - E-05/E-06's heel posture reaches the knuckle height only with MCP 55 to 67 and about 45 degrees of wrist.
7. *Which posture the geometry forces.* None, but a hard squeeze rewards the arched hand. A flat hand that slips
   moves toward the bar, its contact normal steepens, and it ends on the arched brace rather than off the device.
   The sled has moved meanwhile, so the player loses ground. An arm pull is a choice, not forced: every hand has an
   arched brace at every setting.

**Threshold.**

- theta, the palm contact normal from vertical (equal to the palm pitch): the brace holds at 400 N with 190 N down
  when theta is at least 25.9 degrees (mu 0.8) or 38.0 (mu 0.5). The flat band gives 5.8 to 30.2.
- Crest pain at 400 N needs a contact band under 7.9 mm (88 mm hand), that is under about 2 to 3 mm of palm
  indentation.
- Half crimp: the knuckle skin must be at least 25 mm above the crimp top at MCP 13 to 15. v18 gives 8 to 18.

**Verdict.** Overstated; major is supported.

- The brace mechanics hold: a flat hand slips at 400 N unless it presses down 185 to 600 N, and an arched hand
  braces.
- Narrower than claimed: the crest pressure is discomfort, not pain, at realistic indentation. The 45 degree wrist
  with the edge under the heel is forced only for large hands and short settings; small hands can brace at 26 to
  40 degrees. Neither side of the dispute is right as stated.
- Major stays: the device works badly in the posture the brief intended, and only the coupon or mock-up test can
  show whether the arched posture is acceptable.

**Not checked.** Skin-on-PETG friction. Tissue ploughing. A real hand. Forearm off the table, which is a hand
calculation only.

## K-38 Flat posture: reach 90 is the limit for an average hand and short for a large one

**Claimed.** Flat: the 50th male touches only at reach 90 (0.3 to 0.9 mm). The 95th never touches (5.1 to 5.9 mm off
at 90; it wants 98 to 104 mm). Reach 85 and 80 fit only a 5th male or smaller, and 75 only a 5th female. Heel on the
slope: every hand fits. Rated major.

**Test.**

1. *The review's table rests on two fixed values:* knuckle flexion 13 degrees, and a half-crimp fingertip (DIP -9).
   In the review's own rows that fingertip leaves the last finger bone 32 to 63 degrees off the hook face. Freeing
   them in the same rigid model (proxy):
   - **Straighter knuckle (MCP 0 to 5):** the 95th touches at reach 90 with its knuckle line on the crest. The 50th
     touches at 85 (MCP up to 9) and at 80 (up to 4).
   - **Fingertip hooked on the 10 mm face, MCP 13:** last bone along the face, tip on the face floor (Z 18.8), pad
     centre about 10 mm up, which is the brief's landmark. Palm gaps at PIP 45 / 60 / 75:

     | Hand | Reach 90 | Reach 85 | Reach 80 | Reach 75 |
     |---|---|---|---|---|
     | 95th male | 0.36 / 0.90 / 0.02 (touching) | 2.1 to 2.9 | 4.0 to 4.9 | 6.2 to 6.8 |
     | 50th male | 0 / 0 / 0 | 0 / 0 / 0 | 0.09 / 0.72 / 0.01 | 1.95 to 2.75 |

     Curling the tip onto the face moves the hand about 10 mm closer to the bar. For the 95th at reach 90, PIP 75,
     the knuckle sits 48.4 mm behind the hook face instead of 58.5.
   - **Hooked fingertip and free knuckle:** every hand has flat palm contact at every setting. The 95th does at
     MCP 0 to 16 (reach 90), 0 to 11 (85), 0 to 8 (80) and 0 to 3 (75).

   So the claimed table holds only for a half crimp with the DIP hyperextended and the knuckle flexed about 6 to
   13 degrees or more, played flat.
2. *Touching does not make a flat hand brace.* The contact it reaches is K-37's flat crest brace (theta 6 to
   30 degrees, friction 0.68 to 1.65 at 400 N), so missing it by a few millimetres changes little. In the arched
   posture every hand fits every setting; the review and the sweep agree. The 95th at reach 75 fits only with its
   heel on the slope.
3. *No separate defect.* The reach adds nothing beyond K-37's posture question. Moving the palm blocks out 10 mm
   (reach 100 to 85) would buy palm contact only for the flat half crimp, which braces badly for every hand.

**Threshold.** The governing number is the flat-posture palm-to-block gap for a 95th male at reach 90; contact
means about 1 mm or less.

- Last finger bone held 30 degrees or more off the hook face (half crimp, DIP -9, MCP 13): 4.9 to 5.7 mm, so the
  effect follows.
- Last bone along the face: 0.02 to 0.9 mm, so it does not.
- The reach a 95th male needs: about 90 mm hooked, 98 to 104 mm half-crimped. Each 1 mm of reach is about 0.4 to
  0.7 mm of gap.

**Verdict.** Overstated; minor is supported. Kind of fix: none on its own. Settle it together with K-37's posture
test, and keep the 90 mm maximum the owner set.

**Not checked.** No real hand. Whether the hooked fingertip (an open-hand grip with the tip joint flexed 17 to
60 degrees) is an acceptable grip for the game is the owner's call. Holding force of the review's draped fingertip
(last bone up to 63 degrees off the face) not tested.

## Basis (all three)

- **Kinematics.** `verify_C7.py` copies the review's `ergonomics/hand_pose_v18.py` kinematics (v04 hand proxy
  constants) and imports nothing from either folder.
- **Copy check, against the review's own rows.**
  - 48 flat rows: palm gap within 0.008 mm, wrist within 0.01 mm, thumb pad within 0.05 mm, abduction within
    0.0 degrees.
  - The same rows re-solved by the first-contact rule: pitch within 0.245 degrees, gap within 0.209 mm.
  - 16 heel rows: knuckle height within 0.445 mm (the review rounds its angles to 0.5 degrees), thumb pad within
    0.05 mm.
- **Posture rule.** Finger pads fixed on the hook face. The hand turns about them until the palm line, the proximal
  phalanx or the wrist crease (at the table) touches first.
- **Run once.** Results are in `v19\review\panel\work\verify_C7\verify_C7_sweep.json` and `_run.log`. The
  per-setting pitch figures and thumb counts above came from a read-only query of that file.
- **Rerun.** `python -B v19\review\panel\verify\verify_C7.py`. It reads `v19\review\ergonomics\hand_pose_v18.json`.
- **Geometry.** Taken as given (palm wall Y 111.787, crest centre (113.787, 31.8) r 2, slope to (132.414, 16.001),
  frame end Y 133, crimp top Z 28.8, face floor Z 18.8, thumb face Y 133, X 58 to 115.5, Z 1.5 to 12.5). The
  measure skeptic re-measures it.
- **Not modelled.** Positions and angles only: no soft tissue in the proxy, no forces measured, no real hand.
