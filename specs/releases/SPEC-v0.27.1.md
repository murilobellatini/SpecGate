---
type: SPEC
title: SPEC v0.27.1 Captions for the new visuals
description: Acceptance criteria for v0.27.1.
issue: 48
version: 0.27.1
prd: PRD-v0.27.1.md
---
# SPEC v0.27.1

**Issue:** #48. **PRD:** [PRD-v0.27.1](PRD-v0.27.1.md).
**Files:** `README.md`, `docs/how-it-works.md`, `docs/inside.md`, `template/.claude/skills/visual-docs`.

- **AC1** The README, how-it-works and inside pages have a sentence before each visual (*Test: manual*)
- **AC2** The README stays within 600 words (*Test: `check_docs.py`*)
- **AC3** The `visual-docs` skill asks for a lead-in sentence on every diagram (*Test: manual*)
