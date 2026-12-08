---
type: SPEC
title: SPEC v0.27.2 Clean obsolete branches
description: Acceptance criteria for v0.27.2.
issue: 50
version: 0.27.2
prd: PRD-v0.27.2.md
---
# SPEC v0.27.2

**Issue:** #50. **PRD:** [PRD-v0.27.2](PRD-v0.27.2.md).
**Files:** `template/scripts/board/clean_branches.py`, `template/CONSTITUTION.md`, `docs`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    participant Hook as pre-push, post-merge, CI
    participant Clean as clean_branches.py
    participant Git as git
    participant GH as GitHub
    Hook->>Clean: run
    Clean->>GH: one PR list call
    GH-->>Clean: merged, closed and open PRs
    rect rgb(210, 245, 220)
    Clean->>Git: for each branch with no open PR, is every changed file equal to main?
    Git-->>Clean: obsolete branches
    end
    Clean->>Git: delete them, local and remote, never main, current, worktree or open PR
```

- **AC1** A branch whose changed files match main is obsolete; one with unmerged work, a worktree or an open PR is kept (*Test: `test_changes_already_in_main_make_a_branch_obsolete`*)
- **AC2** The rule runs from the pre-push and post-merge hooks and from CI on main (*Test: manual*)
