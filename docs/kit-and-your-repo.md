---
type: Guide
title: Kit and your repo
description: What SpecGate ships to every repo, what stays yours, and what stays in SpecGate itself.
---
![split](assets/banners/split.svg)

The kit is shipped and updated for you. Your repo keeps its own identity. SpecGate itself keeps the things that only make sense here.

## 1. Shipped to every repo, kept current by `copier update`

| Part | Where |
|---|---|
| Rules and the constitution, with a check per rule | `AGENTS.md`, `CONSTITUTION.md` |
| 19 skills | `.claude/skills/` |
| Gates, approvals, no hidden work, the move trail, the `Skipped` pill | `scripts/checks/`, `scripts/board/` |
| Style, docs, OKF, outside link and version checks | `scripts/checks/` |
| Typed data check (Python), kit update flow | `scripts/checks/check_shapes.py`, `scripts/setup/update_kit.py` |
| Decision record: `context`, `check_adr`, ADR, PRD and SPEC templates | `scripts/checks/`, `docs/adr/`, `specs/` |
| Hooks, CI, merge queue, release workflow | `scripts/hooks/`, `.github/workflows/` |
| Board setup: columns, fields (incl. `Skipped`), labels | `scripts/setup/onboard.py` |
| Banner generator and the default diagrams | `scripts/generators/`, `docs/assets/` |
| The grouped command | `scripts/dev.sh` |

## 2. Yours: set once, never overwritten

| Part | How you change it |
|---|---|
| Name, tagline, owner, repo, board number | `.sdd/config.env` |
| Gate mode, hooks, traceability, language commands | `.sdd/config.env` |
| Brand look: colours, icon, app name | `SDD_BRAND_*` in `.sdd/config.env`, then `dev.sh banners` ([brand look](brand-look.md)) |
| Banner icons and titles | `scripts/generators/banners.json` |
| `VERSION`, `CHANGELOG.md`, `specs/PRD.md`, `specs/SPEC.md` | edit freely, Copier skips them |
| Your README, code, tests, ADRs, PRDs and SPECs | yours |

## 3. Stays in SpecGate, not shipped

| Part | Why |
|---|---|
| This README, hero, logo and social card | SpecGate's own identity |
| `install.sh` | the way in, not part of a project |
| `tests/test_template.sh` | tests the template itself |
| SpecGate's own ADRs, PRDs and SPECs | `docs/adr/` and `specs/` here decide SpecGate; your repo writes its own |
| SpecGate's own boards, issues and releases | its own delivery |

Banners, the brand hero and diagram generators read your brand colours.

[Back to the README](../README.md)
