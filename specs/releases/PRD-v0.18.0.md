---
type: PRD
title: PRD v0.18.0 Every release needs a PR and filled fields
description: Main could change by a direct push, and cards moved on with empty fields.
issue: 22
spec: SPEC-v0.18.0.md
version: 0.18.0
---
# PRD v0.18.0: Every release needs a PR and filled fields

**Issue:** #22 (written after the fact, from the changelog). **SPEC:** [SPEC-v0.18.0](SPEC-v0.18.0.md).

**Problem:** Main could change by a direct push, and cards moved on with empty fields.
**Goal:** Every release needs a PR. CI fails a main commit that did not come by a PR, and the pre-push hook opens the draft PR itself, so no Actions setting is needed. A card moves on only with its board fields filled.
