---
type: PRD
title: PRD v0.17.0 Merge after the owner's yes
description: A green PR merged before the owner had accepted the work.
issue: 21
spec: SPEC-v0.17.0.md
version: 0.17.0
---
# PRD v0.17.0: Merge after the owner's yes

**Issue:** #21 (written after the fact, from the changelog). **SPEC:** [SPEC-v0.17.0](SPEC-v0.17.0.md).

**Problem:** A green PR merged before the owner had accepted the work.
**Goal:** A PR now waits for your yes. With gates on, a ready PR moves its card to Acceptance, Done merges it, and with gates off a green PR merges by itself. The draft PR now says `Closes #n`.
