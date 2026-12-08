---
type: SPEC
title: SPEC v0.17.0 Merge after the owner's yes
description: Acceptance criteria for v0.17.0.
issue: 21
version: 0.17.0
prd: PRD-v0.17.0.md
---
# SPEC v0.17.0

**Issue:** #21. **PRD:** [PRD-v0.17.0](PRD-v0.17.0.md).

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant Sync as sync_board
    participant Queue as merge_queue
    participant PR
    rect rgb(210, 245, 220)
    Sync->>Sync: ready PR, card to Acceptance
    Owner->>Sync: yes, card to Done
    Sync->>Queue: run
    Queue->>PR: squash merge when green
    end
```

- **AC1** With gates on, a ready PR waits in Acceptance and Done merges it (*Test: `test_gated_pr_waits_in_acceptance_then_merges_from_done`*)
- **AC2** With gates off, a green PR merges by itself (*Test: `test_gated_pr_waits_in_acceptance_then_merges_from_done`*)
