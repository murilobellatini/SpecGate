---
type: SPEC
title: SPEC v0.39.0 Mock overview first
description: Acceptance criteria for v0.39.0.
issue: 89
version: 0.39.0
prd: PRD-v0.39.0.md
---
# SPEC v0.39.0

**Issue:** #89. **PRD:** [PRD-v0.39.0](PRD-v0.39.0.md).
**Files:** `template/.claude/skills/mock/`, `template/scripts/checks/check_mock.py`, `template/tests/sdd/test_mock_template.py`, `docs/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

First screen of a mock: a light card with a title, one line, three boxes (consumer, new thing, result), two moments of use, a legend (green new, grey already exists). "Details +" opens the old intro. Then "Start the walkthrough".

## Flow

Green is new.

```mermaid
flowchart LR
  A[Open mock] --> B[Overview picture]:::new
  B --> C[Start walkthrough]
  B -.-> D[Details]
  classDef new fill:#c8f3d6,stroke:#1c9b5a
```

## Test strategy

Offline pytest on the template and the check. Look at the rendered first screen.

## Acceptance criteria

- **AC1** Given the template, then it passes its own check (*Test: `test_mock_template.py::test_the_template_passes_its_own_check`*)
- **AC2** Given a mock with no overview, over 90 words or no legend, then the check fails (*Test: `test_mock_template.py::test_overview_is_required_short_and_has_a_legend`*)
