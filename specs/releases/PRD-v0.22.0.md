---
type: PRD
title: PRD v0.22.0 Worktree skill and sub-agents first
description: A worktree skill for parallel agents and a constitution rule that work goes to sub-agents.
issue: 34
spec: SPEC-v0.22.0.md
version: 0.22.0
---
# PRD v0.22.0: Worktree skill and sub-agents first

**Issue:** #34. **SPEC:** [SPEC-v0.22.0](SPEC-v0.22.0.md).

**Problem:** agents did the long work in the main chat, filling its context, and parallel agents could collide in one folder.
**Problem:** the board was not updated after a merge: cards stayed in Development or Acceptance.
**Goal:** a merge moves the card to Done by code. A constitution rule, Sub-agents first, with a brief format, and a `worktree` skill so each agent has its own folder.
