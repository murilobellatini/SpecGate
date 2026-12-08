---
type: PRD
title: PRD v0.13.0 Links in every move comment
description: A comment on a card told you what happened but not where to click and test.
issue: 17
spec: SPEC-v0.13.0.md
version: 0.13.0
---
# PRD v0.13.0: Links in every move comment

**Issue:** #17 (written after the fact, from the changelog). **SPEC:** [SPEC-v0.13.0](SPEC-v0.13.0.md).

**Problem:** A comment on a card told you what happened but not where to click and test.
**Goal:** Every card move comment ends with clickable links from high to low: PRD, SPEC, PR, files. `board move` refuses a move without the links its column needs, so you can open and test what changed.
