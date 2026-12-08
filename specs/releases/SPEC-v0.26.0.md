---
type: SPEC
title: SPEC v0.26.0 Cards list their files
description: Acceptance criteria for v0.26.0.
issue: 44
version: 0.26.0
prd: PRD-v0.26.0.md
---
# SPEC v0.26.0

**Issue:** #44. **PRD:** [PRD-v0.26.0](PRD-v0.26.0.md).
**Files:** `template/scripts/agent`, `template/scripts/board/fields.py`, `template/scripts/setup`, `template/CONSTITUTION.md`, `docs`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Main as Main agent
    participant Plan as dev.sh agents
    participant Board as Board cards
    participant Spec as SPEC
    Main->>Plan: plan the agents
    rect rgb(210, 245, 220)
    Plan->>Board: In Development cards and their Files
    alt a card has no Files
        Plan->>Spec: read its Files line
        alt the SPEC has none
            Plan-->>Main: estimate the files first
        else
            Plan->>Board: write Files
        end
    end
    Plan-->>Main: one agent per group of cards that share files
    end
```

- **AC1** A card needs `Files` to enter In Development (*Test: `test_required_fields_grow_with_the_column`*)
- **AC2** Cards that share files become one agent; a card with no files takes its SPEC's line, or must be estimated (*Test: `test_cards_are_planned_from_their_files`*)
- **AC3** Tasks that share a path become one agent (*Test: `test_plan_groups_tasks_that_share_files`*)
- **AC4** `update` adds the Files field to an older board (*Test: manual*)
