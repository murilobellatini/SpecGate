---
type: SPEC
title: SPEC v0.31.2 Self-tests pass in an adopted repo
description: Acceptance criteria for v0.31.2.
issue: 61
version: 0.31.2
prd: PRD-v0.31.2.md
---
# SPEC v0.31.2

**Issue:** #61. **PRD:** [PRD-v0.31.2](PRD-v0.31.2.md).
**Files:** `template/tests/sdd/test_writing_and_dedupe.py`.

- **AC1** The two wording tests are skipped when `copier.yml` is not above the template folder (*Test: `test_writing_and_dedupe.py`*)
- **AC2** In the kit source they still run (*Test: `test_writing_and_dedupe.py`*)
