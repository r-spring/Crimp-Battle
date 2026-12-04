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

## Findings format

Write one Markdown file (path given in your task). Start with a five-line summary: how many findings by
severity and the three that matter most. Then one section per finding:

- **ID** with your prefix and a number (for example `M-03`), and a short title.
- **Severity**: critical (it will fail to print, fail to assemble, fail to come apart, or break in use),
  major (it will print or work badly, or needs a test print to find out), minor (cosmetic, stale docs, nice
  to have).
- **Where**: part, feature, and `build.py` line or file path.
- **Evidence**: what you measured on v18's exported meshes or read in its code, with numbers. A finding
  without evidence is a question; label it so.
- **Effect on a PETG prototype**: what happens on the printer or in the hand.
- **Fix**: a concrete change with numbers (clearance, angle, thickness, orientation), and what it costs.

End with a short "checked and fine" list so the builder knows what you looked at and cleared. Put any scripts
you wrote next to your file (in the folder named in your task) so the builder can rerun a measurement.

Your final reply: the path of your file, the counts by severity, and the top three findings in one line
each.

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

