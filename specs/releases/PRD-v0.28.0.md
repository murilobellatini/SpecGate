---
type: PRD
title: PRD v0.28.0 Agile skills and safer pushes
description: Two new skills, a test cache and a kit-edit check, from the owner's skills and FitGo's issues.
issue: 53
spec: SPEC-v0.28.0.md
version: 0.28.0
---
# PRD v0.28.0: Agile skills and safer pushes

**Issue:** #53. **SPEC:** [SPEC-v0.28.0](SPEC-v0.28.0.md).

**Problem:** the owner's agile-delivery skill lived only in other repos. FitGo met four things the kit did not cover: old code with tests but no specs, a 14 minute test run repeated on every push, kit files edited with no trace, and an update that clashed because of it.
**Goal:** an `agile-delivery` skill that ships small releases to INT and PROD, a `reverse-engineer` skill that rebuilds PRD, SPEC and traceability for tested code, a pre-push that skips code that already passed, and a check that lets kit files change only in a kit update or with a reason.
