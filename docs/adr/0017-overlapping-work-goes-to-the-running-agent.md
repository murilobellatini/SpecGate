---
type: ADR
title: 0017 Overlapping work goes to the running agent
description: A hook sends a task that touches the same files as a running sub-agent to that agent, in its worktree.
---
# 0017 Overlapping work goes to the running agent

**Status:** Accepted | **Date:** 2026-12-08

## Context
ADR 0016 gives each editing sub-agent its own worktree, but two agents on the same file would still collide when they merge.

## Decision
`scripts/agent/agent_overlap.py` records the `Files:` line of each running agent. A new agent whose files overlap a running one is blocked, and the message names that agent so the task goes to it with `SendMessage`. It works in its own worktree and merges both changes itself. The SPEC lists its `Files:` too. Entries end when the agent stops, or after two hours. Rejected: making the second agent wait, and a shared worktree for two agents at once.

## Consequences
- Conflicting changes are written by one agent, so Git has nothing to conflict.
- It guards Claude Code only.
