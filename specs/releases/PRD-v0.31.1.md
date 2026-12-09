---
type: PRD
title: PRD v0.31.1 Release step survives old tags
description: The tag step skips tags from before the kit and goes on after one failure.
issue: 62
spec: SPEC-v0.31.1.md
version: 0.31.1
---
# PRD v0.31.1: Release step survives old tags

**Issue:** #62. **SPEC:** [SPEC-v0.31.1](SPEC-v0.31.1.md).

**Problem:** on FitGo, `releases.py tag --apply` stopped at v0.1.0, which has no PRD file, so the new tag got no release.
**Goal:** a missing PRD gives the tag name as title, old tags are skipped, and one failure never blocks the next tag.
