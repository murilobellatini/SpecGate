---
type: SPEC
title: SPEC v0.24.0 Post-merge check
description: Acceptance criteria for v0.24.0.
issue: 38
version: 0.24.0
prd: PRD-v0.24.0.md
---
# SPEC v0.24.0

**Issue:** #38. **PRD:** [PRD-v0.24.0](PRD-v0.24.0.md).

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Dev as Repo owner or agent
    participant Run as onboard or update
    participant Chk as check_post_merge
    participant Board as Repo board
    Dev->>Run: onboard or update
    rect rgb(210, 245, 220)
    Run->>Chk: run once at the end
    Chk->>Chk: hook installed? sync and cleanup dry runs
    alt a step fails
        Chk->>Board: one Critical issue, or a comment on the open one
    else all pass
        Chk-->>Run: nothing created
    end
    end
```

- **AC1** A wrong hooks path or a missing hook is reported (*Test: `test_post_merge_check`*)
- **AC2** The issue text lists every failure and the check before closing (*Test: `test_post_merge_check`*)
- **AC3** The check never changes the repo's own hook and always exits 0 (*Test: manual*)
- **AC4** An open `kit-check` issue gets a comment, not a second issue (*Test: manual*)
