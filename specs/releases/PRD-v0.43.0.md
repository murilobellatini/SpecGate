---
type: PRD
title: PRD v0.43.0 No copied or dead code
description: Stop copied and unused code from growing.
issue: 102
spec: SPEC-v0.43.0.md
version: 0.43.0
---
# PRD v0.43.0: No copied or dead code

**Issue:** #102. **SPEC:** [SPEC-v0.43.0](SPEC-v0.43.0.md).

**Who benefits:** consumers.
**Problem:** code checks read Python only, so copies and unused code pile up in other languages.
**Goal:** one check for any language, old findings only shrink.
**Non-goals:** nesting or types in other languages.

## Tasks
- [x] Check, tests and docs
