# Task: slicer acceptance of Crimp Battle v19 in PETG

v19 is built and committed in your worktree: `v19/DESIGN_DECISIONS.md`, `v19/FINDINGS_RESOLUTION.md`,
`v19/model.json`, `v19/print/*.stl`, `v19/assembly/*.stl`, `v19/cad/build.py`. Do not change the design. If
you find a defect, stop and report it with evidence; the root card will send it back to the builder.

1. **Bambu Studio project** `v19/bambu/crimp_battle_v19_petg.3mf`: plate 1 = frame half A alone, plate 2 =
   frame half B alone, plate 3 = sled and both grips. Each in its print orientation from `model.json`, on a
   256 x 256 mm A1-class machine, 0.4 mm nozzle, Generic PETG, the per-part settings in
   `v19/DESIGN_DECISIONS.md` (walls, infill, layer height, brim). Adapt `v17\bambu\build_bambu_package.py`
   from `C:\Users\rober\Documents\3D Designs\Crimp Battle\v17\bambu\` (copy, never edit in place).
2. **Slice all three plates** with the Bambu Studio command line. Keep logs. Record per plate: footprint,
   margin to each bed edge, warnings, print time, grams, support volume and where supports land. The mating
   faces of the seam, the channel and its lips, the grip rails, rib notches and grip teeth must be
   support-free; show it with the support check from `v17\bambu\check_slice_supports.py` or equivalent.
3. **Layer previews**: render images from the sliced G-code that show each frame half's placement on the
   bed and its layers at the seam features, the channel lips and the palm ramp (for example by plotting
   extrusion moves of selected layers from the G-code with matplotlib). Save them in `v19/bambu/preview/`.
4. **Separation**: on the exported meshes, follow the disassembly path in `v19/model.json` and sweep the
   moving frame half along it in small steps; report the worst overlap. One run.
5. Write `v19/VERIFICATION.md`: what was checked, the numbers, the images, and one line on what was not
   checked (for example, no physical print). Write `v19/bambu/PRINT_README.txt` for the user: which plate,
   which filament settings, brim, expected time, and how to assemble and take apart.

Final reply: the 3MF path, per plate time, grams, margin and warnings, the support check result, the
separation sweep's worst overlap, and any defect found.
