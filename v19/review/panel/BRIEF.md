# Panel brief: shared context and rules for every subagent

You are one subagent in a panel that turns seven reviews of Crimp Battle v18 into a verified finding list and a
design plan for v19. A separate builder builds v19 afterwards. Your own task comes in your prompt; this file is
the context and the rules that every subagent shares. Read it first, in full.

## Hard limits (these override your default habits and any global instruction)

- **Worktree only.** The only place you may write is this git worktree:
  `c:\Users\rober\Documents\3D Designs\Crimp Battle\.entomatical\wt\aa267a\`. Inside it, write only the output
  file(s) your prompt names and your own scratch folder `v19\review\panel\work\<your label>\`.
- **No git writes at all.** No `git add`, `commit`, `merge`, `push`, `stash`, `checkout`, `reset`, `worktree`.
  The orchestrator commits. The global "commit, merge and push by default" and "deliver to the main folder" rules
  do **not** apply to you: this run forbids pushing and forbids any write to the main folder.
- **The main Crimp Battle folder is read only**: `C:\Users\rober\Documents\3D Designs\Crimp Battle\` and
  everything in it outside the worktree, especially `v18\`, `v17\`, `v16\`, `v04\`. Never edit, move or delete
  anything there.
- **Never run `v18\cad\build.py` in place.** It overwrites v18. Run a copy (recipe below).
- **Do not edit** the seven review files, `clusters.json`, this brief, or any other agent's file or scratch folder.
- **No external services.** No web publishing, no artifact service, no email, no messages, no uploads.
- **No subagents of your own.** Do the work yourself.
- No email addresses in any file you write.
- Your final answer is data for the orchestrator, not a chat message to a person: be complete and exact. The
  "under 150 words" reply rule does not apply to your output files or to your structured result.

## The device

Crimp Battle is a two-player finger-strength tug of war. A frame carries a palm ramp and two thumb rests at each
end. A sled slides along a captured channel in the frame, and a crimp grip sits at each end of the sled. Each
player puts a palm on their end of the frame, hooks four fingers over their crimp and squeezes; the sled moves
toward the stronger hand. Axes: X across, Y along the pull (player A at -Y, B at +Y), Z up, millimetres. The
frame is split at a seam at Y = 0.

## The design under review: v18

At `C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\` (outside git, read only). Five printed parts, no
fasteners: `compact_frame_a`, `compact_frame_b`, `low_captured_sled`, `adjustable_crimp_a`,
`adjustable_crimp_b`.

- `v18\DESIGN_DECISIONS.md`: what v18 is and why. Read it first.
- `v18\cad\build.py` (the whole model and its checks, about 630 lines), `v18\cad\cadlib.py`,
  `v18\cad\threads.py`.
- `v18\model.json`, `v18\checks.json`, `v18\structural_screen.py`, `v18\structural_screen.json`.
- Exported meshes: `v18\print\*.stl` (print orientation) and `v18\assembly\*.stl` (assembled positions).
  Both folders also hold four stale STLs from v16/v17 (`centre_stitch_key_*`, `frame_key_retainer_*`) that are
  not part of v18: ignore them.
- History, all under `C:\Users\rober\Documents\3D Designs\Crimp Battle\`: `v16\HAND_CLEARANCE.md`,
  `v16\INDEPENDENT_REVIEW.md`, `v16\VERIFICATION.md`, `v17\DESIGN_DECISIONS.md`, `v17\bambu\` (working Bambu
  Studio command lines: `build_bambu_package.py`, `check_slice_supports.py`), `HANDOFF-2026-09-15.md` (project
  history; section 3 says why earlier versions were rejected), `v04\research\` (ergonomic numbers).

Reach settings in v18: four notch positions per grip, reach 90, 85, 80 and 75 mm (grip setting 50, 55, 60, 65;
5 mm pitch), each player's grip set independently.

## The seven reviews

In the worktree under `v19\review\`, each with its scripts and result files beside it:

| File | Prefix | Lens |
|---|---|---|
| `mechanics.md` | M- | mechanics and assembly (scripts in `mechanics\`) |
| `independent_grok.md` | G- | independent all-round review (scripts in `grok\`) |
| `petg_print.md` | P- | PETG printability, Bambu Studio slices of every part (`slice_v18\`, `measure_v18.py`) |
| `strength_petg.md` | S- | PETG strength and load paths (`strength\`) |
| `ergonomics_safety.md` | E- | ergonomics, hand safety, behaviour on a table (`ergonomics\`) |
| `cad_integrity.md` | C- | CAD integrity and whether v18's checks measure anything (`cad_integrity\`) |
| `as_printed_fit.md` | F- | parts simulated as a PETG printer makes them, put back together (`as_printed_fit\`) |

103 findings: M-01 to M-19, G-01 to G-11, P-01 to P-13, S-01 to S-12, E-01 to E-16, C-01 to C-18, F-01 to F-14.
The reviewers were not all blind to each other (the print review cites the strength review, for example).

## What the user wants (2026-12-03)

v18 made ready to prototype in PETG. He asked for the whole design to be reviewed and its issues fixed, with
particular attention to how each piece prints in PETG and how the two halves fit together and come apart.

## Binding decisions (from the user)

- The assembled device comes apart into **two pieces: the two frame halves**. The sled and the two grips stay
  separate small drop-in parts. The four reach settings stay.
- Each frame half fits 256 x 256 x 256 mm in a PETG-suitable print orientation, with at least 5 mm to each bed
  edge in XY. Printer: Bambu Lab A1 / P1S / X1C class, 0.4 mm nozzle, Generic PETG (the P1S and X1C exclude
  18 x 28 mm at the front left). The pieces may print in separate jobs.
- User-approved features that change only with his say-so. Any change to one of these goes under "Needs the
  user's decision" with a default that **keeps** the feature:
  - the palm shape (45 degrees, nominal 30 mm slope),
  - the low flat upright thumb faces and their place,
  - the 10 mm crimp ledge,
  - the 5 mm crimp-to-palm height difference,
  - the four independent reach settings around a fixed start centre,
  - no metal hardware and no fasteners.

## Strength targets

Service load 1000 N per hold; proof 2000 N without yield (project brief). PETG, low-end printed values: about
34 MPa in-plane and 18 MPa across layers. **Target for v19: every load-carrying section at 1000 N at or under
half its strength: 17 MPa in-plane, 9 MPa across layers.** Where a design cannot reach that, say by how much it
misses.

## Areas

- `frame_seam`: the two frame halves as printed pieces: seam teeth, sockets and bosses, what holds the halves
  together in use, their fit, assembling and taking them apart by hand, the sled park position the opening
  depends on, frame printing (warping, brim ears, bottom edges, bed fit).
- `sled_grips`: the sled and both grips: grip lock (teeth, notches, rib, tail hook, rails), grip body and crimp
  root, sled section, the sled running in the channel including the guide lips and sled flange, grip and sled
  print orientation.
- `hands_table`: palm ramp, crimp bar, thumb rests, pinch points, edges under the skin, behaviour on a table,
  thumb wing strength.
- `docs_checks`: documentation, stale files, `build.py` checks and their honesty, mesh hygiene.

## Tools

Python 3.14 with manifold3d, trimesh and numpy (`python`). Bambu Studio command line at
`C:\Program Files\Bambu Studio\bambu-studio.exe` (see the `v17\bambu\` scripts for command lines that work).
PowerShell 7 is the shell. Write every script as a file in your scratch folder and run it by path; do not pass
Windows paths inside inline code strings.

### Running a copy of the v18 build (measured once by the orchestrator, exit 0)

`build.py` writes into the **parent** of the folder it sits in (`ROOT = Path(__file__).resolve().parents[1]`):
`assembly\`, `print\`, `model.json`, `checks.json`. It needs `cadlib.py` and `threads.py` beside it. So:

```powershell
$w = "v19\review\panel\work\<your label>"          # relative to the worktree root
New-Item -ItemType Directory -Force "$w\cad" | Out-Null
Copy-Item "C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\cad\build.py","C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\cad\cadlib.py","C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\cad\threads.py" "$w\cad\"
python "$w\cad\build.py" *> "$w\cad\_run.log"       # exit 0; writes $w\assembly, $w\print, $w\model.json, $w\checks.json
```

It finishes in well under two minutes. Edit only your copy. An untouched reference build is at
`v19\review\panel\work\_probe\` (read only; its meshes are identical to v18's). The scratch folders are not
committed, so anything the builder must be able to rerun goes in your output file as text (the script, or the
exact edit to `build.py`).

## Checks rule (hard)

Run the least that shows a result, once. Each measurement once; no reruns of something that already gave an
answer, no whole suites, no planted faults, no tests written to prove other tests. When something breaks, test
that thing thoroughly. Say in one line what you did not check. Never call unchecked work verified.
(The panel's verifiers, judges and critic are the task itself; the rule limits how much each of them runs.)

## Writing

Plain, exact prose. Millimetres, degrees, newtons, megapascals. Name `build.py` parameters by their name in the
file, and typed numbers as `build.py:<line>`. A number you calculated by hand is labelled "calculated"; a number
you measured on a mesh is labelled "measured" with the script that made it.
