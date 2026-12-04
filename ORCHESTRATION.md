# Crimp Battle v19: v18 made ready for PETG prototyping

Root card b07ac0 ("Entomatical Orchestrator Run Guidelines"). Started 2026-12-03.

## Decision recorded

User, 2026-12-03 (asked once at the start): the "two pieces" are the two frame halves. The sled and the
two grips stay separate small parts that drop in, and the four reach settings stay. Each frame half must
fit 256 x 256 x 256 mm in an orientation suited to PETG. Printer model unknown: design for a Bambu Lab
256 mm class machine (A1 / P1S / X1C), 0.4 mm nozzle, Generic PETG.

User, 2026-12-04 00:10: "fix everything". Read as: every confirmed problem gets a fix, none waits on him; a fix
that changes an approved feature (palm shape, thumb faces, crimp ledge, height difference, crimp width) is built,
changing the feature only as far as the fix needs, and is listed under "Changed approved features". Still binding:
two frame halves, sled and two grips as drop-in parts, four reach settings, 256 mm with 5 mm margin, no metal
hardware or fasteners. Passed to aa267a and written into the builder's brief.

Source v18 lives untracked in the main folder (`v18\`); it is read only. All new work goes in `v19\`,
committed on this branch. Nothing in the main folder outside git is changed.

## Steps

1. Mechanics and assembly review of v18: seam joint, how the halves mate and come apart, sled, grips, all 16 settings, stale docs. Owner: Claude Fable max (saltandsauna account). Card: TBD. After: none. Files: `v19/review/mechanics.md`, `v19/review/mechanics/`. Evidence: numbered findings with measurements on v18's exported meshes.
2. PETG printability review of v18: slice every v18 part in Bambu Studio with Generic PETG on a 256 mm plate; orientation, supports, overhangs, warping, fit clearances, first-layer effects on mating faces. Owner: Claude Fable max (robertacspring account). Card: TBD. After: none. Files: `v19/review/petg_print.md`, `v19/review/slice_v18/`. Evidence: slicer runs and support or overhang measurements per part.
3. Independent top-to-bottom review of v18, no other findings shown. Owner: Grok (Grok · ~/.grok). Card: TBD. After: none. Files: `v19/review/independent_grok.md`. Evidence: numbered findings with file and line or measurement.
4. PETG strength and load-path review of v18: layer orientation against each load, seam teeth, grip teeth and hook, sled section, creep. Owner: Antigravity, Claude Opus 5.5 high. Card: TBD. After: none. Files: `v19/review/strength_petg.md`. Evidence: numbered findings with section numbers.
4a. Consolidate, verify and design: merge the seven reviews (steps 1 to 4 plus the three in-session lenses) into clusters, verify the single-source or disputed serious ones with two skeptics each, run a three-designer panel and a judge for `frame_seam` and `sled_grips`, write `v19/review/CONSOLIDATED.md` and `v19/review/DESIGN_PLAN.md`, critic pass. Owner: Claude Fable max on the bottobot account (fresh weekly allowance; robertacspring's Fable allowance reached 74% after the lens reviewers, so the panel moved off this session). Card: TBD. After: 1, 2, 3, 4. Files: `v19/review/CONSOLIDATED.md`, `v19/review/DESIGN_PLAN.md`, `v19/review/panel/`. Evidence: the two files, the critic pass section.
5. Build v19: copy v18, triage every finding from the seven reviews following the design plan, fix the accepted ones, regenerate meshes, checks, docs and viewer. Owner: Claude Fable max (saltandsauna account). Card: TBD. After: 4a. Files: `v19/**` except `v19/review/` and `v19/bambu/`. Evidence: `python v19/cad/build.py` exits 0 with every check true (named check `v19-build`); `v19/FINDINGS_RESOLUTION.md` maps each finding to its change with before and after numbers.
6. Slicer acceptance of v19: each frame half alone on a 256 mm plate, sled and grips on their own plate, Generic PETG, sliced in Bambu Studio; layer previews; support-free mating faces; separation path on exported meshes. Owner: Claude Fable max (robertacspring account). Card: TBD. After: 5. Files: `v19/bambu/`, `v19/VERIFICATION.md`. Evidence: slice logs without errors, plate placement and layer preview images, separation sweep with zero overlap.
7. Root review, integrate each child, fix-up rounds if step 6 finds a defect, deliver `v19\` to the main folder. Owner: root b07ac0.

## Cards

| Step | Card | Title | Outcome |
|---|---|---|---|
| 1 | a18e41 | v18 Mechanics and Assembly Review | Done, integrated at 3bdfb12: 19 findings (1 critical: sled is the only vertical seam lock and lets go at the 90 mm win stop) |
| 2 | 74f3f5 | v18 PETG Printability Review | Done, integrated at 3418fef: 13 findings (2 critical: seam teeth 0.10 mm real clearance so the halves will not drop together; grip teeth print in mid-air). All five parts sliced on A1 and P1S profiles; frames fit with 11 mm per side |
| 3 | 705b93 | v18 Independent Review (Grok) | Done, integrated at e15d6a1: 11 findings (3 critical: floating grip teeth, flat 5.1 mm guide lips, seam bosses pinch the sled) |
| 4 | bfcb4b | v18 PETG Strength Review | cancelled: launch refused, model id `claude-opus-5-5-high` not advertised |
| 4a | aa267a | v19 Findings and Design Panel | stopped 2026-12-04 00:24 at the user's request, partial: consolidation (a0b28b3), 13 of 14 skeptic reports and 1 of 7 designs (a29bfff), fix-everything addendum (53cd537); now on the saltandsauna account |
| 4 | 9c7a72 | v18 PETG Strength Review | Done, integrated at 85f7dbe: 12 findings (3 critical, all in the grip lock: tooth roots bend across layers, lock lets go at about 270 to 525 N; sled notch lands; tail hook on layers 1 to 3) |

## In-session workflows (native subagents, not board cards)

- wf_d5ac268c-8ea "crimp-v18-extra-review-lenses": three more blind reviewers (Fable max) on lenses the cards do not
  cover: ergonomics and hand safety (`v19/review/ergonomics_safety.md`, E-), CAD and check integrity
  (`v19/review/cad_integrity.md`, C-), as-printed PETG fit simulation (`v19/review/as_printed_fit.md`, F-). Root commits
  their files. Ultracode was switched on mid-run; the user's original brief asked for as many subagents as possible.
  Finished 2026-12-03 19:54 after 92 minutes, 3 agents, about 795k subagent tokens; committed at 75850b6.
  E-: 16 findings (1 critical: the pocket between crimp and palm wall closes to zero, a crush point; 9 major).
  C-: 18 findings (1 critical: `printable: true` is a constant; 7 major, mostly checks that cannot see clearance).
  F-: 14 findings (3 critical as printed: seam teeth become a press fit, bosses pinch the sled, grip teeth in mid-air).
  Cost note: these three took robertacspring's Fable allowance from 47 % to 74 %, so the consolidation and design
  panel runs as card aa267a on bottobot (reset to 0 % at 20:00).

## Notes

- Run limits requested: 4 open, 30 total, depth 2.
- 2026-12-03 20:35: card aa267a's first attempt produced nothing. It started its panel as a background Workflow and
  ended its turn at 20:09; the headless session exited at 20:19 and took the workflow with it; the board moved the
  card to Review at 20:34. Woken with a message to rerun every leg in the foreground with the Agent tool and not to
  end its turn until the plan is committed.
- Checks: one named check, `v19-build`. Reviews are judged by the root, not by checks.
- 2026-12-03 22:52: aa267a's consolidation finished: 60 clusters, all 103 finding IDs placed once (6 critical,
  26 major, 28 minor before verification), committed at a0b28b3. It then ran 14 skeptics and 6 designers in one
  foreground batch.
- 2026-12-04 00:05: that batch took bottobot's Fable week from 12 % (22:31) to 96 % (00:01). Sent aa267a a note:
  commit everything at once, run the remaining legs on Opus, and stop cleanly if a call fails on the limit.
  Account plan from here: if aa267a stops, `board.js switch aa267a --account <robertacspring label>` (its 25 %
  Fable left resets at 13:00 anyway); builder on the saltandsauna account (Fable 50 % used, resets Dec 5 04:00);
  slicer on robertacspring after its 13:00 reset. Builder and slicer briefs now put drafting subagents on Opus.
- 2026-12-04 00:15: aa267a hit the limit ("You've hit your Fable limit · resets Dec 10, 8pm"). Five designers
  (frame_seam robust prototype and print first, all three sled_grips) and skeptic C7 died with no output; kept:
  13 skeptic files and frame_seam_least_change.md. `stop` let the queued messages resume it on bottobot, which
  failed again at once and consumed the messages; a second `stop`, then `switch aa267a --account
  <saltandsauna label>`, resumed it with "Continue." at 00:18. It picked up the notes from its history and
  began committing. Plan for it: rerun the lost legs and the hands_table designer on Opus max, judges on Fable
  max, critic on Opus max. Lesson: `switch` refuses a card whose session is still live ("busy: stop it first"),
  and a `stop` with messages queued resumes the card on the same account.
- 2026-12-04 00:24: the user asked for a handoff document and for everything in the background to stop. Stopped
  aa267a (`board.js stop`) about five minutes into its Opus rerun of the six designers and skeptic C7; none had
  written output, so that rerun is lost. Its session wrote nothing after 00:24:13, though `list` still showed it
  running at 00:26. Stopped the root's Monitor and waits. Handoff:
  `docs/handoffs/2026-12-04-crimp-battle-v19-petg.md` in the main checkout.
- Before `finish self` pushes: every commit on this branch up to f37747b carries three email addresses in its
  version of this file (scrubbed in the commit after f37747b). Rewrite them out of the unpushed history first.
