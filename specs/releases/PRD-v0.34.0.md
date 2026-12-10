---
type: PRD
title: PRD v0.34.0 No app change needs no spec pair
description: A release that changes no app file skips the PRD and SPEC; the files decide.
issue: 69
spec: SPEC-v0.34.0.md
version: 0.34.0
---
# PRD v0.34.0: No app change needs no spec pair

**Issue:** #69 (item 2 of #63). **SPEC:** [SPEC-v0.34.0](SPEC-v0.34.0.md).

**Problem:** a settings or docs release still needed a PRD and a SPEC, which cost many failed pushes.
**Goal:** when no app file changes, the PR may skip the pair with a reason and a Skipped flag. The check reads the changed files, so an app change always gets its pair.
