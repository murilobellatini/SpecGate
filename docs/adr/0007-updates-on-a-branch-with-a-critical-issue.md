---
type: ADR
title: 0007 Updates on a branch, a clash opens a Critical issue
---
# 0007 Updates on a branch, a clash opens a Critical issue

**Status:** Accepted | **Date:** 2026-12-08

## Context
Repos edit kit files. A new kit version can clash with those edits. A silent merge hides the clash, and a failed update leaves nobody to fix it.

## Decision
`scripts/dev.sh update` works on a branch, keeps clashes as inline markers and creates a Priority 1 Critical board issue by code, with no AI. The agent picks it up first. Pre-push refuses a leftover marker. Rejected: updating on main, asking the AI to find clashes, a plain copier update.

## Consequences
- A clash is visible on the board at once.
- The repo can still take updates safely and often.
