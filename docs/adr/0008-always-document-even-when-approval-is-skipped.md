---
type: ADR
title: 0008 Always document, even when approval is skipped
description: Always document, even when approval is skipped.
---
# 0008 Always document, even when approval is skipped

**Status:** Accepted | **Date:** 2026-12-08

## Context
The owner may skip an approval to move fast. Without the PRD, SPEC and ADR the design lives only in a chat, and a later reader cannot see why the repo works as it does.

## Decision
Every `feat` and `fix` gets a PRD and a SPEC. Every `feat` records its design choice in an ADR, or says `ADR: none, <why>`. `No PRD` is for chore, docs, ci, test, refactor, style and build only. `check_spec_pair.py` and `board move` refuse the rest. Rejected: letting a skip also skip the documents, and a free-text `No PRD` for everything.

## Consequences
- The design stays readable, in the repo.
- A skipped approval is flagged, and the documents still exist.
- Slightly slower for tiny features: write a short pair.
