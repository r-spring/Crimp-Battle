# Documents and checks: the v19 design (clusters K-49 to K-60)

No panel was run for this area: none of these clusters changes a printed shape, the reviews agree on the
fixes, and the four in-doubt ones were confirmed by a measure skeptic (`verify/verify_M8`, `verify_M2`).
This file is the builder's specification for `v19/cad/build.py`, `checks.json`, `model.json` and the notes.

## The rule behind every item

v18 passed 22 of 22 checks with six critical defects in the model, because its checks compared typed
numbers with themselves. In v19 **every number in `checks.json`, `model.json` and the print notes is measured
from the STL files the build has just written**, and every check has a named minimum that the measured
value can miss. A number that cannot be measured is not printed.

## Build order (what `build.py` does, in order)

1. Take every dimension from the one parameter table `P` (K-56).
2. Clear `v19/assembly/` and `v19/print/`, then export the five parts (K-57).
3. Clean each mesh before export (K-59).
4. Load the written STLs again and measure them: clearances, contact areas, paths, lock, bed fit (K-50, K-51,
   K-52, K-54, K-55).
5. Write `checks.json` from those measurements; fail the build (exit code 1) if any row fails.
6. Write `model.json` and the print notes from the same measurements (K-49, K-53).
7. Run the independent verifier as the last step and keep its output (K-60).

## Checks

### C1. Clearance rows (K-50, K-51)

- Keep the 0.0 mm3 overlap rows as a screen for interference only. Name them so (`no_interference_*`).
- Add one **minimum-distance row per interface**, measured with `Manifold.min_gap` (manifold3d) between the
  two written meshes in the assembly pose, searched to at least the declared clearance plus 1 mm.
- Each row is `name | parts | pose | declared (parameter name and value) | measured | pass`, and passes when
  `measured >= declared - 0.02 mm`. Faces meant to touch (palm stop, seam contact pads) get a row that
  asserts contact: gap at most 0.02 mm and contact area at least a named minimum.
- The interfaces, each with its own row. The declared values are the ones in the parameter table of
  `DESIGN_PLAN.md`; none is typed into the check.
- Three clearances in the plan have no parameter of their own. The builder adds each to `P` as a derived
  value, computed from the parameters it follows from, and the row reads it from there: grip side to guide lip
  edge (1.27 mm), tooth tip to notch floor (0.75 mm), seam boss to sled flange (1.131 mm).

| interface | pose | cluster it guards |
|---|---|---|
| seam flanks, shoulders and tips (each face family its own row) | halves joined | K-01 |
| seam boss inner face to sled side | sled centred, and at each end of its side play | K-02 |
| parked sled to the seam plane | sled at its park stop in each half | K-04 |
| sled flange to guide lip, top and side | sled centred and at both win stops | K-13, K-23 |
| grip groove to sled rail, per side | each of the four settings, both grips | K-24 |
| grip tooth to notch, flank and floor | each setting, seated | K-11, K-12, K-22 |
| grip tooth to rib top while re-indexing | grip lifted to its measured stop, slid across all settings | K-55 |
| tail hook lip to rail, catch height | each setting | K-14, K-54 |
| grip to guide wall, palm wall and the other grip | every setting pair, sled at centre and at both win stops | K-35, K-40 |
| closed pocket between hold and palm wall | each setting at its win stop | K-35 |

### C2. No constants, no arithmetic compared with itself (K-51)

- Delete `clearances_mm` and every other typed result (v18 typed 0.5 / 0.42 / 0.61 against 0.131 / 0.210 /
  1.150 mm measured).
- Replace each v18 row as the CAD review's "Check by check" table lists (`v19/review/cad_integrity.md`), so
  that the value is read from a written STL.
- Thresholds are named minimums close to the expected value, in `P`, for example stop contact area at least
  300 mm2 against about 324 expected in v19. A threshold far below the measured value is a defect.
- A row can fail because its value is measured from a written STL and its minimum sits close to the expected
  value. That is the whole proof. No fault is planted to show a row failing: the owner's rule forbids planted
  faults and tests written to prove other tests. (An earlier draft asked for one planted fault per row family;
  removed after the critic pass.)

### C3. The lock, the paths and the seam (K-52)

- **Lock:** test the grip lock at each of the four settings with the sled at the centre **and at both win
  stops**, on the meshes, by lifting and by pulling the grip along the load direction: assert the measured
  tooth overlap area and the measured free lift against named minimums. (v18 tested only the centred sled:
  29.75 mm3 at the reach 90 win stop against 8,066.7 centred.)
- **Paths with grips on:** every frame opening and closing path is swept with the grips in the positions the
  instructions allow at that step. A path the instructions forbid is swept too, and the row asserts that it
  **is** blocked, so the instruction and the geometry cannot drift apart.
- **Seam:** measure the pull-apart slack, the vertical free lift and the undercut by bisection to 0.01 mm on
  the written meshes, and assert each in a band (minimum and maximum). Delete the bite formula.
- **Fifth seat (K-41):** sweep the grip past the last notch and assert that no seat exists beyond the
  intended four.

### C4. Tail hook measured (K-54)

- Measure from the exported grip and sled: lip length, root height, sideways overlap on the rail flank,
  projected catch area, and the catch lift by bisection to 0.01 mm. Assert each against a named minimum.
- Derive `hook_local_y0_mm` from `hold_tail_inner_y_mm` so the two cannot disagree. Report the lip length
  that is measured (v18: 11.0 mm against 12.0 reported).

### C5. Motion (K-55)

- Drop the tilted "continuous" sweeps.
- For a straight slide, sample the true pose every 0.25 mm and record the smallest distance `g` (between
  samples the distance cannot fall below `g` minus half a step). Assert `g` against that path's own threshold:
  the declared clearance of the tightest interface on the path, less 0.05 mm. That gives 0.30 mm where the
  loaded tooth face (0.35) is on the path, and 0.35 mm on the rail heads, the relieved seam faces and the sled
  bevel (0.40 each).
- A path that ends in contact by design (seam pads, palm stop, a seated grip) is asserted up to 0.5 mm before
  the contact; the contact itself is a C1 row.
- Certify the grip release at the **measured stop** of the lift, not at the minimum angle plus one degree.
- Any swept solid that stays must first pass a containment test: (pose minus sweep) volume under 0.01 mm3 at
  three poses.
- Test the grip swap path against the closed frame.

### C6. Print checks (from the frame and grip designs)

These guard the print defects, so they belong with the checks even though the shapes come from the other
areas:

- Every down-facing face on a functional feature is at least 45 degrees from the bed or a bridge no longer
  than the design's stated limit: scan the print meshes and list any face that is not (K-10, K-13).
- Every mating edge on the bed has its relief: section the print mesh at Z 0.1 and compare with Z 0.6
  (K-25).
- Bed fit per part: bounding box against 256 x 256 mm with 5 mm margins, and clear of the 18 x 28 mm front
  left zone for P1S and X1C.
- Thinnest wall on each functional feature against a named minimum (K-06).

## One source of truth (K-56)

- Each dimension appears once, in `P`. The geometry functions take every number from it.
- Delete the 44 parameters nothing reads.
- Run the AST scan from the CAD review (`check_audit_measurements.py`) as a build step: it fails the build on
  a new typed number inside a geometry function. Allowed literals: 0, 1, 2, 0.5 and tolerances named in `P`.
- The v19 area functions are pasted as their designers wrote them, typed detail numbers included
  (`DESIGN_PLAN.md` R19). While merging, the builder reads from `P` any number that already exists there or
  follows from one. The numbers left are written to a baseline file at the first v19 build
  (`v19/checks/typed_numbers_baseline.json`: function name, value, count). From then on the scan fails the
  build only on a typed number that is not on the baseline.

## Files and names (K-57, K-58, K-59, K-60)

- **K-57:** v19 starts with empty `assembly/` and `print/` folders. The build removes `*.stl` there before
  export and asserts that the STL names in each folder equal the part list in `model.json` (five parts). The
  eight stale v16 and v17 files in v18's folders stay where they are: v18 is read only.
- **K-58:** rename the check groups to what they test: `assembly_and_adjustment_paths`, `opposing_grips`,
  `tail_hook_checks`, `grip_swap_path`. Delete the dead branches, the bolt and key functions and
  `threads.py`.
- **K-59:** the tail recesses that made v18's needle triangles are deleted in v19 (K-28). Any remaining cut
  box stands 1 mm proud of the face it cuts, so no `+0.001` is needed. Before export, merge vertices closer
  than 0.0001 mm and collapse faces under 0.0001 mm tall; record the count of needle triangles left
  (`stl_integrity.py`).
- **K-60:** `verify_exported.py` is the last step of the build, fails the build if it fails, and its output
  is kept in `v19/checks/`. Extend it with the measurements in the CAD review's `stl_integrity.py`,
  `print_vs_assembly.py`, `assembly_clearances.py`, `thin_features.py` and `overhang_audit.py`.

## Instructions and notes

### K-49: assembly and opening

- The strings in `model.json` are written from the hand steps in `DESIGN_PLAN.md` section 8.3 (the one
  sequence for the whole device), not typed separately.
- Each step is backed by a path row in C3: the allowed order sweeps clear, and the forbidden shortcut
  (opening with a grip where the instructions say it must be off) is asserted blocked.
- The verified v18 facts the wording must respect unless the v19 seam changes them: the sled parks only with
  the parking-side grip off, and the half that holds the parked sled is the one lifted (lifting the empty
  half is blocked from 6.2 mm).

### K-53: every other text

- Regenerate all user-facing text from `P` and the measurements. Remove: snap latches, keys and screws,
  14 mm pitch teeth, "teeth printed as first layers", 10 mm settings, and the typed fit figures.
- The print notes state, from measurements: orientation of each part, supports (none), bed contact area,
  steepest overhang, longest bridge, bed margins, and the slicer settings the designs depend on.
- The adjustment text names the four settings as they are marked on the part (K-41).

## Clusters

| cluster | severity | handled by |
|---|---|---|
| K-49 | major | instructions written from the judged hand steps, backed by path rows (C3) |
| K-50 | major | minimum-distance rows per interface (C1) |
| K-51 | major | no typed results; values measured from the written STLs against named minimums close to the expected value (C2) |
| K-52 | major | lock at each win stop, paths with grips, seam by bisection (C3) |
| K-53 | minor | all text generated from parameters and measurements |
| K-54 | minor | hook measured from the meshes; one derived parameter (C4) |
| K-55 | minor | sampled straight slides with a distance bound; release certified at the stop (C5) |
| K-56 | minor | one parameter table; AST scan as a build step, against a recorded baseline |
| K-57 | minor | build writes into emptied folders and asserts the file list |
| K-58 | minor | renamed groups; dead code deleted |
| K-59 | minor | tail recesses gone; cut boxes proud; vertex merge before export |
| K-60 | minor | independent verifier is the last build step |

## Not checked

None of this is built: it is a specification. The costs quoted by the reviews (about a day for C2, half a
day for the parameter table) are their estimates.
