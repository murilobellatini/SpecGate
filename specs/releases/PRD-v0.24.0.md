---
type: PRD
title: PRD v0.24.0 Post-merge check
description: Onboard and update check the post-merge steps and open one Critical issue when one fails.
issue: 38
spec: SPEC-v0.24.0.md
version: 0.24.0
---
# PRD v0.24.0: Post-merge check

**Issue:** #38. **SPEC:** [SPEC-v0.24.0](SPEC-v0.24.0.md).

**Problem:** the post-merge hook only warns when the board sync or the branch cleanup fails, so a repo can run broken and nobody sees it.
**Goal:** onboarding and update check those steps once and open one Critical issue in the repo's own board when one fails. The check only reads, so a repo's own post-merge hook keeps running unchanged.
