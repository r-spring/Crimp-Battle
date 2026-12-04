# Task: build Crimp Battle v19 from v18 and the four reviews

Four reviews of v18 are in your worktree (they reached your branch before you started):
`v19/review/mechanics.md` (M-), `v19/review/petg_print.md` (P-), `v19/review/independent_grok.md` (G-),
`v19/review/strength_petg.md` (S-), with their scripts beside them. Read all four in full.

1. **Copy v18 into `v19/`** in your worktree: `cad/build.py`, `cad/cadlib.py`, `cad/threads.py`,
   `structural_screen.py`, `build_viewer.py`, `viewer_template.html`, `viewer_layout.js`,
   `verify_viewer.cjs`, `verify_exported.py`, `DESIGN_DECISIONS.md`. Do not copy `__pycache__`, the stale
   v16/v17 STLs or `index.html` (it is regenerated). Commit that copy first as "v19: copy of v18" so the diff of
   your changes reads cleanly.
2. **Triage every finding** from the four reviews into `v19/FINDINGS_RESOLUTION.md`: one row per finding ID,
   with decision (fixed / partly fixed / rejected / needs a test print), the change made, and the before and
   after number that shows it. Where reviewers disagree, decide and say why. Reject a finding only with a
   reason grounded in the geometry. A duplicate points to the row it duplicates.
3. **Fix the accepted findings in `v19/cad/build.py`.** Keep: exactly two frame halves as the two large pieces,
   the sled and two grips as separate drop-in parts, the four reach settings, the approved palm shape, the
   low flat thumb faces, the 10 mm crimp ledge and 5 mm height difference, no metal hardware. Every part must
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

Leave `v19/review/` as the reviewers wrote it, and do not create `v19/bambu/` (a later card slices v19).

Final reply: the path of `FINDINGS_RESOLUTION.md`, counts of fixed / rejected / needs test print, the part
list with print size and bed margin, and the exit code and summary line of `python v19/cad/build.py`.
