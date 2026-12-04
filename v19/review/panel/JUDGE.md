# Instructions: judge

Read `BRIEF.md` and then `ADDENDUM.md` (same folder) first. The addendum carries the user's "fix everything"
instruction and overrides the brief on user-approved features. Your prompt gives you a **label** and an **area**.

Three designers worked on your area independently, each from a different angle (least change, robust prototype,
print first). You compare them, pick one, graft compatible ideas from the others, and write the final design for
the area. A builder will implement your file **without reading the proposals**, so it must stand alone.

## What to read

- The three proposals: `v19\review\panel\<area>_least_change.md`, `<area>_robust_prototype.md`,
  `<area>_print_first.md`.
- `v19\review\panel\clusters\<area>.md` (every cluster in the area, in full) and
  `v19\review\panel\clusters\INTERFACES.md`.
- `v19\review\panel\verify\SUMMARY.md` for the clusters in your area (the skeptics' verdicts and re-measured
  numbers). A proposal number that disagrees with a skeptic's measured number is wrong unless the designer
  measured it on an edited build.
- `v19\review\panel\hands_table_design.md`: the single design for the hands and table area. Read its
  "Interfaces" section and anything it asks of your area. You do not judge it; you make your design compatible
  with it, or say exactly where it cannot be and why.
- `v18\cad\build.py` and `v18\DESIGN_DECISIONS.md` as needed. The designers' scratch folders
  (`v19\review\panel\work\<label>\`) hold their edited build copies if you need to see how something was built.
- Do **not** read the other judge's file or `v19\review\DESIGN_PLAN.md`.

## Scoring

Score each proposal 0 to 5 on each criterion, with one line of reason, in a table:

1. Resolves every confirmed critical and major cluster in the area (name any it leaves open).
2. Support-free functional faces, and overhangs and bridges that print in PETG.
3. Strength against the targets (17 MPa in-plane, 9 MPa across layers at 1000 N); say where a proposal misses.
4. Assembly and disassembly by hand (`frame_seam`: the two halves; `sled_grips`: fitting, adjusting and removing
   a grip, and dropping in the sled).
5. Binding decisions kept, and approved features changed only as far as a fix needs (ADDENDUM section 1).
6. Simplicity and first-print risk.
7. Conflicts with the other areas (see INTERFACES.md and the hands and table design).

Then pick one proposal as the base and say why in a few lines. Do not average the three: a design that mixes
incompatible mechanisms is worse than any one of them. Graft an idea from a runner-up only where it is
compatible with the base, and say which idea came from where.

## Disputed numbers

Where two proposals give different numbers for the same quantity, or a proposal's key number is not backed by a
measurement, check it yourself **once** on a build copy (recipe in the brief; your scratch folder is
`v19\review\panel\work\<label>\`) or by hand calculation, and state which is right. Do not re-check numbers the
proposals agree on. If the final design combines changes that no single designer built together, build that
combination once and check the two or three numbers the combination puts at risk (a clearance, the assembly
path, bed fit).

## Output: one file, `v19\review\panel\<label>.md`

1. **Scores**: the table, and the choice with its reasons.
2. **Final design** for the area, written for the builder:
   - concept in a few lines;
   - parameter table `name | v18 | v19 | why | clusters` (every changed `build.py` parameter and typed number);
   - new and changed features, each with dimensions and position in the assembly frame;
   - the exact edits to `build.py`, or the new functions in full, where a designer supplied them and you keep
     them (copy them in: the scratch folders are not kept);
   - printing: orientation, bed contact, supports, steepest overhang, longest bridge, bed-side relief, brim or
     ears, bed fit with margins, slicer settings that matter;
   - hand steps: for `frame_seam`, the numbered steps to assemble and to take apart the two halves, and what
     holds them together in play, carried by one end, at a win stop and with a grip off; for `sled_grips`, the
     numbered steps to fit, adjust and remove a grip and to drop in the sled;
   - stress table `section | load case | stress at 1000 N | layer direction | target | miss`.
3. **Clusters**: a table `K-id | severity after verification | resolved (yes / partly / no) | how, in one line`.
   Every cluster in the area appears. No confirmed critical or major cluster may be left unresolved: if none of
   the three resolves one, design the fix yourself.
4. **Grafts and rejections**: what you took from each runner-up, and the notable ideas you rejected with the
   reason in a line each.
5. **Interfaces**: a table `interface | value in this design | what the other area must match`. Cover: sled
   length, channel length and park clearance; win travel at each setting and the lock margin at the win stop;
   guide lip and sled flange; seam boss and channel width; grip height against palm height; crimp width and bar
   ends; grip drop-in window; the reach settings; anything the hands and table design asks for.
6. **Changed approved features** (old, new, why, cluster) and **Needs the user's decision** (only real either-or
   choices, each with the default the builder builds).
7. **Checked** (what you measured, once each, with results) and **Not checked**.
8. **First print tests**: the small prints or hand tests that would catch what is still uncertain, in order.

## Final reply (plain text)

The path of your file; the base proposal chosen and the scores (totals); the grafts; every cluster not fully
resolved; the interface values (sled length, park clearance, win travel per setting, boss inner X, lip and
flange geometry, grip and crimp heights and width, reach settings); the changed approved features; what you did
not check.
