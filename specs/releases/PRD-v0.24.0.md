---
type: PRD
title: PRD v0.24.0 Post-merge check and worktree guard
description: Onboard and update check the post-merge steps and open one Critical issue when one fails.
issue: 38
spec: SPEC-v0.24.0.md
version: 0.24.0
---
# PRD v0.24.0: Post-merge check and worktree guard

**Issue:** #38. **SPEC:** [SPEC-v0.24.0](SPEC-v0.24.0.md).

**Problem:** the post-merge hook only warns when the board sync or the branch cleanup fails, so a repo can run broken and nobody sees it.
**Problem:** the rule "one worktree per card" for sub-agents is only written down, so an agent can still edit in the main folder.
**Goal:** onboarding and update check those steps once and open one Critical issue in the repo's own board when one fails. The check only reads, so a repo's own post-merge hook keeps running unchanged. A Claude Code hook blocks a sub-agent that can edit unless it runs in its own worktree.
