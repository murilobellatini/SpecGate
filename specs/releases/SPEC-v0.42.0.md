---
type: SPEC
title: SPEC v0.42.0 Two minute demo
description: Acceptance criteria for v0.42.0.
issue: 100
version: 0.42.0
prd: PRD-v0.42.0.md
---
# SPEC v0.42.0

**Issue:** #100. **PRD:** [PRD-v0.42.0](PRD-v0.42.0.md).
**Files:** `scripts/demo/`, `docs/demo/`, `tests/test_demo.sh`, `tests/test_template.sh`, `docs/assets/`, `scripts/generators/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

The terminal output of `bash scripts/demo/run.sh`: BLOCKED, the recorded yes, PASSED.

## Test strategy

`test_demo.sh` runs the demo and checks the order, then runs it on a broken copy of the kit, where it must fail.

## Acceptance criteria

- **AC1** Given a clone, when the demo runs, then the real check says BLOCKED, the yes is recorded and the check says PASSED (*Test: `test_demo.sh`*)
- **AC2** Given a gate that no longer blocks, then the demo fails (*Test: `test_demo.sh`*)
- **AC3** Given the demo output, then it says the data is made up (*Test: `test_demo.sh`*)

## Tasks
- [x] Demo script and test
- [x] Demo page and README link
- [x] Version and changelog
