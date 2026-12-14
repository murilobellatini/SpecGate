---
type: PRD
title: PRD v0.38.0 Send reports without GitHub
description: The tool sends a report to the web form after the user's yes.
issue: 85
spec: SPEC-v0.38.0.md
version: 0.38.0
---
# PRD v0.38.0: Send reports without GitHub

**Issue:** #85. **SPEC:** [SPEC-v0.38.0](SPEC-v0.38.0.md).

**Who benefits:** kit users with no GitHub account.
**Problem:** they had to paste the report into a form by hand.
**Goal:** one yes sends it, with 0 pasting.
**Non-goals:** publishing without the owner's read.

## Tasks
- [x] Post to the web form after the yes, with an optional private contact
- [x] Reports are not marked needs-rewrite
