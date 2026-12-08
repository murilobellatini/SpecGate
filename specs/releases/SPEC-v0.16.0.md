---
type: SPEC
title: SPEC v0.16.0 Pull requests and release lists
description: Acceptance criteria for v0.16.0.
issue: 20
version: 0.16.0
prd: PRD-v0.16.0.md
---
# SPEC v0.16.0

**Issue:** #20. **PRD:** [PRD-v0.16.0](PRD-v0.16.0.md).

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Dev
    participant Hook as pre-push
    participant GitHub
    rect rgb(210, 245, 220)
    Dev->>Hook: push a branch
    Hook->>GitHub: draft PR with Closes #n
    end
```

- **AC1** Every branch gets a pull request (*Test: `test_pr_enforcement_files_ship_together`*)
- **AC2** Release notes list the issues and PRs as links (*Test: manual*)
