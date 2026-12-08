---
type: PRD
title: PRD v0.21.0 CLI design skill
description: A cli-design skill for grouped CLIs, and SpecGate's own skills folder holds the shared skills.
issue: 32
spec: SPEC-v0.21.0.md
version: 0.21.0
---
# PRD v0.21.0: CLI design skill

**Issue:** #32. **SPEC:** [SPEC-v0.21.0](SPEC-v0.21.0.md).

**Problem:** CLIs grow into piles of scripts that a newcomer cannot scan. SpecGate's shared skills lived only under `template/`, so its own agent did not see them.
**Problem (critical):** links in comments and PRs pointed to a branch, and broke when the branch was deleted after the merge.
**Goal:** links point to a commit and keep opening. A `cli-design` skill that every repo gets, the `mock` skill pointing to it, and the plain skills linked into SpecGate's `.claude/skills`.
