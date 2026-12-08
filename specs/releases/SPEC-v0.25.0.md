---
type: SPEC
title: SPEC v0.25.0 Overlapping work goes to the running agent
description: Acceptance criteria for v0.25.0.
issue: 40
version: 0.25.0
prd: PRD-v0.25.0.md
---
# SPEC v0.25.0

**Issue:** #40. **PRD:** [PRD-v0.25.0](PRD-v0.25.0.md).
**Files:** `template/scripts/agent`, `template/.claude`, `template/CONSTITUTION.md`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Main as Main agent
    participant Hook as agent_overlap
    participant A as Running agent
    participant B as New task
    Main->>Hook: start an agent, Files: x
    rect rgb(210, 245, 220)
    alt x overlaps a running agent
        Hook-->>Main: blocked, send it to A
        Main->>A: SendMessage with the new task
        A->>A: both changes in one worktree, merged by A
    else no overlap
        Hook->>B: runs in its own worktree
    end
    end
```

- **AC1** The `Files:` line is read as paths, and a folder overlaps the files inside it (*Test: `test_files_line_and_overlap`*)
- **AC2** An overlapping agent is blocked and told whom to message; a disjoint one runs; a stopped agent frees its files (*Test: `test_overlapping_agent_is_sent_to_the_running_one`*)
- **AC3** An entry older than two hours never blocks (*Test: `test_old_entries_expire`*)
