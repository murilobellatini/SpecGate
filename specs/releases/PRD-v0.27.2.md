---
type: PRD
title: PRD v0.27.2 Clean obsolete branches
description: The cleanup also deletes a branch with no pull request when its changes are already in main.
issue: 50
spec: SPEC-v0.27.2.md
version: 0.27.2
---
# PRD v0.27.2: Clean obsolete branches

**Issue:** #50. **SPEC:** [SPEC-v0.27.2](SPEC-v0.27.2.md).

**Problem:** the cleanup looked only at pull requests, so a branch with no PR stayed after its work reached main.
**Goal:** the hooks and CI also delete a branch, local or remote, when its changes are already in main. A branch in use, with an open PR or in a worktree is kept.
