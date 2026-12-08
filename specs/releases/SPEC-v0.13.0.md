---
type: SPEC
title: SPEC v0.13.0 Links in every move comment
description: Acceptance criteria for v0.13.0.
issue: 17
version: 0.13.0
prd: PRD-v0.13.0.md
---
# SPEC v0.13.0

**Issue:** #17. **PRD:** [PRD-v0.13.0](PRD-v0.13.0.md).

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Agent
    participant Move as board move
    participant Issue
    rect rgb(255, 243, 205)
    Agent->>Move: column, note, links
    Move->>Move: column needs PRD, SPEC, PR or files?
    Move->>Issue: comment ending with links
    end
```

- **AC1** A move comment ends with links from PRD to SPEC to PR to files (*Test: `test_comments_carry_links_high_to_low`*)
- **AC2** `board move` refuses a move without the links its column needs (*Test: `test_comments_carry_links_high_to_low`*)
