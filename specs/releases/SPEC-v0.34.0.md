---
type: SPEC
title: SPEC v0.34.0 No app change needs no spec pair
description: Acceptance criteria for v0.34.0.
issue: 69
version: 0.34.0
prd: PRD-v0.34.0.md
---
# SPEC v0.34.0

**Issue:** #69. **PRD:** [PRD-v0.34.0](PRD-v0.34.0.md).
**Files:** `template/scripts/checks/check_spec_pair.py`, `template/scripts/ci/releases.py`, `template/.github/workflows/release.yml`, `template/tests/sdd/test_no_app_change.py`, `docs/adr/0028-no-app-change-needs-no-spec-pair.md`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Owner
    participant Pair as check_spec_pair.py
    participant Rel as releases.py
    rect rgb(210, 245, 220)
    Owner->>Pair: feat PR, No PRD, Skipped
    Pair->>Pair: any changed file under the code folders?
    Pair-->>Owner: none: ok. Some: the pair is required
    Owner->>Rel: CHANGELOG says No app change
    Rel-->>Owner: no PRD or SPEC needed for that version
    end
```

- **AC1** A feat or fix PR with no app file, `No PRD:` and `Skipped:` passes (*Test: `test_no_app_change.py`*)
- **AC2** Without the `Skipped:` line the waiver is refused (*Test: `test_no_app_change.py`*)
- **AC3** A changed app file blocks the waiver (*Test: `test_no_app_change.py`*)
- **AC4** The kit's own `tests/sdd` is not an app file (*Test: `test_no_app_change.py`*)
- **AC5** A version with `No app change:` in the CHANGELOG needs no PRD or SPEC; other versions still do (*Test: `test_no_app_change.py`*)
