---
type: SPEC
title: SPEC v0.33.0 One template for clickable mocks
description: Acceptance criteria for v0.33.0.
issue: 66
version: 0.33.0
prd: PRD-v0.33.0.md
---
# SPEC v0.33.0

**Issue:** #66. **PRD:** [PRD-v0.33.0](PRD-v0.33.0.md).
**Files:** `template/.claude/skills/mock/template.html`, `template/.claude/skills/mock/SKILL.md`, `template/scripts/checks/check_mock.py`, `template/scripts/dev.sh`, `template/CONSTITUTION.md`, `template/tests/sdd/test_mock_template.py`, `docs/enforced-by-code.md`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Owner
    participant Skill as mock skill
    participant Tpl as template.html
    participant Check as check_mock.py
    rect rgb(210, 245, 220)
    Owner->>Skill: mock this journey
    Skill->>Tpl: copy to docs/mocks
    Skill->>Skill: change the data block and title only
    Skill-->>Owner: clickable mock, #test says TEST OK
    Owner->>Check: dev.sh check
    Check->>Tpl: same engine?
    Check-->>Owner: ok, or what differs
    end
```

- **AC1** The template is the FitGo two-tabs page with sample data, and its own `#test` walk passes (*Test: `test_mock_template.py`*)
- **AC2** A mock passes when only its data block and title differ from the template (*Test: `test_mock_template.py`*)
- **AC3** A changed engine or a page without the data block fails with a clear line (*Test: `test_mock_template.py`*)
- **AC4** Each step needs journey, label, tip, new, and exactly one tap target (*Test: `test_mock_template.py`*)
- **AC5** The skill says: copy the template, change the data only (*Test: `check_consistency.py` in `tests/test_template.sh`*)
