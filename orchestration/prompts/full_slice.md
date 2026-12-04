# Task: slicer acceptance of Crimp Battle v19 in PETG

v19 is built and committed in your worktree: `v19/DESIGN_DECISIONS.md`, `v19/FINDINGS_RESOLUTION.md`,
`v19/model.json`, `v19/print/*.stl`, `v19/assembly/*.stl`, `v19/cad/build.py`. Do not change the design. If
you find a defect, stop and report it with evidence; the root card will send it back to the builder.

1. **Bambu Studio project** `v19/bambu/crimp_battle_v19_petg.3mf`: plate 1 = frame half A alone, plate 2 =
   frame half B alone, plate 3 = sled and both grips, plate 4 = any `v19/print/test_*.stl` test prints. Each in its print orientation from `model.json`, on a
   256 x 256 mm A1-class machine, 0.4 mm nozzle, Generic PETG, the per-part settings in
   `v19/DESIGN_DECISIONS.md` (walls, infill, layer height, brim). Adapt `v17\bambu\build_bambu_package.py`
   from `C:\Users\rober\Documents\3D Designs\Crimp Battle\v17\bambu\` (copy, never edit in place).
   Start from the tools the v18 PETG reviewer already made work, in your worktree: `v19/review/slice_v18/slice_v18.py`
   (slices one part per plate on A1 and P1S profiles), `v19/review/slice_v18/preview_layers.py` (layer pictures
   from G-code) and `v19/review/measure_v18.py` (overhangs, thin features, bed fit, clearances). Two gotchas it
   recorded: the Bambu Studio command line prints nothing and sometimes hangs on exit after writing its output
   (stop waiting about 20 s after `result.json` appears), and the machine's start G-code lives in separate template
   files that must be merged into the flattened profile (v17's script missed this).
2. **Slice all three plates** with the Bambu Studio command line. Keep logs. Record per plate: footprint,
   margin to each bed edge, warnings, print time, grams, support volume and where supports land. The mating
   faces of the seam, the channel and its lips, the grip rails, rib notches and grip teeth must be
   support-free; show it with the support check from `v17\bambu\check_slice_supports.py` or equivalent.
3. **Layer previews**: render images from the sliced G-code that show each frame half's placement on the
   bed and its layers at the seam features, the channel lips and the palm ramp (for example by plotting
   extrusion moves of selected layers from the G-code with matplotlib). Save them in `v19/bambu/preview/`.
4. **Before and after**: for each feature the review found printing badly in v18 (seam teeth and sockets, channel
   guide lips, grip teeth or whatever replaced them, tail hook lips, rail flanks, bottom edges of the thumb walls),
   make the v19 layer picture that matches the v18 picture in `v19/review/slice_v18/previews/` (same feature,
   comparable height) and put the pairs side by side in `v19/bambu/preview/before_after/`, with one line each
   in `VERIFICATION.md` saying what changed. Also run the as-printed fit check from
   `v19/review/as_printed_fit/` (nominal and worst runs) on the v19 meshes, once, and report the clearance per
   interface against v18's.
5. **Separation**: on the exported meshes, follow the disassembly path in `v19/model.json` and sweep the
   moving frame half along it in small steps; report the worst overlap. One run.
6. Write `v19/VERIFICATION.md`: what was checked, the numbers, the images, and one line on what was not
   checked (for example, no physical print). Write `v19/bambu/PRINT_README.txt` for the user: which plate,
   which filament settings, brim, expected time, and how to assemble and take apart.

**Working method.** The user asked for as much effort and as many subagents as possible. Steps 4 (as-printed
fit) and 5 (separation sweep) do not depend on the slicer and can run as subagents beside your own slicing;
give them model `opus` at max effort through the Agent tool's model parameter (the Fable allowance is short).
Run subagents in the foreground with the Agent tool (several Agent calls in one message run in parallel). Do not
use background agents or background workflows, and do not end your turn until your work is committed: this card
runs headless, and background work dies when the turn ends. Commit after each numbered step.

Final reply: the 3MF path, per plate time, grams, margin and warnings, the support check result, the
separation sweep's worst overlap, and any defect found.

## Shared context (read first)

**The device.** Crimp Battle is a two-player finger-strength tug of war. A frame carries a palm ramp and two
thumb rests at each end. A sled slides along a captured channel in the frame, and a crimp grip sits at each
end of the sled. Each player puts a palm on their end of the frame, hooks four fingers over their crimp and
squeezes; the sled moves toward the stronger hand. Axes: X across, Y along the pull (player A at -Y, B at
+Y), Z up, millimetres. The frame is split at a seam at Y = 0.

**The design under review is v18**, at
`C:\Users\rober\Documents\3D Designs\Crimp Battle\v18\` (absolute path; it is outside git, so it is not in your
worktree). It is read only. Start with `v18\DESIGN_DECISIONS.md`, then `v18\model.json`,
`v18\checks.json`, `v18\cad\build.py` (the whole model and its checks), `v18\cad\cadlib.py`,
`v18\structural_screen.py`. Exported meshes are in `v18\print\` (print orientation) and `v18\assembly\`
(assembled positions). Note: `v18\assembly\` and `v18\print\` also hold four stale STLs from v16/v17
(`centre_stitch_key_*`, `frame_key_retainer_*`) that are not part of v18.

`python build.py` regenerates everything in about 90 s, **writing into its own folder**. Never run it inside
v18. Copy `v18\cad\` (and anything else you need) into your worktree and run the copy.

Useful history: `v16\HAND_CLEARANCE.md`, `v16\INDEPENDENT_REVIEW.md`, `v16\VERIFICATION.md`,
`v17\DESIGN_DECISIONS.md`, `v17\bambu\` (Bambu Studio command-line packaging and slice support checks that
worked for v17), `HANDOFF-2026-09-15.md` (project history; section 3 explains why earlier versions were
rejected), `v04\research\` (ergonomic numbers). All under
`C:\Users\rober\Documents\3D Designs\Crimp Battle\`.

**What the user wants now** (2026-12-03): v18 made ready to prototype in PETG. The assembled design must come
apart into **two pieces: the two frame halves**. The sled and the two grips stay separate small parts that
drop in, and the four reach settings stay. Each frame half must fit, in an orientation suited to PETG, within a
**256 x 256 x 256 mm** Bambu Lab build volume. The exact printer is unknown: assume an A1 / P1S / X1C class
machine, 0.4 mm nozzle, Generic PETG, and leave margin from the bed edge. The pieces may print in separate
jobs. He asked for the whole design to be reviewed and its issues fixed, with particular attention to how
each piece prints in PETG and how the two halves fit together and come apart.

**Tools.** Python 3.14 with manifold3d, trimesh and numpy. Bambu Studio is at
`C:\Program Files\Bambu Studio\bambu-studio.exe` (see `v17\bambu\build_bambu_package.py` and
`check_slice_supports.py` for working command lines). PowerShell 7 is the shell.

**Checks rule (hard).** Run the least that shows a result, once. No reruns, no whole suites, no verifier or
reviewer subagents of your own, no planted faults. When something breaks, test that thing thoroughly. Say in
one line what you did not check. Never call unchecked work verified.

**Git.** Write only inside your own worktree. Commit your output on your branch (plain commit message, no
`Co-Authored-By` or "Generated with" lines, no email addresses in files). Never push.
