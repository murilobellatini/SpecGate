---
name: spec
type: Skill
description: "Turn an idea into a validated spec in one go: PRD, mock for the owner to approve, acceptance criteria and test strategy. Use before building any feature or release, for any AI tool that reads AGENTS.md."
---
# spec: from idea to approved spec

The owner decides, the AI drafts. Nothing is built until the owner approves the mock and the acceptance criteria. Keep every artifact sparse: one leading paragraph, bullets only when needed.

**Without the kit:** skip the board, templates and checks. Write PRD, mock and criteria in one file or the chat, wait for the owner's go, then build directly after the go (there is no `build-spec` skill).

## Steps
0. **Backlog first.** The request must be a GitHub issue on the board in Specification (gate 0: the owner said yes in chat). If there is none, use skill `issue` and ask.
1. **Check what exists.** Search the repo and the market first. Say what you will reuse, naming the component for any screen: extend it, never add a second interface.
1b. **Clarify.** Ask at most 3 questions, only if the answer changes a criterion. With nobody to ask, write the assumption in the SPEC and go on.
2. **PRD (half a page).** Who benefits, the problem, the goal as a number, non-goals. Save as `specs/releases/PRD-vX.Y.Z.md` from `specs/TEMPLATE-PRD.md`.
3. **Mock before code.** Use the `mock` skill: sample output or report for a CLI/agent change, screenshots or one clickable HTML file for a complex flow. Put it in the SPEC, section Mock. Look at it yourself before sending (no overlap, no cut-off). Hard choices go through the `decide` skill.
3b. **Draw the flow.** Add a Mermaid `sequenceDiagram` to the SPEC (section Flow) in the standard colours: green new, yellow changed, grey unchanged, red removed. `scripts/checks/check_sequence.py` fails a push that changes `src/` logic with no diagram.
4. **Acceptance criteria.** Given/When/Then, each naming the test that proves it. Write one `specs/releases/SPEC-vX.Y.Z.md` (template `TEMPLATE-SPEC.md`) with the same issue and version as the PRD, and list the tasks in both. Add a `Files:` line to the SPEC with the files and folders the work touches; it fills the card's `Files` field, so overlapping work is seen before agents start (skill `worktree`). Keep the pair in a draft PR; the check `scripts/checks/check_spec_pair.py` must pass.
5. **Test strategy.** Per story: unit, end to end with fakes, or a manual check. Never spend money in tests. Name edge cases and failure paths.
6. **Self-check.** Does every source requirement map to a story? Does any story break the `CONSTITUTION.md`? Is anything out of scope hiding in a story?
7. **Ask once.** Send the mock plus the AC list and ask "go, change, or drop?". Each reply is one new round (`mock2`, `mock3`) with three bullets on what changed; keep what the owner liked. Plan small releases, each testable on its own. On "go", hand over to the `build-spec` skill. Never write code before the go.

## Output
- `specs/releases/PRD-vX.Y.Z.md` (PRD and tasks)
- `specs/releases/SPEC-vX.Y.Z.md` (ACs and tasks; `specs/SPEC.md` is how it works today, plus the index)
- an updated `docs/reference/scope-check.md` when a source document exists

## See also
One job per skill: `mock` (show it first), `decide` (a choice), `build-spec` (after the go).
