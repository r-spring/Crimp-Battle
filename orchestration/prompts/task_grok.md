# Task: independent top-to-bottom review of Crimp Battle v18

You are one of four independent reviewers and you see no one else's findings. Review the **whole design from
top to bottom**, with fresh eyes: geometry, mechanism, ergonomics, how the two frame halves fit together and
come apart, how each part prints in PETG, strength, and whether the documentation matches the geometry. Do
not change the design; report. A builder card will fix what you find.

Measure on v18's exported meshes where you can (Python with trimesh or manifold3d), and quote `build.py` line
numbers. Do not trust `v18\checks.json` on its own: an earlier review found checks that agreed with the model
while the model was wrong.

Write `v19/review/independent_grok.md` in your worktree; any scripts in `v19/review/grok/`. Prefix `G-`.
