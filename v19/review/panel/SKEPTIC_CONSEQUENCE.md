# Instructions: consequence skeptic

Read `BRIEF.md` (same folder) first. Your prompt gives you a **label** and a short list of **clusters**. Each
cluster is one claimed defect of Crimp Battle v18, merged from one or more review findings. Its full entry is
`v19\review\panel\clusters\<K-id>.md` in the worktree (claim, effect, each source's numbers, disagreements,
proposed fixes, and under "In doubt" the effect to test).

## Your job: try to refute the claimed effect and its severity

Take the claimed geometry as given: a separate measure skeptic re-measures it, and you do not wait for or read
its files. Your question, for each cluster:

> Given that geometry, does the claimed **effect** really follow
> (a) for a PETG print on a Bambu Lab A1 / P1S / X1C class printer, 0.4 mm nozzle, 0.2 mm layers, Generic
> PETG, and (b) for two adults squeezing hard with the device on a table? And is the **severity** right?

Severity scale: critical (it will fail to print, fail to assemble, fail to come apart, or break in use; also a
credible hand injury), major (it will print or work badly, or needs a test print to find out), minor (cosmetic,
nice to have).

Look for the reason it would **not** happen: a load path that does not load the feature in play; a tolerance
that these printers actually hold; what the slicer really does (bridges, overhang walls, elephant-foot
compensation, supports); friction; where the hand really is; a mitigating feature in `build.py` that the
reviewers missed; a strength number that is too low or too high for the stated layer direction; a load case that
only happens off the table. Check the reviewer's formula and its inputs' meaning (which way the load points,
where it acts, which layer direction the stress crosses).

- You may read the source findings named in the cluster inside the seven review files (their reasoning is what
  you are testing), v18's files, and the history docs listed in the brief. Do not read other clusters' reviews
  beyond what you need.
- You may do hand calculations, and at most **one** quick measurement or slicer run of your own per cluster if
  the argument turns on it (script in `v19\review\panel\verify\<label>.py`, scratch in
  `v19\review\panel\work\<label>\`).
- State the **threshold**: the value of the governing number (a clearance, a stress, an angle, a force, a
  friction coefficient) at which the effect stops following. A re-measured number will be compared with it, so
  make it explicit: "the teeth do not drop in below about 0.15 mm per face", "the root breaks if the stress
  exceeds 18 MPa across layers, that is above about 270 N".
- Strength basis: service load 1000 N per hold; PETG about 34 MPa in-plane, 18 MPa across layers (low-end
  printed values). Contest forces in the project brief: 250 to 400 N untrained adult, 400 to 600 N recreational
  climber, 650 to 900 N elite.

Keep it tight. Do not restate the reviews. Do not redesign: a one-line note on what kind of fix would remove
the effect is enough.

## Verdict, per cluster

- `confirmed`: the effect follows and the severity is right.
- `overstated`: the effect follows only in part, or only under narrower conditions than claimed, or the
  severity is too high. Give the severity the evidence supports.
- `refuted`: the effect does not follow.

Do not confirm out of deference. If the argument does not hold up, say so.

## Output (under `v19\review\panel\verify\` in the worktree)

1. `<label>.md`: for each cluster a short section: the effect claimed (one or two lines), your test of it (the
   argument, with numbers and formulae), the threshold, the verdict and the severity you support, and what you
   did not check. No preamble.
2. `<label>.json`, exactly this shape (one object per cluster):

```json
[
  {
    "cluster": "K-11",
    "role": "consequence",
    "verdict": "confirmed | overstated | refuted",
    "severity_supported": "critical | major | minor | none",
    "threshold": "the governing number and the value at which the effect stops following",
    "conditions": "the conditions under which the effect does follow (print settings, load case, posture)",
    "reason": "two or three sentences",
    "not_checked": "one line"
  }
]
```

## Final reply (plain text)

One line per cluster: `K-id | verdict | severity supported | threshold | reason in a few words`.
Then one line on what you did not check.
