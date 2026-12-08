---
type: SPEC
title: SPEC v0.20.0 Sequence diagrams where logic lives, tidy-up skill
description: Acceptance criteria for v0.20.0.
issue: 28
version: 0.20.0
prd: PRD-v0.20.0.md
---
# SPEC v0.20.0

**Issue:** #28. **PRD:** [PRD-v0.20.0](PRD-v0.20.0.md).

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Dev
    participant CI
    participant Seq as check_sequence
    participant Cfg as config.env
    Dev->>CI: PR with code changes
    rect rgb(255, 243, 205)
    CI->>Seq: changed files
    Seq->>Cfg: SDD_LOGIC_DIRS
    Cfg-->>Seq: folders (default src)
    Seq->>Seq: code in those folders, diagram in a changed spec?
    end
    Seq-->>CI: ok or the fix
```

- **AC1** A code change in a logic folder needs a sequence diagram in a changed spec (*Test: `test_sequence_check_follows_the_logic_folders`*)
- **AC2** Tests and non-code files in a logic folder need none (*Test: `test_sequence_check_follows_the_logic_folders`*)
- **AC3** The tidy-up skill ships to repos and is listed in AGENTS.md and the skills page (*Test: `test_tidy_up_skill_ships`*)
