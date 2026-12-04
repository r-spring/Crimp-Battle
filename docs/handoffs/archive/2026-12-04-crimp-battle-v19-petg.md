# Handoff: Crimp Battle v19, v18 made ready to print in PETG

**Archived 4 December 2026 by Entomatical: card 347276 (Crimp Battle v19 PETG Prototype), started from this handoff, is Done.**

2026-12-04 00:33, America/Vancouver · written by root card b07ac0 ("Entomatical Orchestrator Run Guidelines") · branch `task/b07ac0` at `58ef268`, base `main` `88139d3` · status: partial

## Goal
`v19/` is on `origin/main`: v18 with every confirmed review problem fixed, printable in PETG as two frame halves (each within 256 mm, 5 mm bed margin) plus drop-in sled and two grips, sliced in Bambu Studio, halves shown to assemble and separate, because the user wants a PETG prototype.

## State
Done and verified:
- Seven reviews of v18, 103 findings, in `v19/review/` on `task/b07ac0`: `mechanics.md` (M-, 19), `petg_print.md` (P-, 13), `independent_grok.md` (G-, 11), `strength_petg.md` (S-, 12), `ergonomics_safety.md` (E-, 16), `cad_integrity.md` (C-, 18), `as_printed_fit.md` (F-, 14). Evidence: commits `3bdfb12`, `3418fef`, `e15d6a1`, `85f7dbe`, `75850b6`.
- On `task/aa267a` (head `53cd537`): 60 clusters, each of the 103 IDs placed once, 6 critical, 26 major, 28 minor before verification (`v19/review/clusters.json`, `v19/review/panel/clusters/`, commit `a0b28b3`). Skeptic reports for 13 of 14 legs, each ending in verdicts: `v19/review/panel/verify/verify_{C1..C6,M1,M2,M4..M8}.md` (`a29bfff`). One design of seven: `v19/review/panel/frame_seam_least_change.md` (`a29bfff`).
- Builder and slicer briefs on `task/b07ac0`: `orchestration/prompts/full_build.md` with `rule_build.json`, `full_slice.md` with `rule_slice.json`.
- Card bfcb4b "v18 PETG Strength Review" is cancelled (launch refused) and sits in the review column: leave it. Card 9c7a72 did that review.

Done but unverified:
- `v19/review/CONSOLIDATED.md` (`a0b28b3`) predates verification: "Verification pending", PENDING rows.
- `v19/review/panel/ADDENDUM.md` (applies "fix everything") and `v19/review/panel/verify/SUMMARY.md` (`53cd537`): not yet read by the root.
- Scratch from the lost legs in the gitignored `v19/review/panel/work/` and in `verify/verify_C7.py`.

Not started:
- Skeptic C7 (thumb, palm, reach); designers frame_seam robust prototype, frame_seam print first, sled_grips least change, sled_grips robust prototype, sled_grips print first, hands_table; both judges; final `CONSOLIDATED.md`; `DESIGN_PLAN.md`; critic. An Opus rerun was stopped at 00:24 with no output.
- Building v19, slicer acceptance, delivery.

## Next steps
1. Re-check State. If you are not card b07ac0, run `node C:/Users/rober/.entomatical/board.js claim-tree b07ac0 --reason "resume from handoff"` and merge `task/b07ac0` into your branch. Run `board.js list --mine`, `board.js show aa267a` (worktree, account) and `git -C <worktree> log --oneline -1` (expect `53cd537`). Read `C:/Users/rober/.entomatical/usage/*.json` (`main.json` is bottobot; Fable free = 100 minus the Fable `pct`). If aa267a shows running, run `board.js stop aa267a`. Done when all match State.
2. Waits on Q1. If saltandsauna has under 25 Fable free, after robertacspring's reset run `board.js switch aa267a --account <robertacspring label, from board.js accounts>`. Run `board.js send aa267a --text-file <note>`. The note: start fresh on C7 and the six missing designers in one foreground message on model `opus`, max effort; then both judges on `fable`, max; regenerate CONSOLIDATED.md; write DESIGN_PLAN.md; the critic on `opus`; commit per step; keep the turn open until done. Done when CONSOLIDATED.md has no PENDING rows and DESIGN_PLAN.md, with "Changed approved features" and "Critic pass", is committed after `53cd537`.
3. Run `board.js wait --ids aa267a`. Check that each of the 103 IDs maps to one cluster, frame_seam and sled_grips each have a judged design, and there is one reconciled parameter table. Send gaps back. Then run `board.js integrate aa267a`. Done when integrated.
4. Waits on Q1. With `<P>` = `<your worktree>/orchestration/prompts`, run `board.js add --title "v19 Build" --prompt-file <P>/full_build.md --rule-file <P>/rule_build.json --account <label> --model fable --effort max`. Done when check `v19-build` passes and `v19/FINDINGS_RESOLUTION.md` has one row per finding. Then integrate.
5. Waits on Q1. Same with `full_slice.md` and `rule_slice.json`. Done when `v19/VERIFICATION.md` gives each plate's time, grams and margins, support-free mating faces and a zero-overlap separation sweep. Then integrate.
6. Waits on Q2. Remove the email addresses, then run `board.js finish self`. Done when `v19/` is on `origin/main` and `git log -p origin/main` shows no email address.

## Constraints
- User, 2026-12-03: the two pieces are the two frame halves. Sled and both grips stay drop-in parts; the four reach settings stay. Each half fits 256 mm in a PETG orientation, 5 mm from the bed edges. Assume a Bambu A1/P1S/X1C, 0.4 mm nozzle, Generic PETG.
- User, 2026-12-04: "fix everything". Every confirmed problem gets a fix. A fix that changes an approved feature (palm shape, thumb faces, 10 mm crimp ledge, 5 mm height difference, crimp width) is built and listed under "Changed approved features". No metal hardware or fasteners.
- User, 2026-12-04 00:24: paused. Start no card and wake none until he says to resume.
- `v18/` and older versions are read-only. Never run `v18/cad/build.py` in place.
- Main checkout: fast-forward only. Child cards: no push, foreground subagents, a commit per step.
- Read the usage files before any fan-out. No email address in committed files.

## Pointers
- Run record: `git show task/b07ac0:ORCHESTRATION.md` (cards, notes, account plan).
- Briefs: `task/b07ac0:orchestration/prompts/` (`common.md`, `task_panel.md`, `full_build.md`, `full_slice.md`, rule files).
- Panel: `task/aa267a:v19/review/panel/` (`BRIEF.md`, `DESIGNER.md`, `SKEPTIC_MEASURE.md`, `SKEPTIC_CONSEQUENCE.md`, `ADDENDUM.md`, `verify/SUMMARY.md`, `clusters/`, `tools/make_consolidated.py`).
- Worktree paths: `board.js show <card>`.
- Source design: `C:/Users/rober/Documents/3D Designs/Crimp Battle/v18/` (untracked, read-only).
- Check `v19-build` = `python v19/cad/build.py`, defined in `C:/Users/rober/Documents/3D Designs/Crimp Battle/workflows/checks.json`.
- Board facts: `C:/Users/rober/.claude/global-memory/reference_board_facts_for_orchestrators.md`.

## Open questions
- Q1: When to resume, and on which accounts? Suggested: when the user says so. Run the panel on saltandsauna, the builder on robertacspring after its Dec 4 13:00 reset, and the slicer on whichever has more Fable free. bottobot's Fable is spent until Dec 10 20:00.
- Q2: Old run-record commits hold email addresses: `task/b07ac0` from `ef44236` to `f37747b`, and `task/aa267a` (branched at `75850b6`). Rewrite the unpushed history after the last integration, or squash? Suggested: rewrite, because `finish self` does a plain merge.

## History
- A background Workflow in a headless card died when the card's turn ended (aa267a, 2026-12-03 20:09). Run subagents in the foreground.
- 21 Fable max agents in one batch used 84 points of bottobot's Fable week in 90 minutes. At the limit, five designers and one skeptic died without output (2026-12-04 00:15).
- `stop` with messages queued resumed the card on its spent account and consumed the messages. Stop, switch, then send.
- Antigravity refused the model id `claude-opus-5-5-high`. Use `--model claude-opus-5-5 --effort high`.
