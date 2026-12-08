---
type: SPEC
title: SPEC v0.12.0 Typed data and updates on a branch
description: Acceptance criteria for v0.12.0.
issue: 14
version: 0.12.0
prd: PRD-v0.12.0.md
---
# SPEC v0.12.0

**Issue:** #14. **PRD:** [PRD-v0.12.0](PRD-v0.12.0.md).

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant Dev as dev.sh update
    participant Git
    participant Board
    rect rgb(210, 245, 220)
    Owner->>Dev: update
    Dev->>Git: new branch, copier update
    Git-->>Dev: clash markers
    Dev->>Board: Critical issue
    end
    Board-->>Owner: first card to read
```

- **AC1** Python code uses data classes, Literal and tuple constants, checked with a baseline (*Test: manual*)
- **AC2** A kit update runs on a branch and a clash opens a Critical issue (*Test: manual*)
