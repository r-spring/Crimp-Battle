# Task: mechanics and assembly review of Crimp Battle v18

You are one of four independent reviewers. Your angle: **how the parts fit, move, lock and come apart.**
Do not change the design; report. A builder card will fix what you find.

Cover, measuring on v18's exported meshes (not just its own checks.json, which a previous review found can
agree with the model while the model is wrong):

1. **The seam between the two frame halves.** How they mate (seam teeth, bosses, fits), what stops them
   separating in each direction, and the full **disassembly path**: from assembled and in use, step by step,
   until the two halves are apart. Sweep the moving half along that path in small steps and report the worst
   overlap. Is any step impossible, ambiguous or likely to jam with PETG print tolerances? Can the halves come
   apart during play (lift, twist, a player pushing down on one palm ramp, the device dragged across a table)?
   Is the 0.2 mm per face fit and 0.3 mm seam slack sensible?
2. **Assembly path** of all five parts as `v18\model.json` `assembly_order` describes it, including parking
   the sled and dropping the grips in through the open palm end. Check it on the meshes.
3. **Sled in its channel**: running clearance, guide lips, stops, whether it can rack or jam, whether the
   backup stops and park position work.
4. **Grip lock** (tail hook, two teeth, notched rib) at all four settings for both players: engagement,
   accidental release, rocking.
5. **Load paths at the stops**: where the force goes when a grip face hits the palm wall at full squeeze, and
   whether that load opens the seam.
6. **Docs against geometry**: `model.json` (`status`, `print_notes`, `fastening`, seam tooth sizes) and
   `DESIGN_DECISIONS.md` disagree in places, and stale v16/v17 STLs sit in `print\` and `assembly\`. List every
   mismatch.
7. Anything else you find wrong from top to bottom.

Write `v19/review/mechanics.md` in your worktree; scripts in `v19/review/mechanics/`. Prefix `M-`.
