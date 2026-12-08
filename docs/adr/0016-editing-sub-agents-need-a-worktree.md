---
type: ADR
title: 0016 Editing sub-agents need a worktree
description: A Claude Code hook blocks a sub-agent that can edit files unless it runs in its own worktree.
---
# 0016 Editing sub-agents need a worktree

**Status:** Accepted | **Date:** 2026-12-08

## Context
ADR 0013 says one worktree per card, but nothing enforced it. A sub-agent could still edit in the main folder and overwrite other work.

## Decision
A `PreToolUse` hook on the Agent tool, `scripts/agent/require_worktree.py`, blocks a sub-agent unless it starts with `isolation: "worktree"` and its brief lists its `Files:`, or is a read-only type (Explore, Plan, web-fetch, claude-code-guide). The repo ships it in `.claude/settings.json`. Rejected: a git hook, because git cannot tell an agent from its owner, and asking in the prompt only.

## Consequences
- Editing agents never share a folder, and work on the same file shares one worktree, one step after the other.
- It guards Claude Code only; other tools still follow the written rule.
