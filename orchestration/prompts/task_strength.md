# Task: PETG strength and load-path review of Crimp Battle v18

You are one of four independent reviewers. Your angle: **will each part survive two adults squeezing as hard
as they can, printed in PETG in its planned orientation?** Do not change the design; report. A builder card
will fix what you find.

1. Trace the load paths for one player's full squeeze, and for both, through crimp, grip, grip teeth and tail
   hook, sled, channel lips, frame halves, seam teeth and palm ramp. Note which are tension, compression,
   bending or shear, and which way each crosses the printed layers (print orientation is in `model.json`
   `parts[].print_orientation`; all parts print flat, Z up).
2. Check the weakest sections: seam teeth and their necks, grip teeth roots, tail hook lips, the notched rib,
   the sled section (`v18\structural_screen.py`, `structural_screen.json`), thumb braces, palm ramp. Use the
   design's assumed 1000 N pull and say what a PETG print (typical layer adhesion, 100 % infill, 6 to 8 walls)
   can take, with the source of each material number. Flag any section that loads layers in tension across
   the layer lines.
3. PETG-specific: creep under a sustained squeeze, stress concentration at sharp internal corners (fillets
   to add, with sizes), impact if the device is dropped, fatigue over many rounds.
4. Suggest the print settings the builder should state (walls, infill, layer height, any part needing a
   different orientation for strength), and any geometry change worth its cost.

Write `v19/review/strength_petg.md` in your worktree; any scripts in `v19/review/strength/`. Prefix `S-`.
