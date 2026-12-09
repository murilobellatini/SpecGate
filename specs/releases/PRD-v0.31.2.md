---
type: PRD
title: PRD v0.31.2 Self-tests pass in an adopted repo
description: Tests of the kit's own wording run in the kit source only.
issue: 61
spec: SPEC-v0.31.2.md
version: 0.31.2
---
# PRD v0.31.2: Self-tests pass in an adopted repo

**Issue:** #61. **SPEC:** [SPEC-v0.31.2](SPEC-v0.31.2.md).

**Problem:** an adopted repo edits `AGENTS.md` and `CONSTITUTION.md`, so two kit tests that read their wording fail there.
**Goal:** those tests run only in the kit source. Every other self-test passes in any adopted repo.
