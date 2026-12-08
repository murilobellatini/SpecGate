---
type: SPEC
title: SPEC v0.29.0 Onboarding tested live, public or private template board
description: Acceptance criteria for v0.29.0.
issue: 5
version: 0.29.0
prd: PRD-v0.29.0.md
---
# SPEC v0.29.0

**Issues:** #6 and #5. **PRD:** [PRD-v0.29.0](PRD-v0.29.0.md).
**Files:** `template/scripts/setup/onboard.py`, `template/scripts/lib/sddconfig.py`, `template/.sdd/config.env.jinja`, `template/tests/sdd/test_onboard.py`, `docs/install.md`, `README.md`.

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant Onboard as onboard.py
    participant Config as config.env
    participant GH as GitHub
    Owner->>Onboard: run, maybe --template-board
    rect rgb(255, 245, 190)
    Onboard->>Config: SDD_TEMPLATE_BOARD
    alt flag, config or public default is readable
        Onboard->>GH: project copy (public or private template)
    else none or unreadable
        Onboard->>GH: project create from scratch
    end
    end
    rect rgb(210, 245, 220)
    GH-->>Onboard: board number
    Onboard->>Config: write SDD_PROJECT_NUMBER
    end
    Onboard->>GH: columns, fields, labels
```

Out of scope: the visibility of any existing board. The owner decides that on GitHub; the kit never changes it.

- **AC1** The real board number is written to `.sdd/config.env`, and a second run changes nothing (*Test: `test_onboard.py`*)
- **AC2** The template board comes from the flag, else `SDD_TEMPLATE_BOARD`, else the public kit board; `none` means no template (*Test: `test_onboard.py`*)
- **AC3** A malformed board text stops with a message (*Test: `test_onboard.py`*)
- **AC4** A template that cannot be read gives a board from scratch (*Test: `test_onboard.py`*)
- **AC5** A live run on a private scratch repo made the board, six columns, fields and labels, and a rerun changed nothing (*Test: manual run, noted in the README*)
