---
type: Guide
title: Sub-agents and worktrees
description: How cards are planned into sub-agents by their files, and what works with any AI tool.
---
# Sub-agents and worktrees

Cards that touch the same files go to one agent. Cards on different files run in parallel, each in its own worktree.

## The steps

1. A card lists its `Files` before it enters In Development. They come from the SPEC's `Files:` line.
2. `scripts/dev.sh agents` reads the In Development cards and groups cards that share files. A card with no files gets them from its SPEC, or you estimate them first.
3. Start one agent per group, in its own worktree (skill `worktree`), with that group's `Files:` line in the brief.

## Which tool

| Part | Any AI tool | Claude Code only |
|---|---|---|
| `Files` field, `dev.sh agents`, the written rules | yes | yes |
| Blocks an agent with no worktree, no plan, or files that overlap a running agent | no | yes |

Claude Code gets the blocking from a hook in `.claude/settings.json`. Other tools follow the rule in `AGENTS.md`.
