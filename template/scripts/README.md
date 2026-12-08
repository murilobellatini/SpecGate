---
type: Index
title: Scripts index
description: "Tooling: checks, generators, hooks, board."
---
# Scripts: tooling for checks, generators, hooks and the board

Run through `scripts/dev.sh` where available.

- `agent/`: the guards: an editing sub-agent gets its own worktree, and `plan_agents.py` groups cards by files, the hook sends overlapping work to the agent already there
- `board/`: merge queue, board sync, model fields and branch cleanup
- `checks/`: code rules, delivery gates, owner approvals, links and specs
- `ci/`: releases, tags and version checks
- `generators/`: README banners
- `hooks/`: versioned git hooks and installer
- `lib/`: shared shell and Python helpers (`sddconfig.py` reads `.sdd/config.env`)

- `setup/`: onboarding: create the board, columns, fields, labels and ruleset
