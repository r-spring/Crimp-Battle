# Task: PETG printability review of Crimp Battle v18

You are one of four independent reviewers. Your angle: **how each part prints in PETG on a 256 mm Bambu Lab
printer.** Do not change the design; report. A builder card will fix what you find.

1. **Slice every v18 part** (the five in `v18\model.json` `parts`, from `v18\print\`) with the Bambu Studio
   command line, one part per plate where it is large, Generic PETG, 0.4 mm nozzle, 0.2 mm layers, a 256 x 256
   mm A1-class machine profile (and say whether the P1S/X1C profile changes anything, for example an excluded
   bed area). Adapt `v17\bambu\` scripts; work on copies in your worktree. Record each part's footprint,
   margin to the bed edge, slicer warnings, support volume and where supports land.
2. **Orientation**: is the printed orientation right for PETG for each part? Consider supports on mating or
   sliding faces, first-layer squish (elephant foot) on faces that must fit, bridges and overhangs (roofs of
   the dovetail lips, grip tail hooks, channel lips, thumb braces), small teeth that print as first layers.
3. **Warping and bed adhesion** of the two 234 x 139 mm frame halves in PETG: long thin walls, sharp corners,
   large flat underside. Is a brim, mouse ears, corner radii or a chamfer needed?
4. **Fit clearances for PETG**: list every mating or sliding interface (seam teeth, sled in channel, grip on
   sled rails, grip teeth in rib notches, grip face on palm wall) with its designed clearance, and say what
   PETG on a Bambu 0.4 mm nozzle needs. PETG tends to print slightly oversize and to stick to itself.
5. **Thin features and minimum wall**: anything under two perimeters wide, tiny teeth, sharp tips that will
   string or blob.
6. **Print time and material** per part from the slicer.

Keep the slicer outputs that support your findings (logs, plate JSON, a few layer preview images if you can
make them) in `v19/review/slice_v18/`. Write `v19/review/petg_print.md` in your worktree. Prefix `P-`.
