# specgate

Spec-driven development for any GitHub repo, with an AI agent doing the work and **you saying yes in chat**.

You get, in one command: a project board, agent rules (`AGENTS.md`, read by Claude Code, Copilot, Cursor, Codex, Gemini), a constitution with a check for every rule, 13 skills, gates enforced by hooks and CI, a merge queue, versioned releases and generated README banners.

Born in a real project (an incident-response agent), then scrubbed into a template.

## The idea in four lines

1. Every ask becomes an issue on the board. No spec, no code.
2. The agent drafts the PRD and SPEC in a draft PR. You review.
3. At each gate (idea, spec, done) you decide. You choose how at onboarding (`gate_mode`, changeable any time in `.sdd/config.env`):
   - `chat` (default): the agent asks you one question in chat; on yes it records your words and moves the card. Checks fail a build with no matching approval.
   - `manual`: only you move the cards. Optionally list agent logins that must not move them.
   - `off`: no approval check.
4. Small PRs, green CI, merge queue, tag and release from `VERSION`.

## Install (about 5 minutes)

You need: `git`, `gh` (signed in, `gh auth refresh -s project`), Python 3.10+ and [Copier](https://copier.readthedocs.io): `pipx install copier`.

```bash
cd your-repo
copier copy --trust gh:murilobellatini/specgate .     # answer the questions
python3 scripts/setup/onboard.py                  # board, columns, fields, labels, hooks
# add the repo secret BOARD_TOKEN (repo + project scopes) so CI can move cards
```

Then open your AI tool and say: "read AGENTS.md and open my first issue".

Works with Python and TypeScript projects out of the box; any other language works by setting your lint, type and test commands in `.sdd/config.env`.

## Update later

```bash
copier update --trust
```

Copier merges new template versions into your repo and keeps your edits. Files you own (`VERSION`, `CHANGELOG.md`, `specs/`, your `AGENTS.md` map) are not overwritten. Review the diff, commit on a branch.

## What is inside

| Piece | Where |
|---|---|
| Agent rules, constitution | `AGENTS.md`, `CONSTITUTION.md` |
| Skills (issue, board, spec, mock, decide, deliver, close, hooks, visual-docs, write-short, pick-model, bundle-release, issue-update) | `.claude/skills/` |
| Gates and chat approvals | `scripts/checks/gates.py`, `approvals.py` |
| Board sync and merge queue | `scripts/board/` |
| Hooks (pre-push, commit-msg, pre-commit) | `scripts/hooks/` |
| CI, release, queue | `.github/workflows/` |
| Banners | `scripts/generators/make_banners.py` |
| Settings | `.sdd/config.env` |

## Honest limits

- The chat approval is a recorded quote, not a lock: GitHub cannot prove who typed it. Add a required review for a hard lock.
- The board setup uses GitHub's GraphQL API to set the six columns; if GitHub changes it, create the columns by hand.
- The Python code rules (docstrings, nesting) apply to Python projects only.

## Contribute

Issues and pull requests welcome. The template tests itself: CI generates a sample project and runs its checks. See [CONTRIBUTING.md](CONTRIBUTING.md). Apache-2.0.
