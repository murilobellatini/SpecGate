---
type: SPEC
title: SPEC v0.43.0 No copied or dead code
description: Acceptance criteria for v0.43.0.
issue: 102
prd: PRD-v0.43.0.md
version: 0.43.0
---
# SPEC v0.43.0

**Issue:** #102. **PRD:** [PRD-v0.43.0](PRD-v0.43.0.md).
**Files:** `template/scripts/`, `template/tests/sdd/test_dry.py`, `template/CONSTITUTION.md`, `tests/test_template.sh`, `docs/`.

## Mock

No new screen: a command line check.

## Test strategy

Offline pytest for each rule; the template test runs the check on a fresh repo.

## Acceptance criteria

- **AC1** Given a repeated block, then `copies` reports it (*Test: `test_dry.py`*)
- **AC2** Given an unused file or name, then `orphans` or `dead` reports it (*Test: `test_dry.py`*)
- **AC3** Given an old long file that grows by 100 lines, then `length` fails (*Test: `test_dry.py`*)

## Tasks
- [x] Check, tests and docs
