---
type: ADR
title: 0013 Sub-agents first, one worktree each
description: Work is delegated to sub-agents with a brief, each in its own worktree.
---
# 0013 Sub-agents first, one worktree each

**Status:** Accepted | **Date:** 2026-12-08

## Context
Long work in the main chat fills its context and slows the owner's loop. Parallel agents in one folder overwrite each other.

## Decision
The constitution says: delegate implementation, research and long reads to sub-agents, one worktree per card, with the model from `pick-model` and a brief of goal, files, rules and "answer in 5 lines max". The main agent keeps small one-command tasks. AGENTS.md points to the rule. A `worktree` skill holds the steps. Rejected: a worktree for every task, and sub-agents only when asked.

## Consequences
- The main chat stays short and the owner stays in the loop.
- Each card has its own folder and branch.
