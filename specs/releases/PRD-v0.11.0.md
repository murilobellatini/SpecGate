---
type: PRD
title: PRD v0.11.0 Decisions are enforced
description: Agents advised and issues were written without reading the ADRs, PRDs and SPECs.
issue: 13
spec: SPEC-v0.11.0.md
version: 0.11.0
---
# PRD v0.11.0: Decisions are enforced

**Issue:** #13 (written after the fact, from the changelog). **SPEC:** [SPEC-v0.11.0](SPEC-v0.11.0.md).

**Problem:** Agents advised and issues were written without reading the ADRs, PRDs and SPECs.
**Goal:** Decisions are enforced. `check_adr.py` checks ADRs, and `board new` refuses an issue that ignores a related ADR, PRD or SPEC. Agents run `dev.sh context` before they advise.
