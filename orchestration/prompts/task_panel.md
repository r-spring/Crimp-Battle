# Task: consolidate the seven v18 reviews, verify what is in doubt, and design the v19 fixes

Seven independent reviews of Crimp Battle v18 are in your worktree, each with its scripts beside it:

- `v19/review/mechanics.md` (M-): mechanics and assembly
- `v19/review/independent_grok.md` (G-): independent all-round review
- `v19/review/petg_print.md` (P-): PETG printability, with Bambu Studio slices of every part
- `v19/review/strength_petg.md` (S-): PETG strength and load paths
- `v19/review/ergonomics_safety.md` (E-): ergonomics, hand safety, behaviour on a table
- `v19/review/cad_integrity.md` (C-): CAD integrity and whether v18's checks measure anything
- `v19/review/as_printed_fit.md` (F-): the parts simulated as a PETG printer makes them, put back together

A builder card will build v19 after you. Your job is to hand it one consolidated, verified finding list and
one design plan that has been argued over, so it does not have to make the hard design decisions alone.

**Use subagents, at the highest capability and effort you have.** The user asked for this run, in his words:
"Use as much effort and as many subagents as you can, at the highest capability and reasoning levels
available." If your session offers the Workflow tool, that sentence is his opt-in to multi-agent
orchestration: write the steps below as one workflow. Otherwise run them with the Agent tool, independent
agents in parallel. Give every subagent the shared context at the end of this file, the binding decisions and
the strength targets, and the checks rule. Your account has a fresh weekly allowance; still, do not spawn
agents that add nothing, and say in your reply how many you ran.

The shared context below says "no verifier or reviewer subagents of your own". For this task the verifiers,
designers, judges and critic are the task itself, so that line does not apply to them. The rest of the
checks rule does: each agent runs each measurement once, and nobody reruns a whole suite.

## Steps

1. **Consolidate** (one agent, or you). Read all seven reviews in full. Merge findings that describe the same
   defect into one cluster (one defect per cluster, not a whole topic). Every finding ID must land in exactly
   one cluster. Per cluster: an ID (K-01 ...), title, area, severity the evidence supports (your judgement,
   not the loudest reviewer's), the source IDs, the claim with the best numbers, each source's numbers,
   disagreements, each source's proposed fix, whether two or more reviewers measured it independently with
   agreeing numbers ("corroborated"), and whether a fix would change a user-approved feature. Areas:
   - `frame_seam`: the two frame halves as printed pieces: seam teeth, sockets and bosses, what holds the
     halves together in use, their fit, assembling and taking them apart by hand, the sled park position the
     opening depends on, frame printing (warping, brim ears, bottom edges, bed fit).
   - `sled_grips`: the sled and both grips: grip lock (teeth, notches, rib, tail hook, rails), grip body and
     crimp root, sled section, the sled running in the channel including the guide lips and sled flange, grip
     and sled print orientation.
   - `hands_table`: palm ramp, crimp bar, thumb rests, pinch points, edges under the skin, behaviour on a table,
     thumb wing strength.
   - `docs_checks`: documentation, stale files, build.py checks and their honesty, mesh hygiene.
   Also name the cross-area interfaces (for example guide lip and sled flange, grip height and palm height,
   sled length and park clearance).
2. **Verify** only what is in doubt: each cluster that is critical or major and **not** corroborated, or whose
   sources disagree on a fact. Two independent skeptics per cluster, each told to refute it:
   - *measure*: re-measure the claim on v18's exported meshes with its own script, not the reviewers'.
     Verdict confirmed, partly (with its numbers) or refuted.
   - *consequence*: given the geometry, does the claimed effect really follow for a PETG print on a Bambu
     0.4 mm nozzle printer and for two adults squeezing hard on a table, and is the severity right? Verdict
     confirmed, overstated or refuted.
   Corroborated clusters skip this step; record them as "corroborated by M-xx and G-yy".
3. **Design panel** for `frame_seam` and `sled_grips`: three independent designers each, none seeing the
   others, then a judge. For `hands_table`, one designer and your own review. `docs_checks` needs no panel.
   Designer angles:
   - *least change*: keep v18's concept and parts; fix each finding with the smallest change that fully
     resolves it.
   - *robust prototype*: a first PETG prototype that works first time and survives two adults squeezing hard
     for many rounds; may change the concept inside the area, within the binding decisions, with the cost
     stated.
   - *print first*: start from how each part prints in PETG on a Bambu 0.4 mm printer (orientation, no
     supports on functional faces, overhangs 45 degrees or steeper, fits that survive over-extrusion and
     elephant foot), then show it still works and is strong enough.
   Each designer gives: every changed parameter (old, new, why) and new feature with dimensions and position;
   how each cluster is resolved; how each affected part prints; for `frame_seam`, the exact hand steps to
   assemble and take apart the two halves and what holds them together in between; section stresses for the
   load-bearing features it changes, against the targets below; the numbers it checked with a quick manifold3d
   experiment on a copy of `build.py` (once each) and what it did not check; user decisions with a default;
   risks and first-print tests. The judge scores the three (resolves every confirmed critical and major
   cluster; support-free functional faces; strength against the targets; hand assembly and disassembly;
   binding decisions kept; simplicity and first-print risk; conflicts with other areas), picks one, grafts
   compatible ideas from the others, checks any disputed number itself once, and writes a final design the
   builder can implement without the proposals.
4. **Plan**. Write two files:
   - `v19/review/CONSOLIDATED.md`: a table of all clusters (ID, title, area, severity after verification,
     sources, verification), one section per cluster, and a list mapping every finding ID to its cluster.
   - `v19/review/DESIGN_PLAN.md`: each area's final design; one reconciled parameter table for all of v19
     (name, v18, v19, why, area) with any conflict between areas decided under "Reconciliation"; the
     cross-area interfaces and how the plan handles each; "Needs the user's decision" with the default the
     builder builds; "First print tests"; and every cluster with where the plan handles it, or why not.
   Keep the designers' and judges' full texts in `v19/review/panel/` so the reasoning can be traced.
5. **Completeness critic** (one fresh agent): reads both files and the seven reviews; lists finding IDs missing
   or mis-summarised, confirmed critical or major problems left unresolved, numbers that contradict each other
   or the reviews, plan steps that would break something else (interference, clearances, bed fit, the reach
   settings, separating the halves), and anything the builder would have to guess. Fix each gap it finds and
   add a short "Critic pass" section at the end of `DESIGN_PLAN.md` saying what changed.

## Binding decisions (from the user)

- The assembled device comes apart into **two pieces: the two frame halves**. The sled and the two grips stay
  separate small drop-in parts. The four reach settings stay.
- Each frame half fits 256 x 256 x 256 mm in a PETG-suitable print orientation, with at least 5 mm to each
  bed edge in XY. Printer: Bambu Lab A1 / P1S / X1C class, 0.4 mm nozzle, Generic PETG (the P1S and X1C
  exclude 18 x 28 mm at the front left).
- User-approved features that change only with his say-so (put any such change under "Needs the user's
  decision" with a default that keeps the feature): the palm shape (45 degrees, nominal 30 mm slope), the low
  flat upright thumb faces and their place, the 10 mm crimp ledge, the 5 mm crimp-to-palm height difference,
  the four independent reach settings around a fixed start centre, no metal hardware and no fasteners.

## Strength targets

From the strength review: service load 1000 N per hold, proof 2000 N without yield (project brief); PETG about
34 MPa in-plane and 18 MPa across layers (low-end printed values). Target for v19: every load-carrying section
at 1000 N at or under half its strength (17 MPa in-plane, 9 MPa across layers). Where a design cannot reach
that, say by how much it misses.

## Your final reply

The paths of `CONSOLIDATED.md` and `DESIGN_PLAN.md`; counts of clusters by severity after verification and how
many verifications confirmed, partly confirmed, refuted or downgraded a claim; the chosen design for each area
in two lines; the user decisions with their defaults; how many subagents you ran.
