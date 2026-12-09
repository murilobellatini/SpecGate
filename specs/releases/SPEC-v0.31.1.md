---
type: SPEC
title: SPEC v0.31.1 Release step survives old tags
description: Acceptance criteria for v0.31.1.
issue: 62
version: 0.31.1
prd: PRD-v0.31.1.md
---
# SPEC v0.31.1

**Issue:** #62. **PRD:** [PRD-v0.31.1](PRD-v0.31.1.md).
**Files:** `template/scripts/ci/releases.py`, `template/tests/sdd/test_local_gates.py`.

- **AC1** A tag with no PRD file gets the tag name as its title (*Test: `test_local_gates.py`*)
- **AC2** Tags below `SDD_RELEASES_FROM` are not planned (*Test: `test_local_gates.py`*)
- **AC3** A failing tag is reported, the run goes on, and it exits 1 (*Test: `test_local_gates.py`*)
