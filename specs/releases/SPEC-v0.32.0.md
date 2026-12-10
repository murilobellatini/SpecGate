---
type: SPEC
title: SPEC v0.32.0 Fewer failed pushes
description: Acceptance criteria for v0.32.0.
issue: 63
version: 0.32.0
prd: PRD-v0.32.0.md
---
# SPEC v0.32.0

**Issue:** #63. **PRD:** [PRD-v0.32.0](PRD-v0.32.0.md).
**Files:** `template/scripts/board/start_card.py`, `template/scripts/checks/check_semver.py`, `template/scripts/checks/check_kit_files.py`, `template/scripts/checks/check_code.py`, `template/scripts/checks/check_shapes.py`, `template/scripts/lib/sddconfig.py`, `template/ruff.toml.jinja`, `template/scripts/dev.sh`, `template/tests/sdd/test_less_friction.py`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Owner
    participant Dev as dev.sh
    participant Start as start_card.py
    participant Scripts as new_issue, effort, transition
    rect rgb(210, 245, 220)
    Owner->>Dev: board start "Title" --estimate --prd --spec
    Dev->>Start: run
    Start->>Scripts: open issue
    Start->>Scripts: write estimate
    Start->>Scripts: move to In Development
    Scripts-->>Owner: card ready, first failure stops
    Owner->>Dev: branch
    Dev-->>Owner: feat or fix prefix from the bump
    end
```

- **AC1** `board start` runs the issue, the estimate and the move in order with the new number, and stops at the first failure (*Test: `test_less_friction.py`*)
- **AC2** `branch` suggests feat for a minor bump, fix for a patch and keeps docs-like types (*Test: `test_less_friction.py`*)
- **AC3** A `chore(kit)` commit may carry `.copier-answers.yml` and `.sdd/config.env`, and no other project file (*Test: `test_less_friction.py`*)
- **AC4** The code checks skip `tests/sdd`, and the generated `ruff.toml` excludes `scripts` and `tests/sdd` (*Test: `test_less_friction.py`*)
