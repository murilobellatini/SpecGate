---
type: PRD
title: PRD v0.37.0 User reports
description: Kit users report problems and ideas on a public board, with or without a GitHub account.
issue: 82
spec: SPEC-v0.37.0.md
version: 0.37.0
---
# PRD v0.37.0: User reports

**Issue:** #82. **SPEC:** [SPEC-v0.37.0](SPEC-v0.37.0.md).

**Who benefits:** people who use the kit, and its owner.
**Problem:** reporting needs `gh`, nothing removes private info, and reports have no board.
**Goal:** a report takes one yes, and 0 reports leave without it.
**Non-goals:** replies by email, a hosted server.

## Tasks
- [x] Preview, scrub and one-time approval code in `board report`
- [x] Skill and constitution: offer a report, send only after a yes
- [x] Workflow labels reports and adds them to the public board
- [x] Web form script for people with no account (owner sets up)
