# Instructions: measure skeptic

Read `BRIEF.md` (same folder) first. Your prompt gives you a **label** and a short list of **clusters**. Each
cluster is one claimed defect of Crimp Battle v18, merged from one or more review findings. Its full entry is
`v19\review\panel\clusters\<K-id>.md` in the worktree (claim, where, each source's numbers, disagreements, and
under "In doubt" exactly what to re-measure).

## Your job: try to refute each claim by measuring it yourself

For each of your clusters, re-measure the claim on v18's exported meshes with **your own script, written from
scratch**, and say whether the claim stands.

- Meshes: `C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\assembly\*.stl` (assembled positions) and
  `v18\print\*.stl` (print orientation). Read them in place (read only). If you need parts in other poses, or a
  section of a solid before export, use a build copy in your scratch folder (recipe in the brief).
- **Independence.** You may read your cluster files and v18's own files (`build.py`, `model.json`,
  `DESIGN_DECISIONS.md`, `v04\research\` for anthropometric numbers). You may **not** run, copy or read the
  reviewers' scripts and result files: nothing under `v19\review\mechanics\`, `grok\`, `slice_v18\`,
  `strength\`, `ergonomics\`, `cad_integrity\`, `as_printed_fit\`, nor `measure_v18.py` / `measure_v18.json`.
  Do not read the seven review `.md` files either: the cluster file carries the claim.
- **A claim that rests on a hand calculation** (a stress, a force, an angle, a threshold): measure its geometric
  inputs on the mesh (section size, lever arm, area, gap, height of the load line), then redo the calculation
  yourself from first principles and state your formula. Do not copy the reviewer's formula without checking it.
- **A claim that rests on a simulated print** (as-printed growth, elephant foot, sag): measure the CAD clearance
  or geometry it starts from, and redo the arithmetic with the deviations the cluster states. You are checking
  the starting numbers and the arithmetic; the consequence skeptic judges whether the deviations are right.
- **A claim that rests on a hand proxy**: measure the device side (positions, heights, widths, reach distances)
  and compare with the anthropometric numbers in `v04\research\` using simple, stated hand geometry.
- **A disputed number**: measure which source is right.
- **A claim about what `build.py`'s checks do**: read the check's code in `v18\cad\build.py` and
  `v18\checks.json`, and where it helps run a build copy with the input changed to see whether the check can
  fail. That is your measurement.

Keep it tight. One script (or one per cluster), run once. If a script has a bug, fix it and rerun; do not rerun
a script that gave an answer. Do not measure things outside your clusters. Do not restate the reviews.

## Verdict, per cluster

- `confirmed`: your numbers agree with the claim within the tolerance that matters for its effect.
- `partly`: the defect exists but a number differs materially, or only part of the claim holds. Give your numbers.
- `refuted`: the measured geometry does not show the claimed defect.

Do not confirm out of deference. If you cannot reproduce a number, say so and give `partly` or `refuted`.

## Output (three things, all under `v19\review\panel\verify\` in the worktree)

1. Your script(s): `<label>.py` (or `<label>_<n>.py`). Heavy scratch files (mesh copies, build outputs) go in
   `v19\review\panel\work\<label>\`, which is not committed.
2. `<label>.md`: for each cluster a short section: the claim as you understood it (one or two lines), your
   method (two to five lines, with the formula if you calculated), a table `quantity | claimed | measured |
   unit`, the verdict with one line of reason, and what you did not check. No preamble.
3. `<label>.json`, exactly this shape (one object per cluster):

```json
[
  {
    "cluster": "K-11",
    "role": "measure",
    "verdict": "confirmed | partly | refuted",
    "numbers": [ {"quantity": "tooth root section", "claimed": "30 x 2 mm", "measured": "30.0 x 2.0 mm"} ],
    "reason": "one or two sentences",
    "not_checked": "one line"
  }
]
```

## Final reply (plain text)

One line per cluster: `K-id | verdict | the key measured number against the claimed one | reason in a few words`.
Then one line on what you did not check.
