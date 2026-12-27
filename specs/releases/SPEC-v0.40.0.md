---
type: SPEC
title: SPEC v0.40.0 Backlog skills
description: Acceptance criteria for v0.40.0.
issue: 93
version: 0.40.0
prd: PRD-v0.40.0.md
---
# SPEC v0.40.0

**Issue:** #93. **PRD:** [PRD-v0.40.0](PRD-v0.40.0.md).
**Files:** `template/.claude/skills/`, `template/docs/`, `docs/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

No new screen: skills and docs only.

## Flow

Green is new.

```mermaid
flowchart LR
  A[Owner gives a goal] --> B[autopilot]:::new
  B --> C[Agents build and test]
  C --> D[Test environment]
  classDef new fill:#c8f3d6,stroke:#1c9b5a
```

## Test strategy

The template test builds a sample repo per language and runs its checks. Offline pytest for the skill names.

## Acceptance criteria

- **AC1** Given a new repo, then the new and renamed skills ship and the old names do not (*Test: `test_skill_names.py::test_new_and_renamed_skills_ship`*)
- **AC2** Given the modes page, then it names all five modes (*Test: `test_skill_names.py::test_modes_page_names_every_mode`*)
