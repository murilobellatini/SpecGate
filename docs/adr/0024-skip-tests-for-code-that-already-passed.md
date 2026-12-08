---
type: ADR
title: 0024 Skip tests for code that already passed
description: The test run is skipped when the same code was already green, and failed tests run first.
---
# 0024 Skip tests for code that already passed

**Status:** Accepted | **Date:** 2026-12-08

## Context
FitGo's pre-push re-ran a 14 minute browser suite for the same code, after a retry or from a second worktree. On a small machine the repeats caused the load that then failed the tests.

## Decision
`green_cache.py` hashes the tracked content and stores the hash of each green run in the git common folder, shared by every worktree. `dev.sh test` skips the run when the hash is cached, and records a hash only after a full green run. `SDD_FORCE_TESTS=1` ignores the cache. The kit's own tests use `pytest --ff`, so failed tests run first, and a project can do the same. Rejected: caching by commit, which misses uncommitted edits, and skipping on a time limit.

## Consequences
- A repeated push costs seconds, not minutes.
- Any change to tracked code runs the full suite again.
