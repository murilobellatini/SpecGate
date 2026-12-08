---
type: SPEC
title: SPEC v0.25.1 Plan agents by files
description: Acceptance criteria for v0.25.1.
issue: 42
version: 0.25.1
prd: PRD-v0.25.1.md
---
# SPEC v0.25.1

**Issue:** #42. **PRD:** [PRD-v0.25.1](PRD-v0.25.1.md).
**Files:** `template/scripts/agent`, `template/CONSTITUTION.md`, `template/.claude/skills/worktree`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Main as Main agent
    participant Plan as dev.sh agents
    participant Hook as agent_overlap
    participant Ag as Sub-agents
    Main->>Plan: tasks and their files
    rect rgb(210, 245, 220)
    Plan-->>Main: one agent per group of tasks that share files
    end
    Main->>Hook: start each agent
    rect rgb(210, 245, 220)
    Hook->>Hook: files inside one planned group?
    end
    Hook->>Ag: runs, or blocked with no plan or outside it
```

- **AC1** Tasks that share a path, even through a third task, become one agent; the others stay apart (*Test: `test_plan_groups_tasks_that_share_files`*)
- **AC2** An agent with no plan, or with files that are not one planned group, is blocked when it starts (*Test: `test_agent_outside_the_plan_is_blocked`*)
