---
type: ADR
title: 0018 Plan agents by files before starting
description: Tasks that share files become one agent before any agent starts, and the hook blocks an agent outside the plan.
---
# 0018 Plan agents by files before starting

**Status:** Accepted | **Date:** 2026-12-08

## Context
ADR 0017 catches an overlap only when a second agent starts. The main agent still split tasks without looking at their files first.

## Decision
Before spinning off agents, the main agent runs `scripts/dev.sh agents "task: files"`. It groups tasks that share a file, directly or through a third task, into one agent, and prints the `Files:` line for each agent. The constitution and the `worktree` skill require this step. The plan is saved, and the hook blocks any agent whose `Files:` are not one group of it, or that starts with no plan. The overlap rule of ADR 0017 still applies to running agents. Rejected: only the overlap hook, because it blocks late and lets agents start without a plan.

## Consequences
- Conflicts are avoided in the plan, and agents on different files still run in parallel.
- No agent starts without a plan, so the grouping happens before any work builds up.
