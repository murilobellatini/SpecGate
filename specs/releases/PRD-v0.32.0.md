---
type: PRD
title: PRD v0.32.0 Fewer failed pushes
description: Less friction around the gates, with every gate still on.
issue: 63
spec: SPEC-v0.32.0.md
version: 0.32.0
---
# PRD v0.32.0: Fewer failed pushes

**Issue:** #63. **SPEC:** [SPEC-v0.32.0](SPEC-v0.32.0.md).

**Problem:** a release with no app change took about ten failed pushes. Each gate is fair alone; together they are slow.
**Goal:** no gate is removed. One command starts a card, the branch prefix follows the version bump, a kit update commit carries its settings, and lint reads only the project's files. Not in this release: waiving the PRD and SPEC pair when the app does not change.
