---
type: PRD
title: PRD v0.25.0 Overlapping work goes to the running agent
description: Two sub-agents never work on the same files; the task goes to the agent already there.
issue: 40
spec: SPEC-v0.25.0.md
version: 0.25.0
---
# PRD v0.25.0: Overlapping work goes to the running agent

**Issue:** #40. **SPEC:** [SPEC-v0.25.0](SPEC-v0.25.0.md).

**Problem:** each sub-agent has its own worktree, but two agents on the same file still collide when they merge.
**Goal:** a hook sees the overlap and sends the task to the agent already working there, so it merges both changes itself. The SPEC lists the files it touches.
