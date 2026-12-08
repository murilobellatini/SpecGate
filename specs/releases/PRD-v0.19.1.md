---
type: PRD
title: PRD v0.19.1 Fix board sync crash
description: sync_board.py crashed since 0.19.0 because a local name hid the cached project_id.
issue: 26
spec: SPEC-v0.19.1.md
version: 0.19.1
---
# PRD v0.19.1: Fix board sync crash

**Issue:** #26. **SPEC:** [SPEC-v0.19.1](SPEC-v0.19.1.md).

**Problem:** `sync_board.py` stopped with UnboundLocalError, so no card moved to Acceptance or Done by code.
**Goal:** the sync runs again, and a test keeps it running.
