---
type: Guide
title: What is inside
description: The files you get.
---
![inside](assets/banners/inside.svg)

Your AI tools read `AGENTS.md`. SpecGate gives them rules and checks, and the results land in your repo.

![architecture](assets/diagrams/architecture.svg)

Everything lands in your repo as plain files you own. Read them, change them, update them with Copier.

| Piece | Where |
|---|---|
| Agent rules and constitution, a check next to every rule | `AGENTS.md`, `CONSTITUTION.md` |
| 19 skills: issue, board, spec, mock, decide, deliver, close, hooks, visual-docs, tidy-up, cli-design, worktree, kit-feedback, write-short, pick-model, bundle-release, issue-update, agile-delivery, reverse-engineer | `.claude/skills/` |
| Gates and chat approvals | `scripts/checks/gates.py`, `approvals.py` |
| Board sync and merge queue | `scripts/board/` |
| Git hooks | `scripts/hooks/` |
| CI, merge queue, release and tags | `.github/workflows/` |
| PRD and SPEC templates, one pair per release | `specs/` |
| README banners, checked for staleness | `scripts/generators/make_banners.py` |
| Settings every script reads | `.sdd/config.env` |

[Back to the README](../README.md)
