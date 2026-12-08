---
type: SPEC
title: SPEC v0.23.0 Kit updates and feedback to SpecGate
description: Acceptance criteria for v0.23.0.
issue: 36
version: 0.23.0
prd: PRD-v0.23.0.md
---
# SPEC v0.23.0

**Issue:** #36. **PRD:** [PRD-v0.23.0](PRD-v0.23.0.md).

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Dev as Repo owner or agent
    participant Upd as dev.sh update
    participant Kit as SpecGate on GitHub
    participant Rep as board report
    participant Board as SpecGate board
    Dev->>Upd: update
    rect rgb(255, 243, 205)
    Upd->>Upd: source is a local path? use the GitHub URL
    Upd->>Kit: copier update on a branch
    Upd->>Upd: adopt old releases, commits, docs, config keys
    end
    Dev->>Rep: title and body, when the kit is wrong
    rect rgb(210, 245, 220)
    Rep->>Kit: same issue exists? secret in the text?
    Rep->>Kit: new issue with kit version
    Kit-->>Board: sync adds it to Backlog
    end
```

- **AC1** `update` replaces a local kit source with the GitHub URL (*Test: `test_update_and_feedback`*)
- **AC2** Adopting appends missing config keys and fills the release and track start (*Test: `test_update_and_feedback`*)
- **AC3** `board report` refuses a secret or a security problem and adds the kit version (*Test: `test_update_and_feedback`*)
- **AC4** `sync_board` puts an open issue that is not on the board into Backlog (*Test: manual*)
- **AC6** Release notes need a lead and bullets, and link the full changelog (*Test: `test_release_notes_need_bullets`*)
- **AC7** The Estimate, Actual and Ratio fields are filled by `board effort` and required to move on (*Test: `test_required_fields_grow_with_the_column`*)
- **AC5** The kit-feedback skill ships, is on the skills page and has a See also line (*Test: `test_new_skills_ship`*)
