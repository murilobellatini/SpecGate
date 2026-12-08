---
type: PRD
title: PRD v0.12.0 Typed data and updates on a branch
description: Data moved around as loose dicts and lists, and a kit update could clash with a repo's own edits unseen.
issue: 14
spec: SPEC-v0.12.0.md
version: 0.12.0
---
# PRD v0.12.0: Typed data and updates on a branch

**Issue:** #14 (written after the fact, from the changelog). **SPEC:** [SPEC-v0.12.0](SPEC-v0.12.0.md).

**Problem:** Data moved around as loose dicts and lists, and a kit update could clash with a repo's own edits unseen.
**Goal:** Typed data is now a constitution rule: data classes, `Literal` types and tuple constants. For Python, `check_shapes.py` enforces it with a baseline that only shrinks. Other languages get an issue at onboarding.
