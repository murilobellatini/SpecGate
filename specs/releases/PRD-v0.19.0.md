---
type: PRD
title: PRD v0.19.0 Fewer GitHub calls, always document
description: The scripts read the board many times and hit the rate limit, finished branches piled up, existing repos failed on old findings, and PRDs, SPECs and ADRs were skipped with `No PRD`.
issue: 24
spec: SPEC-v0.19.0.md
version: 0.19.0
---
# PRD v0.19.0: Fewer GitHub calls, always document

**Issue:** #24 (written before the build). **SPEC:** [SPEC-v0.19.0](SPEC-v0.19.0.md).

**Problem:** The scripts read the board many times and hit the rate limit, finished branches piled up, existing repos failed on old findings, and PRDs, SPECs and ADRs were skipped with `No PRD`.
**Goal:** Fewer GitHub calls: one cached board read and a wait on the rate limit. Onboarding an existing repo sets old docs, releases and commits aside. A visual-docs skill carries the README look to any repo.
