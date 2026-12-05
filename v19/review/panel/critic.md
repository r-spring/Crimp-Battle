# Completeness critic: v19 DESIGN_PLAN.md

Status: complete. The four sections below are the result. The working notes at the end are the trail, written
file by file; two items in them were withdrawn after the verification files were read (marked RETRACTED).

## Verdict

Yes. K-21 (major) is left partly unresolved, and the plan misstates what is left. Sections 3, 10 (decision 5)
and 12 say a grip that lifts out always stops with its nose on the palm wall. The plan's own sled and grips
judge calculates that it comes off in the hand when the sled is more than 20.2 mm toward the other player.

No confirmed critical cluster is left without a fix. Two claims are still overstated:

- K-11/K-12: with friction, the lock meets the 9 MPa target only while the teeth share the load. Section 1 and
  decision 4 say it meets the target outright.
- K-49 (major, marked handled): one take-apart step cannot be followed as written.

## Gaps

Blocking first. "Calculated" means a hand calculation, done once, from the plan's or a panel file's own numbers.
Line numbers are in `DESIGN_PLAN.md` unless another file is named.

**G1. Blocking (A, G). A lifted grip can come off in the hand; the plan says the nose always catches it.**
- Where: sec 3 "K-21, a pull angled upward" (line 156); sec 10 decision 5 (line 512); sec 12 K-21 row (line
  614); the instruction rule on line 448.
- What: the plan says a grip that lifts out under an upward pull slides until its nose is on the palm wall.
  That is false for part of the range. The case it leaves out is the K-21 cluster's critical outcome: a grip
  leaving its rails under full load.
- Evidence: plan line 513, "it then slides until its nose is on the palm wall, with the bar still 25 mm from the
  wall". Against it, `sled_grips_judge.md` lines 675 to 677: "If the sled is already more than 20.2 mm toward
  the other player (possible only while the other grip is at 90 or 85), the tail leaves the rib and rails first
  and the grip comes off in the hand (calculated)".
- Check (calculated): the slide to the wall is 79.787 - hp + d and the slide off the rails is 100 - hp, so the
  grip comes off when d > 20.213. The other player's win travel is 29.787 at 90 and 24.787 at 85.
- `clusters/K-21.md` line 5 says that in v18 this outcome "would be critical".
- Not calculated, reasoning only: once the losing grip lets go, the winner's pull is unopposed. The sled runs
  toward the winner's stop while the grip slides the other way, so the 20.2 mm can be passed during the release
  itself.
- What limits it: the verification finds that only an arm pull with the hand off the palm block reaches the
  release angle, so this happens outside the braced posture. The winner's nose still prevents the crush.
- What would close it:
  - Correct the three sentences and the rule.
  - Add the case to test 14: anchored grip at 90, sled held 25 mm toward it, the other grip pulled at 15 to 20
    degrees. Note where that grip ends up.
  - Give the owner decision 5 with this fact.

**G2. Should fix (C, E). The strength summary says "met" where the plan's own rows say "missed", and two misses
are left out.**
- Where: sec 1 item 3 (line 38); decision 4 (lines 502 to 503); sec 3 strength table (lines 137 to 148). The
  proof load appears nowhere.
- What:
  - The plan presents the default lock as meeting the target, then shows it does not on one tooth alone with
    friction.
  - Two of the judge's over-target rows are missing.
  - The project brief's proof load is never mentioned.
- Evidence, the overclaim: line 38, "5.5 to 8.7 MPa at 1000 N on one tooth ... (target 9)", and line 503, "It is
  the only lock found that meets the strength target". Against them, line 143: "11.3 | 13.2", met only up to
  790 / 680 N.
- Evidence, rows missing from the plan:
  - `sled_grips_judge.md` line 491: outer bound "tooth 10.3; land 12.3 MPa ... met up to 870 N and 730 N".
  - Line 501: "rail neck 7.2 (10.3 if only 7 mm of neck works) ... 1.3 on the rail neck in its 7 mm figure".
- Evidence, the proof load: `BRIEF.md` line 95 says "proof 2000 N without yield". Doubling the plan's stated
  misses (calculated, linear):
  - lock, one tooth, with friction: 22.6 / 26.4 MPa against 18 across layers;
  - hand-held crest case: 38.2 / 43.2 against 34 in-plane;
  - hook lip at the stop: 36.2 against 34 in-plane.
- What would close it:
  - Put the friction caveat in sec 1 and decision 4.
  - Add both judge rows to sec 3, each with its "met up to" figure.
  - Add one sentence on the 2000 N proof: which sections fail it, or that the 17 / 9 target replaces it.

**G3. Should fix (I). The lock is first loaded only after both frame halves are printed.**
- Where: sec 11, test 14 (line 571).
- What: the lock's real strength is the plan's largest uncertainty and the subject of two critical clusters
  (K-11, K-12). It is first loaded after both frame halves are printed and tested, but loading it needs no frame.
- Evidence: line 525, "In order, cheapest first. Coupons come before any full part". Against it, line 571:
  "Pull test ... Frame closed on a table, one bar anchored". Lines 519 to 521: if a root breaks, "the next step
  would be a 10 mm pitch with a second pair of grips".
- What would close it: pull the sled and two grips alone, between an anchor and a scale, at 250 to 1000 N,
  right after test 7. Keep test 14 for the frame and the angle.

**G4. Should fix (H; K-49 is major and marked handled). One take-apart step leaves the empty half
unsupported.**
- Where: sec 8.3 "Take apart", steps 3 and 4 (lines 434 to 438).
- What: both hands hold the frame in the air at the seam. Once the ridges unclick, nothing holds up the empty
  half, and the thumbs are pressing it down.
- Evidence: line 434, "Pick the frame up, that end slightly low ... the thumb on top of the other half's boss.
  Squeeze both hands". Then line 437: "Lift the half that holds the sled straight up 19 mm ... Lift this half
  and not the empty one". `frame_seam_judge.md` line 786: once the ridges are out, the vertical hold is "nothing
  until pressed back down".
- The plan also drops two details from the frame judge:
  - where the thumbs go (lines 764 to 765: "on half B press behind the socket, Y 15 to 28; on half A anywhere on
    the boss top, Y -18 to 0");
  - the 14 mm of ridge rub, about 4 N, when the lifted half is B (line 768).
- What would close it: say what carries the empty half (for example, its palm end stays on the table, or the
  frame goes back down after the click), and restore both dropped details. `model.json` is written from this
  list.

**G5. Should fix (G). Decision 1 is missing two facts.**
- Where: sec 10 decision 1 (lines 473 to 482).
- What: the owner's main trade leaves out two facts that the area file and the verification both give.
- Evidence, let-go travel: `verify/verify_C6.md` line 18, "At reach 75 the 14.8 mm win travel is under the 15
  to 40 mm the brief gives for the loser's fingers to let go". Plan line 479 quotes only the other half of that
  sentence: "under the 40 mm the owner once rejected".
- `hands_table_design.md` line 503 gives "0.21 mm under the brief's 15 mm let-go travel". With the strips
  0.5 mm proud, first contact comes at 14.287 mm (calculated).
- Evidence, largest thumbs: hands_table 11b, "For the largest thumbs (26 mm joint breadth) set
  stop_nose_length_mm to 26". Plan line 482 says only that under 25 mm "it no longer clears a finger".
- What would close it: add both facts to decision 1, with the cost of a 26 mm nose (1 mm less stroke at every
  setting).

**G6. Should fix (I). Lifting the nose too hard can overload the hook lips, and nothing tests it.**
- Where: sec 8.3 "Change a setting" step 2 (line 417); test 5; sec 13.
- What: the 25 mm nose is a 15 to 1 lever on the hook lips, which are the K-14 fix. The plan drops the judge's
  warning and its "not checked" entry. There is no figure and no test.
- Evidence: judge line 740, "The nose is a 15 to 1 lever on the lips; no force was calculated". The judge's
  step (line 436) says "Do not lever past the stop: the nose is a 15 to 1 lever on the lips"; plan line 417
  keeps only "Do not lever past the stop."
- Calculated from the judge's lip row (line 500: 86 N per lip gives 14.9 MPa, or 10.8 with the push):
  - about 26 to 36 N at the nose end puts the lip roots at the 17 MPa target;
  - about 52 to 72 N reaches their 34 MPa strength.
- What would close it:
  - List it in sec 13.
  - In test 5, lift the nose against the stop through a scale to a stated force (for example 30 N) and look for
    whitening.
  - Give the reason in the instruction.

**G7. Should fix (D, J). The number scan would fail the build on the area files' own code.**
- Where: sec 5 (line 214); sec 12 K-56; `docs_checks_design.md` lines 110 to 111; the code in all three area
  files.
- What: the builder is told to fail the build on any new typed number in a geometry function. The builder is
  also told to paste area code that is full of them. Nothing reconciles the two.
- Evidence: docs_checks lines 110 to 111, "it fails the build on a new typed number inside a geometry function.
  Allowed literals: 0, 1, 2, 0.5 and tolerances named in P".
- Against it:
  - `frame_seam_judge.md` line 126: "Typed inside the new functions rather than named: the plan corner radii
    ... the ear positions".
  - The sled code has `box(-40.7725, 40.7725, -4, 4, 10.8, 18.8)`.
  - The hands code has `box(46, 115.5, 60, 131.5, 0, 20)` and ticks typed at 43 to 58.
- What would close it: an R-line that either names these numbers in P before the scan runs (and says who does
  it) or gives the scan an allow-list for the v19 functions.

**G8. Should fix (G, J). One check rule plants faults, which the owner's rule forbids.**
- Where: sec 12 K-51 (line 644); `docs_checks_design.md` C2 (lines 59 to 60).
- What: K-51 counts as handled only because each check family gets a planted fault. The owner's standing rule
  forbids that, and the plan does not ask him.
- Evidence: docs_checks line 59, "Each check must be shown able to fail once: the builder edits one parameter in
  a build copy so the row should fail, and records that it did". Against it, `BRIEF.md` lines 138 to 139: "no
  planted faults, no tests written to prove other tests" (the owner's global rule says the same). Plan K-51:
  "yes ... each row family shown able to fail".
- What would close it: either drop C2, let each row's named minimum stand as its proof and mark K-51 partly, or
  put it to the owner in sec 10.

**G9. Should fix (J). The frames have no fill rule outside the seam bosses.**
- Where: sec 2 "Printing" (line 78); sec 8.1 slicer row (line 373).
- What: the only fill rule for the frames is the boss box. Some stress rows count floor or lip outside that box,
  and the palm block takes every win stop. None of these has a wall or infill setting.
- Evidence: `frame_seam_judge.md` lines 729 to 730, "a modifier box X 47 to 73.4 ... at 100 percent infill. The
  stresses in section 2.7 assume it".
- Sections that count material outside the box:
  - plan line 86: "11.0 with 15 mm of floor";
  - judge line 868: "into 7.131 mm of guide wall, the lip and the floor at 13.9 MPa". The lip lies at X 41.3 to
    46.4, outside the box.
- Plan line 373 gives the frames only "no slicer brim, bosses solid".
- What would close it: set perimeters, top/bottom layers and infill for the frame body, or put a solid box over
  every section a stress row counts and over the palm wall's stop band.

**G10. Note (J). The check spec leaves thresholds for the builder to invent, and keeps one stale
instruction.**
- Where: `docs_checks_design.md` C5, C1 and K-59.
- Evidence, thresholds:
  - C5 says "assert g of at least 0.4 mm" for every straight slide. The designed clearances include 0.35 (the
    loaded tooth face) and exactly 0.40 (the relieved seam faces, the sled flange bevel, the grip on the rail
    heads), and some paths end in contact by design.
  - C1 takes its declared values from the plan's parameter table, but 1.27 (grip to lip edge), 0.75 (tooth tip
    to notch floor) and 1.131 (boss to sled flange) have no parameter.
- Evidence, stale: K-59 says to "cut the tail recess", which v19 deletes (K-28).
- What would close it: give per-path thresholds in R-lines or the parameter table, and delete the K-59
  sentence.

**G11. Note (C, F). Two figures for one thumb face, and sec 9 never says what the height change does to the
thumb.**
- Where: sec 9 thumb row (line 462), against line 275 and R2 (line 336); sec 9 height and palm rows.
- Evidence:
  - Line 462 says "flat X 51 to 114"; line 336 says "The thumb face check reads X 58 to 114". Hands_table
    measured 51 because the palm rear face is coplanar from X 45.
  - The flat top of the thumb face drops from Z 12.5 to Z 11.0 while both hands sit 2.0 mm higher. Relative to
    the hand it is 3.5 mm lower (calculated), on a face E-02 already called too low.
  - The crest also moves 2.0 mm further from the finger face at every setting.
- What would close it: one figure in sec 9 (58 to 114) with a note, and one sentence on the relative drop. Test
  16 then answers it.

**G12. Note (B). Two cheap instruction lines from the reviews are missing.**
- Where: sec 8.3 "Rules for the instructions" (lines 445 to 448).
- Evidence:
  - `strength_petg.md` S-08 (major): "Write a check into the instructions: whitening at a notch floor or at the
    hook lip means reprint". It also says to treat the grips and sled as replaceable. The plan rates K-20
    "partly" and gives no instruction.
  - `ergonomics_safety.md` E-03 fix 4: "Either way, a rule: forearm on the table". The plan's nearest rule is
    "do not pull at more than a slight upward angle".
- What would close it: add both lines.

## Checked and found sound

- Cluster counts are 6 critical, 23 major and 31 minor. Sec 12 severities match `CONSOLIDATED.md` for every row
  compared.
- The binding decisions hold:
  - two frame halves; the sled and two grips stay separate drop-in parts;
  - no hardware (the snap arm is put to the owner as decision 2);
  - bed fit 242 x 148 / 134 with 7.0 mm in X, clear of the front-left zone.
- Reach is measured to the palm rear face (133 - 43 = 90, calculated), so 90 / 85 / 80 / 75 survive the crest
  move.
- Sec 9 covers every feature on the brief's approved list: palm shape, thumb faces and their place, 10 mm ledge,
  5 mm difference, the four settings (including the fitting limit and the one-way lock), no fasteners.
- K-35 (critical): the 25 mm nose, with the residual below the deck stated, a chamfer, a rule and test 13.
- K-14: the lips are on the inner legs only. The inner leg is at 2.8 MPa (5.5 with a corner factor), the outer
  legs carry no hook load, and the roof corners are filled. The 18.1 MPa stop case is stated with its 940 N
  limit.
- K-19: all four loaded corners get fills (0.4, 0.4, 1.0, 0.3). K-17 (13.2 to 16.3) and K-18 (14.6 to 16.7)
  match the judge's rows.
- Lip and flange geometry are consistent (calculated): lip line x + z = 53.769; flange bevel x + z = 53.203,
  giving Z 11.203 at X 42.0 and X 45.869 at Z 7.334.
- Sled height: bottom Z 5.4, 0.4 mm over the floor. Grip base 80 wide, 1.27 mm to each lip edge.
- Fitting arithmetic: 8.574 / 3.574 mm of room; first-grip window 113.6 mm.
- Win travel 29.787 to 14.787 mm. At least 25.213 mm of sled stays in the losing half (calculated).
- Crest-case scaling reproduces (calculated): factor 1.555, giving 19.1 / 21.6 / 11.0 MPa. The shoulder bearing
  comes to 17.05, at the target (the plan does not name it).
- `seam_keep()` reaches Z 44, above the 35.8 crest (R11).
- At the v19 stop the flat-hand line of action is about 11.8 degrees (calculated), against v18's 29.4, so the
  nose eases K-21 near the stop.
- The arched-brace rule and the lift angle do not conflict. A braced squeeze does not reach release
  (verify_C4); E-03's 18 to 29.9 degree band is a hand off the palm block.
- K-39 tipping: verify_C6 narrows lifting to an arm or wrist lift with the opponent's palm off. The pads, the
  mat, the brace rule and test 17 are sized to that.
- R15: the rails end at 54.0, so the parked sled rests on rigid wall, not on the strips.
- Decision 4 compares like with like: 5.5 to 8.7 against 13.6, both without friction.
- The opening sweep with a grip left on is covered by docs_checks C3 at build time and by test 10 by hand.
- Stop contact is 324 mm2 against a 300 mm2 check. The plan's value wins over the C2 example of 600, by the
  plan's own rule.
- Decisions 2, 3 and 4 are real either-or choices, each with a default.

## Not checked

- The seven reviews were sampled, not read in full. E-03, E-07 and S-08 to S-11 were read in full; the rest by
  headings only. Other findings may have sub-items that no cluster fix carries.
- `verify/verdicts.json` was not opened. Of the cluster files, only K-21 and K-35 were read; K-39 was searched.
  `clusters.json` was excluded by the brief.
- The diff section of `frame_seam_judge.md` (about lines 473 to 670) was read only in part.
- No build, mesh or slicer run. Every "calculated" figure here is a hand calculation from the plan's and the
  judges' own numbers, done once.
- G1's point about the sled moving during the release is reasoning, not a calculation. G6's forces assume the
  judge's 15 to 1 ratio and lip formula.

## Working notes (file by file)

### BRIEF.md and ADDENDUM.md

- Binding: two frame halves; sled and two grips separate drop-in parts; four reach settings 90/85/80/75 around a
  fixed start centre; each half 256 cube with 5 mm margins, clear of 18 x 28 front-left; no metal hardware, no
  fasteners. Strength target 17 MPa in-plane, 9 MPa across layers at 1000 N; where missed, say by how much.
- Addendum: every confirmed problem gets a fix; approved-feature changes are the default, listed under "Changed
  approved features" (old, new, why, cluster); "Needs the user's decision" only for real either-or choices, each
  with the default the builder builds. Refuted or downgraded clusters still get a cheap fix sized to the evidence.
- Verified numbers to check the plan against: hook lips 11.0 mm (Y -45 to -34), free lift 1.150, release lift
  0.731 at 6.711 deg, free tilt window 6.32 to 10.37 deg; tooth roots 30 x 2.0 at 66.7/100/75 MPa, lock lets go at
  180 to 410 N; notch lands 30 x 2.5, arm 1.4 to 1.8, crack at 310 to 600 N; tail hook outer leg root 7.5 to 26 MPa
  across, groove roof corner 17 to 59 MPa; shell top 13 to 23 MPa (over only at settings 60, 65); four corners
  under load (tooth roots, notch floors, groove roof-to-leg, crimp root); 0.5 mm radius prints as one 0.2 step;
  fatigue adds nothing beyond the target; print deviation 0.15 mm per face on layer 1, 0.4 x 45 relief covers it;
  flat grip rails 0.40 per side (0.45 without first-layer relief at groove mouths); seam in compression in table
  play, slack opens only with a half unloaded; seam-end warp lift 0.19 to 0.31 binds tooth tops at 0.16 flank
  clearance; released grip under upward pull passes next notch, lift threshold 17 to 28 deg (24 to 34 with
  mu 0.25); opening: only the parking-side grip comes off, the half holding the sled is lifted; fifth seat at
  hold centre 75.0 to 75.25 (reach 65); pocket crimp-to-palm wall closes to 0 (879.5 mm2), critical, exposure is
  own thumb or dropped little finger.

### DESIGN_PLAN.md, first read (items to check against the area files)

- Sec 1 item 3 says "5.5 to 8.7 MPa at 1000 N on one tooth ... (target 9)" with no friction caveat; sec 3
  table gives 11.3 / 13.2 MPa with friction 0.25 on one tooth alone (met only to 790 / 680 N). Sec 12 says K-11,
  K-12 "yes, by the panel's formula". Proof load 2000 N on one tooth with friction: 22.6 / 26.4 MPa against 18
  MPa across-layer strength (calculated from the plan's own rows). The sharing case assumes "worst at twice its
  even share": check the basis in sled_grips_judge.
- K-14 (major, verified): v18 outer leg root 7.5 to 26 MPa across layers and groove roof corner 17 to 59 MPa.
  Plan sec 3 / sec 12 report only the lip root (11.6 to 14.9 in play, 18.1 at the stop). Check the judge for the
  v19 inner-leg root (tension along Z = across layers) and the roof corner.
- Sec 3 hook free lift 0.9 / 1.7; tilt window 3.1 to 7.0 deg; sec 12 K-22 "at least 0.6 deg wide in the worst
  print case". Check against judge.
- Sec 3 seat: "0.75 mm under the tooth tips" but tooth tip Z 16.6 and notch floor Z 15.8 give 0.8 (fills may
  explain). Minor.
- Sec 8.1 bar "clears ... the guide wall tops by 7.27 mm": that is a vertical gap at X 42.27 (the chamfer
  edge), true minimum from the 45 deg underside line x - z = 19 to the lip corner (41.27, 16.0) is about 4.4 mm
  (calculated). Not a problem, only a loosely stated number.
- Sled height check: sled top 18.8 (centre bridge) minus 13.8 tall = bottom Z 5.0 = floor. Consistent.
- Lip/flange geometry: lip line x + z = 53.769; flange bevel 0.40 normal offset gives x + z = 53.203; at
  X 42.0, z = 11.203 and at z 7.334, x = 45.869: consistent with the plan's numbers (calculated).
- Strips are 0.5 mm proud of the palm wall (R15: 1.787 - 1.287). Nose stop face Z 11.6 to 17.8 overlaps strips
  Z 12.2 to 17.2 at X 16 to 30.
- Fitting arithmetic (A at 90: 8.574 room; at 85: 3.574) checks: sled centre -29.787, B end 25.213, wall
  111.787, gap 86.574, grip needs 78.
- Opening with the kept grip: with the sled parked in B, grip A's nose reaches 25.2 mm (setting 90) to 40.2 mm
  (setting 75) into half A (calculated). The v18 opening sweep (0.000 mm3) predates the nose. Check whether any
  v19 design swept the half lift with the kept grip's nose over the other half, and the grip base width against
  the lip edges (X +/-41.27).
- Take-apart steps 3-4: frame "picked up", both hands squeezing the seam, then "lift the half that holds the
  sled straight up 19 mm": what holds the other half? Compare with frame judge sec 2.6.
- Reach definition: sec 9 says the crest moves from Y 113.787 (v18) to Y 115.787. If reach is measured to the
  crest, all four reach values grow by 2 mm (binding). Check how reach is defined and whether hold centres
  were adjusted.
- K-48 thumb wing: "17 to 24 MPa at the 300 N misuse load only": over 17 at a misuse load; check direction
  (in-plane or across layers) in hands_table_design.
- Test order: lock strength (the most uncertain number, K-11/K-12) is tested only in test 14, which needs both
  frame halves printed. A sled-and-grip pull jig could come before the frame halves.
- Sec 10 decision 4 and sec 13 mention the jolt at the stop (sled must push with about 0.52 of the winner's pull
  to jump his grip): considered; tests 6 and 15.

### CONSOLIDATED.md (cluster table, interfaces, ID map)

- Counts: 6 critical (K-01, K-02, K-10, K-11, K-12, K-35), 23 major, 31 minor. Plan sec 12 severities match the
  table for every row I compared.
- Interfaces line 101 (pull direction): E-03 estimates a real pull at 7.3 to 9.2 deg above level at the start and
  29.4 at the stop for a flat hand, and 18.0 to 29.9 deg for an ARCHED hand. The plan's K-37 rule tells players
  to brace in the arched posture, and the plan's v19 lift-out angle is 11 to 14 deg (18 to 21 with friction).
  Needs checking in K-21 cluster file and verify: if the arched pull is really 18 to 30 deg, the recommended
  posture lifts the grip out in normal play.
- Interfaces line 99: E-07 says with one palm off a pull 4.5 to 5.4 deg above level rocks the device. K-39 fix is
  pads only.
- Interfaces line 102: slicer settings disagree between reviews; plan 8.1 gives frames no first-layer
  compensation value and no wall/infill rule beyond "bosses solid". Check frame judge.
- Line 1859: palm slope 24.34 mm planar = nominal 30 less two radii; plan sec 9 says 17.86 mm planar with "30 mm
  nominal kept". Consistent in kind.
- Every finding ID is in exactly one cluster (map at the end), so category B is about sub-items inside a finding
  that the cluster's fix does not carry.

### K-21 cluster file and verify SUMMARY (K-11, K-12, K-14, K-17, K-19, K-20, K-21, K-22)

- K-21 verify_C4: v18 release needs 21.7 to 32.1 deg (frictionless teeth), onset 15.3 deg at pad Z 24.78; "a
  braced squeeze does not reach that"; an arm pull with the hand off the palm block can. Flat braced hand line of
  action 7.25 to 9.16 deg at the start, 29.36 deg at the v18 stop (finger face 16 mm from the crest).
- Calculated for v19 (finger face local -7, nose end local 32, crest Y 115.787 Z 35.8, pad 9 mm under it): at the
  stop the finger face is at Y 72.787, line of action atan(9 / 43) = 11.8 deg; at the reach 90 start 7.0 deg.
  The nose makes the flat-hand pull flatter at the end of travel, so the K-21 worry near the stop shrinks. Sound.
- K-14 verify: v18 outer leg root 7.5 to 26 MPa across, groove roof corner 17 to 59 in-plane. Judge sec 2.7
  covers both: lips on the inner legs only (paired, pushes and moments cancel), inner leg 2.8 MPa across (5.5 with
  a corner factor of 2), outer legs carry no hook load, 0.4 fills in the inner-leg roof corners. Sound.
- Judge sec 2.7 also gives, and the plan omits: (a) rail neck at the win stop 7.2 MPa, 10.3 "if only 7 mm of neck
  works" (target 9, across layers); (b) the lock "outer bound" row (whole 1000 N as a line on the far edge of the
  overlap): tooth 10.3, land 12.3 MPa, met only to 870 / 730 N. Plan sec 3 table has neither.
- K-19's four loaded corners all get fills in the judge: notch foot 0.4, inner-leg roof corners 0.4, finger-face
  root 1.0, tooth root 0.3. Sound.
- Judge sec 5: opening with a grip left on "calculated; not swept against the real frame" (base 80 inside 82.545,
  bar 88 between bosses 94). Plan sec 13 does not list this one by name; R9's first-build reads do not include it.
  Stack of plays (grip 0.4 + sled 0.5 + seam 0.45 = 1.35 against 1.27 at the lip edge) could rub; low stakes.

### sled_grips_judge.md (sections 1 to 8)

- K-21 OMISSION (important): judge sec 6 decision 2 says "If the sled is already more than 20.2 mm toward the
  other player (possible only while the other grip is at 90 or 85), the tail leaves the rib and rails first and
  the grip comes off in the hand (calculated)"; judge sec 3 K-21 says "(off centre: section 6, decision 2)".
  Plan sec 3 K-21, sec 10 decision 5 and sec 12 K-21 all say only that the grip "slides until its nose is on the
  palm wall, with the bar still 25 mm from the wall". Checked: slide to the wall = 79.787 - hp + d; slide to leave
  the rails = 100 - hp; off when d > 20.213 (calculated). d reaches 29.787 / 24.787 when the winner is at 90 / 85.
  So a losing player whose grip lifts out at an upward pull, with the winner at 90 or 85, has the grip come off in
  the hand under load: the v18 K-21 consequence, which the cluster file says "would be critical".
- Judge sec 2.4 (h): main() still calls index_teeth(), the v18 sweeps and hold_terminal_face_local_y_mm; export
  with V19_EXPORT_ONLY "until they are rewritten" by docs_checks. Plan sec 13 says the docs_checks design is a
  specification, none written as code. Check docs_checks_design for enough detail.
- Judge code types many numbers inside geometry functions (centre bridge box -40.7725, 40.7725, -4, 4, 10.8,
  18.8; mark 18.7; rail/rib neck foot 10.8; sled_body corner radius 3; cartridge radius 2; crimp_bar -7, 7, -10,
  10, +10; finger fill -8.0, -6.99, 1.0). Plan sec 5 / K-56 says "a scan fails the build on a new typed number in
  a geometry function". Check whether docs_checks_design's scan has an allow-list or would fail on the area code.
- Judge sec 7 not-checked items the plan's sec 13 does not carry: levering the nose past the hook stop (a 15 to 1
  lever on the lips, no force calculated; my estimate: 30 N at the nose end puts about 19 MPa at a lip root with
  the judge's lip formula, 6 x 112 x 0.9 / (5 x 2.5^2), calculated, over the 17 target; guarded only by "do not
  lever past the stop"); "how far a loose grip clicks toward the centre when the sled stops" not worked out; wear
  of the 1.05 mm land tops and 1.2 mm tooth tips from clicking over (the one-way lock adds clicking as a normal
  motion).
- Judge test order: tests 1 to 4 need only sled and one grip; the lock pull test (judge test 7) is "frame closed
  on a table". Same in the plan (test 14 after all frame tests). The decisive K-11/K-12 question could be pulled
  with the sled clamped before any frame half is printed.
- Sled bottom Z 5.4 in CAD (0.4 over the floor), top 19.2: 13.8 tall. Grip base 80 wide (X +/-40), 1.27 to the
  lip edge. Finger-face root fill 1.0 at local -8 to -7. Nose stop face flat Z 11.6 to 17.8. All match the plan.

### frame_seam_judge.md

- Take-apart (judge 2.6 step 2-3, plan 8.3 steps 3-4): "Pick the frame up ... squeeze both hands" then "move /
  lift the half that holds the sled up 19 mm". After the squeeze the ridges are out and nothing holds the empty
  half vertically (judge's own table: "after a jerk ... nothing until pressed back down"); the thumbs press it
  down. Neither text says to set the frame back on the table before the lift, or what carries the empty half.
  The plan also dropped the judge's "(on half B press behind the socket, Y 15 to 28; on half A anywhere on the boss
  top, Y -18 to 0)". Hand-step gap (H).
- Judge interface line 931: thumb face check expects X 58 to 115.5, Z 0 to 12.5 (frame) and hands_table's face
  "to X 114, Z 0 to 11". Plan R2 and 6.2: X 58 to 114; plan sec 9: "flat X 51 to 114" (v19) and "X 56.5 to
  115.5" (v18); CONSOLIDATED line 100: v18 X 58 to 115.5. Inconsistent: check hands_table.
- Thumb face top drops from Z 12.5 (v18 flat top) to Z 11.0 while R11 raises palm and crimp 2.0 mm: relative to
  the hand the flat face top is 3.5 mm lower than in v18 (calculated). Sec 9 lists the face change and the 2 mm
  rise in separate rows and never says what they do together; the thumb landing work (K-36) was done at crest
  33.8. Test 16 would show it.
- Slicer for frames: judge 2.5 has only "seam bosses solid: a modifier box X 47 to 73.4, Y -18 to 28, Z 0 to 19 at
  100 %". The crest-case "11.0 MPa with 15 mm of floor" (plan sec 2) counts floor at X about 32 to 47, outside the
  modifier box: at a default sparse infill the floor is not solid there. No wall/infill rule for the rest of the
  frame anywhere in the plan (8.1 slicer row). Check hands_table for the wing (K-48) and palm.
- K-08 droop: judge gives 1.0 deg typical, 1.7 deg at g = 0.05, 0.33 at 0.15; plan says "about 1.0". Minor.
- Judge's PF sweep of opening with a grip on used v18 grips (0.21 to 15.21 mm over the other half); with the nose
  25.2 to 40.2 mm: "calculated; not swept" in both judges. Plan sec 13 does not name it.
- Strength scaling to the 35.8 crest checks: T = 1.38 C x (35.8 - 18) / (33.8 - 18) = 1.555 C; neck 12.3 x 1.55 =
  19.1; beside socket 13.9 x 1.55 = 21.5; with floor 7.1 x 1.55 = 11.0 (calculated). Shoulder bearing 11.0 x 1.55
  = 17.05 (at target, plan does not name it). Pads 15.3 x 2550 / 2380 = 16.4. Consistent.
- seam_keep() reaches Z 44 (19 + 1 + 24), above the 35.8 crest: R11's "cut box to Z 45" is met by the frame
  judge's code. Sound.

### hands_table_design.md

- Reach is measured to the palm rear face: ticks at Y 43 / 48 / 53 / 58 are the finger face at hold 50..65 and
  133 - 43 = 90 (calculated), so the reach numbers survive the crest moving. But the crest (where the arched brace
  sits) moves from Y 113.787 to 115.787: finger face to crest grows 2.0 mm at every setting. Sec 9 lists the crest
  move in the palm row but not this effect on the hand. F-class, small.
- 11b: "Reach-75 win travel 14.787 mm, 0.21 mm under the brief's 15 mm let-go travel" (verify_C6 line 18: the
  project DESIGN_BRIEF gives 15 to 40 mm for the loser's fingers to let go). Plan decision 1 cites only the 40 mm
  the owner rejected; the brief's own 15 mm minimum, missed at reach 75 (and 14.4 under load with the 0.35 mm
  seat offset, 13.9 to first strip contact with 0.5 mm proud strips: calculated), is not in the plan.
- 11b also: "For the largest thumbs (26 mm joint breadth) set stop_nose_length_mm to 26". Plan decision 1 says
  only that under 25 mm it no longer clears a finger. Omitted fact for the owner.
- Thumb face: hands_table measured "flat X 51 to 114 at Z 5.5" on coplanar faces at Y 133 from X 45 (palm rear
  face included) and says the frame check reads X 58 to 114. Plan sec 9 uses 51, R2/6.2 use 58. Two places in
  the plan, two different numbers for the same face (minor, C).
- Strips: 13 x 5 x 2 mm self-adhesive EVA or silicone in a 1.5 mm recess (0.5 proud), Z 12.2 to 17.2. Pads 1.5 mm
  sheet in 1.0 mm pockets (0.5 proud), cut 1 mm smaller than the pocket. Plan sec 8.3 says only "stick the pads
  ... and two strips": sizes are in the area file, fine, but the plan never gives the strip and pad size the
  owner must buy (decision 3 is about buying them).
- With pads 0.5 mm proud the frame rests on six pads only (1,920 mm2 per half); the seam region and the thumb
  wings hover 0.5 mm above the table. No area considered what the seam (K-07 compression on a table) or the
  K-05 lift does when the halves stand on soft pads instead of the table. Low stakes: the halves still meet on
  their pads; noted.
- Opening with the kept grip was measured by hands_table (0.0 mm3, hold 50 and 65) on its v18-seam copy. Partly
  answers the judges' "not swept"; fine.
- hands_table K-35 residual test asks "whether a fingertip lying on the nose can curl over its end". Plan test 13
  covers it with a soft rod.
- Stop impact energy "about 0.7 J for a coasting sled (C6)" is outside every stress row; plan sec 13 says impact
  at the stop not modelled. Stated.

### docs_checks_design.md

- K-56 AST scan "fails the build on a new typed number inside a geometry function. Allowed literals: 0, 1, 2, 0.5
  and tolerances named in P." The code the plan tells the builder to paste types dozens of numbers inside geometry
  functions: frame judge says so itself ("Typed inside the new functions rather than named: the plan corner radii
  (in seam_plan()) ... the ear positions (in brim_ears()) ..."; far=160.0, wide=130.0, ear spots 115.0, 128.0,
  xo-9.4); hands_table: rounded_block(45, ...), box(46,115.5,60,131.5,0,20), brace trapezoid (39,-1),(92.5,-1),
  (73,18.5),(58.5,18.5), root (55,63,66,86,-4,18), ticks 46.8, 49.4, 51.1, 1.6, 43..58, pockets (-50,50,116,128),
  pointers 41.8, 44.6, 47, 18.8, recess 12.2, 17.2, 18.7; sled_grips: box(-40.7725,40.7725,-4,4,10.8,18.8), 18.7,
  10.8, -7, 7, -8.0, -6.99. Plan sec 6 even says such detail parameters "are in the area files". The merged build
  fails its own scan, or the builder must invent about a hundred names. Not reconciled anywhere (no R-line).
- C2 asks that "each check must be shown able to fail once: the builder edits one parameter in a build copy so the
  row should fail" = planted faults. The owner's standing hard rule (global CLAUDE.md, BRIEF "Checks rule": no
  planted faults, no tests written to prove other tests, unless he asks) forbids exactly that. Plan sec 5 / sec 12
  K-51 rely on "each row family shown able to fail" without flagging the conflict or asking the owner.
- C5: "assert g of at least 0.4 mm" for every straight slide; designed clearances include 0.35 (loaded tooth face,
  v19_fit_loaded_mm), exactly 0.40 (relieved seam faces 0.2 + 0.2, sled bevel normal, grip on rail heads), and
  paths that end in designed contact (pads, stop). No per-path threshold is given; the tilted re-index pose's
  tooth-to-rib gap at the hook stop is not stated anywhere. Builder must pick thresholds.
- C1 declared values "are the ones in the parameter table of DESIGN_PLAN.md": several interface clearances have
  no parameter (grip side to lip edge 1.27, tooth tip to notch floor 0.75 / 0.8, sled flange 0.40 normal, boss to
  sled 1.131). Derivation left to the builder. Note.
- C2 example "stop contact area at least 600 mm2"; plan R14 / 8.1 say 300 mm2 (324 expected). Plan wins by its
  own rule; fine.
- K-59 text says "cut the tail recess from the deck slab before ..."; the tail recess is deleted in v19 (K-28).
  Stale instruction; note.
- C3 sweeps frame opening with grips on at every allowed step: this covers the judges' unswept "opening with the
  nosed grip left on", at build time. Good.
- The whole check suite exists only as a description; main()'s v18 checks break on the merged parts (index_teeth
  gone). Plan sec 13 says so. Note, not a gap in itself.

### K-35 cluster file; plan sections 3, 10, 11, 12 re-read for K-21

- K-35 is "yes, with a stated residual" (below the deck, nose chamfer, rule, test 13). The plan states the
  residual in sec 12 and the closing summary. Sound as stated.
- K-21 cluster file line 5: in v18 "the grip leaves its rails under full load and the sled snaps to the other
  stop, which would be critical". In v19 the snap to the other stop is bounded by the winner's nose; the grip
  leaving its rails is not bounded when the sled is more than 20.2 mm toward the other player (judge decision 2,
  lines 675 to 677). Plan sec 3 line 158, decision 5 line 513 and sec 12 line 614 all drop that sentence.
- Dynamics (reasoning, not calculated): once the loser's lock lets go, the winner's pull is unopposed and the sled
  runs toward the winner's stop while the loser's grip slides toward the loser's wall. The grip leaves the rails
  first if the sled passes 20.213 before the nose reaches the wall, and the sled can only stop short of that if
  the winner is at 80 or 75 (stops 19.787 / 14.787). So the judge's "already more than 20.2 mm" condition
  understates the case: with the other player at 90 or 85, a lift-out from nearer the centre can end the same way.
- Arched posture vs lift angle: E-03 (ergonomics_safety.md line 119) estimates an arched hand pulls 18.0 to 29.9
  deg above level (not measured; verify_M4 line 110 "not reproduced"). The plan's v19 lift starts at 11 to 14 deg
  (18 to 21 with friction 0.25). The plan's instructions say "brace the palm in the arched posture (K-37)" and "do
  not pull at more than a slight upward angle (K-21)" in the same sentence list (lines 445 to 448). Nowhere does
  the plan put the two angle bands side by side. Test 14 pulls through a scale at 15 to 20 deg (not with a hand,
  and not up to 29.9); no test measures the direction an arched hand actually pulls on the assembled lock.
- Test 14 is the only place K-11/K-12 (the two critical lock clusters) meet a real load, and it needs "Frame
  closed on a table" (line 571), so it sits after all frame-half tests (8 to 13). Sec 11 says "Coupons come before
  any full part" and "cheapest first"; a sled-plus-grip pull with the sled clamped needs no frame half.

### Category B sample: ergonomics_safety E-03, E-07; strength_petg S-08 to S-11; verify SUMMARY K-21, K-39

- Arched posture vs lift angle: RETRACTED as a gap. verify_C4 (SUMMARY line 161, 163): "A braced squeeze does not
  reach that"; the release needs an arm pull "with the wrist 47 to 65 mm above the palm crest and the hand off the
  palm block". E-03's 18.0 to 29.9 deg band is that hand, not the plan's heel-on-crest brace (38 to 54 deg palm
  pitch), which is a closed loop with a line of action near the flat hand's 7 to 12 deg. The plan's two rules do
  not conflict. The plan's 11 to 14 deg is an onset figure; release comes 7 to 8 deg later (verify_C4).
- This also means G1's event needs an off-posture arm pull. It does not change that the plan states its result
  wrongly.
- E-07 tipping (K-39 title "tips when one palm comes off"): RETRACTED as a gap. verify_C6 (SUMMARY line 336 to
  338): the lift cases treat finger lift and the same hand's palm load as independent when in a squeeze they
  cancel; "Lifting follows only from an arm or wrist lift with the opponent's palm off." The plan's pads, mat,
  brace rule and test 17 are sized to that evidence.
- S-08 (major, fatigue) fix: "Write a check into the instructions: whitening at a notch floor or at the hook lip
  means reprint" and treat grips and sled as replaceable. The plan's instruction rules (lines 445 to 448) do not
  carry it; K-20 is "partly" with no instruction. E-03 fix 4 "a rule: forearm on the table" is not carried either
  (the plan's rule is "do not pull at more than a slight upward angle"). Cheap lines; note.
- Project brief proof load (BRIEF line 95: "proof 2000 N without yield"): the plan never mentions it. Doubling
  the plan's own stated misses (linear, calculated): one tooth alone with friction 22.6 / 26.4 MPa against 18
  across; hand-held crest case 38.2 / 43.2 against 34 in-plane; hook lip at the stop 36.2 against 34. Test 14
  stops at 1000 N.
- Decision 4 (line 502 to 503): "It is the only lock found that meets the strength target inside the 5 mm pitch
  (5.5 to 8.7 MPa on one tooth at 1000 N; target 9)". Like-for-like with the two-way 13.6 (both frictionless,
  judge line 664), but the judge adds "Friction on the tooth faces adds to both"; the plan's decision text drops
  that, and sec 3's own friction row (11.3 / 13.2) does not meet the target on one tooth alone.
- verify_C6 line 18 confirms the omitted fact for decision 1: "At reach 75 the 14.8 mm win travel is under the 15
  to 40 mm the brief gives for the loser's fingers to let go (line 186)". The plan quotes only the second half of
  that sentence (the 40 mm the owner rejected).
