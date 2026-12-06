# Instructions: designer

Read `BRIEF.md` (same folder) first. Your prompt gives you a **label**, an **area** and a design **angle**. You
are one of several designers working independently. A judge will compare the proposals for your area, pick one,
graft ideas from the others, and write the final design a builder implements.

## What to read

- `v19\review\panel\clusters\<your area>.md`: every cluster (consolidated finding) in your area, in full: the
  claim with numbers, each reviewer's numbers, their disagreements, and each reviewer's proposed fix. This is
  your problem statement. Read all of it.
- `v19\review\panel\clusters\INTERFACES.md`: the couplings between areas.
- `v18\DESIGN_DECISIONS.md` and `v18\cad\build.py` (the whole model; about 630 lines), `cadlib.py` as needed.
- For a cluster in another area that your design touches, its file `v19\review\panel\clusters\<K-id>.md`.
- You do **not** need the seven review files; the cluster files carry their content. Open one only for a
  detail a cluster file lacks.
- **Do not read** any proposal, judge or skeptic file: nothing else under `v19\review\panel\` except this
  file, `BRIEF.md`, `clusters\` and your own scratch folder. The other designers must not influence you.

## Ground rules

- Keep the binding decisions and the user-approved features in the brief. If your design would change a
  user-approved feature, build the default that **keeps** it and list the change under "User decisions".
- Resolve every **critical** and **major** cluster in your area. Handle each minor one where it is cheap, or
  say why it is deferred.
- Clusters marked "In doubt" are being verified in parallel by skeptics; you will not see the result. Design
  for them as stated, and say for each what part of your design depends on it being true, so the judge can drop
  or shrink that change if the claim is refuted.
- The other areas are being designed at the same time. Assume they keep v18's dimensions at the interfaces
  unless you say otherwise in your interface table; ask for as little as you can from them.
- Strength targets (brief): at 1000 N every load-carrying section at or under 17 MPa in-plane, 9 MPa across
  layers. Where you cannot reach that, say by how much you miss.
- Printing (brief): Bambu A1 / P1S / X1C class, 0.4 mm nozzle, 0.2 mm layers, Generic PETG. No supports on
  functional faces. Overhangs 45 degrees from horizontal or steeper, or a bridge with both ends supported.
  Fits that survive over-extrusion (about +0.10 to +0.15 mm per face in XY) and elephant foot (a further +0.2
  to +0.3 mm on the first one or two layers). Heights on the 0.2 mm layer grid.
- Be concrete. Every change is a number at a place in the model. No "consider", no menu of options: choose.

## Checking (once each)

Make a build copy in your scratch folder (recipe in the brief), edit the copy, and check the numbers your
design depends on with quick manifold3d / trimesh measurements: the clearances you set, that parts still
assemble and come apart along your stated path (overlap volume along the path), bed fit, the sections behind
your stress numbers. Each check once. The v18 checks inside `build.py` may fail after your edits: that is
expected, you are not required to make them pass, and you should not spend time repairing them. A slicer run
is optional: at most one per changed part, only if your design depends on what the slicer does.

## Output: one file, `v19\review\panel\<label>.md` in the worktree

Focused. Do not restate the reviews or the clusters. Use these sections, in this order:

1. **Concept** (at most 10 lines): what changes in this area and what stays.
2. **Parameters**: a table `name | v18 | v19 | why | clusters`. Name parameters as in `build.py`
   (`seam_fit_mm`), and typed numbers as `build.py:<line>` with what the number is. Include every changed
   parameter.
3. **New and changed features**: each with dimensions and position (coordinates in the assembly frame, part
   name), enough for a builder to model it without asking.
4. **Clusters**: a table `K-id | severity | resolved (yes / partly / no / deferred) | how, in one line |
   depends on an in-doubt claim (which)`. Every cluster in your area appears.
5. **Printing**: for each part you change: orientation, what touches the bed, supports (where, and why none on
   functional faces), the steepest overhang and longest bridge, the bed-side mating edges and their relief,
   brim or ears, bed fit with margins (256 x 256, at least 5 mm to each edge, and the 18 x 28 mm front-left
   exclusion on P1S / X1C).
6. **Hand steps** (`frame_seam` only; other areas: the hand steps your design changes): the exact steps to
   assemble and to take apart the two halves, numbered, as a user would do them, and what holds the halves
   together between assembly and disassembly (in play, carried by one end, at a win stop, with a grip off).
7. **Stresses**: a table `section | load case | stress at 1000 N, MPa | in-plane or across layers (for the
   stated print orientation) | target (17 or 9) | miss` for every load-bearing feature you change or add. Show
   the formula and the section dimensions for each number.
8. **Interfaces**: a table `interface | what this design needs from the other area | what it changes for the
   other area`. Cover at least: sled length, channel length and park clearance; guide lip and sled flange;
   seam boss and channel width; grip height against palm height; grip drop-in window; win travel and the
   reach settings; anything else your design moves.
9. **Checked**: each number you checked on your build copy: what you built, what you measured, the result.
   Then the exact edits to `build.py` (old line, new line, or the new function in full) so the builder can
   reproduce them, since your scratch folder is not kept.
10. **Not checked**: what your proposal assumes without having measured it.
11. **User decisions**: each with the default the builder builds.
12. **Risks and first-print tests**: what could still go wrong on the first PETG print and the small test that
    finds out.

## Final reply (plain text)

The path of your file; five lines on the concept; the clusters you did not fully resolve; the numbers you
checked; what you did not check.
