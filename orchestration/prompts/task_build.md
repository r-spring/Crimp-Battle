# Task: build Crimp Battle v19 from v18, the seven reviews and the design plan

Seven independent reviews of v18 are in your worktree, with their scripts beside them:
`v19/review/mechanics.md` (M-), `v19/review/independent_grok.md` (G-), `v19/review/petg_print.md` (P-),
`v19/review/strength_petg.md` (S-), `v19/review/ergonomics_safety.md` (E-), `v19/review/cad_integrity.md` (C-),
`v19/review/as_printed_fit.md` (F-).

Two files sit on top of them and are your starting point:
- `v19/review/CONSOLIDATED.md`: every finding merged into clusters, each serious one re-measured and
  challenged by two independent verifiers (confirmed, partly, refuted or overstated, with numbers).
- `v19/review/DESIGN_PLAN.md`: for each problem area, the design chosen by a judge from three independent
  proposals, with parameter changes, how each cluster is resolved, risks, and the items that need the user's
  decision.

Read both in full, then the reviews where you need the detail. Follow the design plan unless the geometry
shows it is wrong; where you depart from it, say so and why in `FINDINGS_RESOLUTION.md`.

**The user said "fix everything"** (2026-12-04). Every confirmed problem gets a fix; none is left as it is to
wait on him. Where a fix changes a feature he approved earlier (palm shape, the thumb faces and their place, the
10 mm crimp ledge, the 5 mm crimp-to-palm height difference, crimp width), build the fix the plan names, change
the feature only as far as the fix needs, and list each such change in `DESIGN_DECISIONS.md` under "Changed
approved features" (old, new, why). For a real either-or choice the plan leaves under "Needs the user's
decision", build the default it names and list the choice in your final reply. Still binding: the two frame
halves are the two pieces, the sled and two grips stay separate drop-in parts, the four reach settings stay, and
there is no metal hardware and no fastener.

1. **Copy v18 into `v19/`** in your worktree: `cad/build.py`, `cad/cadlib.py`, `cad/threads.py`,
   `structural_screen.py`, `build_viewer.py`, `viewer_template.html`, `viewer_layout.js`,
   `verify_viewer.cjs`, `verify_exported.py`, `DESIGN_DECISIONS.md`. Do not copy `__pycache__`, the stale
   v16/v17 STLs or `index.html` (it is regenerated). Commit that copy first as "v19: copy of v18" so the diff of
   your changes reads cleanly.
2. **Triage every finding** from the seven reviews into `v19/FINDINGS_RESOLUTION.md`: one row per finding ID,
   with decision (fixed / partly fixed / rejected / needs a test print), the change made, and the before and
   after number that shows it. Where reviewers disagree, decide and say why. Reject a finding only with a
   reason grounded in the geometry. A duplicate points to the row it duplicates.
3. **Fix the accepted findings in `v19/cad/build.py`.** Keep: exactly two frame halves as the two large pieces,
   the sled and two grips as separate drop-in parts, the four reach settings, no metal hardware; keep the
   approved palm shape, low flat thumb faces, 10 mm crimp ledge and 5 mm height difference except where a fix
   needs to change them (see "fix everything" above). Every part must
   fit 256 x 256 x 256 mm in its print orientation with at least 5 mm margin to each bed edge on the XY
   footprint (state the margin per part). The two frame halves must assemble and come apart along a path a
   person can follow by hand, and the meshes must prove it.
4. **Checks in build.py**: keep v18's checks that still apply, fix any a review showed to be tautological, and
   add checks for each fix where a measurement can show it (clearances per interface, separation sweep of the
   halves along the real disassembly path, bed fit with margin, support-free mating faces where measurable).
   `python v19/cad/build.py` must exit non-zero if any check fails. That command is your acceptance check
   (named check `v19-build`); run it once when you are done.
5. **Regenerate** `v19/assembly/`, `v19/print/`, `v19/model.json`, `v19/checks.json`,
   `v19/structural_screen.json` and the offline viewer `v19/index.html` (`build_viewer.py`). Make
   `model.json` text (status, print notes, assembly order, adjustment instructions, fastening) match the
   geometry; remove stale v16/v17 wording.
6. Update `v19/DESIGN_DECISIONS.md` for v19: what changed from v18 and why, measured numbers, what remains
   unverified. Plain words, short. Add a section "Printing in PETG" with the print settings per part
   (orientation, walls, infill, layer height, brim, supports or none, expected time and grams if the reviews
   measured them) and the assembly and disassembly steps a person follows by hand.

7. **First print tests.** If `DESIGN_PLAN.md` names small test prints (for example a short section of the seam
   joint, or the grip lock on a stub of sled, to check a fit before the long frame prints), generate them in
   `build.py` from the same parameters as the real parts, export them to `v19/print/` as `test_*.stl`, and list
   them in `DESIGN_DECISIONS.md` with what each one tells the user.

Leave `v19/review/` as the reviewers wrote it, and do not create `v19/bambu/` (a later card slices v19).

**Working method.** The user asked for as much effort and as many subagents as possible. You may use subagents
for work that does not edit `build.py` at the same time as you (for example drafting `FINDINGS_RESOLUTION.md`
rows from the reviews, or the `model.json` and `DESIGN_DECISIONS.md` text); only one agent edits `build.py`.
Give those drafting subagents model `opus` at max effort through the Agent tool's model parameter: the Fable
allowance is short this week and the geometry work in `build.py` needs it most.
Run subagents in the foreground with the Agent tool (several Agent calls in one message run in parallel). Do
not use background agents or background workflows, and do not end your turn until your work is committed: this
card runs headless, and background work dies when the turn ends. Commit after each numbered step so nothing is
lost if the session stops.

Final reply: the path of `FINDINGS_RESOLUTION.md`, counts of fixed / rejected / needs test print, the part
list with print size and bed margin, and the exit code and summary line of `python v19/cad/build.py`.
