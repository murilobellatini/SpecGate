---
type: PRD
title: PRD v0.39.0 Mock overview first
description: Every clickable mock opens with one picture of the idea.
issue: 89
spec: SPEC-v0.39.0.md
version: 0.39.0
---
# PRD v0.39.0: Mock overview first

**Issue:** #89. **SPEC:** [SPEC-v0.39.0](SPEC-v0.39.0.md).

**Who benefits:** consumers who review a mock.
**Problem:** a mock opened on app screens or a wall of text, so the idea was hard to see.
**Goal:** the first screen is one picture of the idea, under 90 words.
**Non-goals:** a separate diagram file.

## Tasks
- [x] Overview block first in the mock template, intro folded under Details
- [x] `check_mock.py` fails a mock with no overview, over 90 words or no legend
- [x] Mock skill: step 0, overview first
