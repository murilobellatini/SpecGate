---
type: SPEC
title: SPEC v0.11.0 Decisions are enforced
description: Acceptance criteria for v0.11.0.
issue: 13
version: 0.11.0
prd: PRD-v0.11.0.md
---
# SPEC v0.11.0

**Issue:** #13. **PRD:** [PRD-v0.11.0](PRD-v0.11.0.md).

No diagram: the change is in checks and scripts that the criteria below name.

- **AC1** An issue that ignores a related ADR, PRD or SPEC is refused (*Test: `test_context_finds_decisions_and_issue_must_cite`*)
- **AC2** `check_adr.py` checks the ADR files (*Test: manual*)
