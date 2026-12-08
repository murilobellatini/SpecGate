---
type: Index
title: Scripts index
description: "Tooling: checks, generators, hooks, board."
---
# Scripts: tooling for checks, generators, hooks and the board

Run through `scripts/dev.sh` where available.

- `agent/`: the guard that puts an editing sub-agent in its own worktree
- `board/`: merge queue, board sync, model fields and branch cleanup
- `checks/`: code rules, delivery gates, owner approvals, links and specs
- `ci/`: releases, tags and version checks
- `generators/`: README banners
- `hooks/`: versioned git hooks and installer
- `lib/`: shared shell and Python helpers (`sddconfig.py` reads `.sdd/config.env`)

- `setup/`: onboarding: create the board, columns, fields, labels and ruleset
