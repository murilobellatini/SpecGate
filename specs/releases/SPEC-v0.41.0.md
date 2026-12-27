---
type: SPEC
title: SPEC v0.41.0 Try the skills
description: Acceptance criteria for v0.41.0.
issue: 95
version: 0.41.0
prd: PRD-v0.41.0.md
---
# SPEC v0.41.0

**Issue:** #95. **PRD:** [PRD-v0.41.0](PRD-v0.41.0.md).
**Files:** `.claude-plugin/`, `template/.claude/skills/`, `template/tests/sdd/`, `tests/test_template.sh`, `docs/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

No new screen: skills and docs only.

## Flow

Green is new.

```mermaid
flowchart LR
  A[Newcomer] --> B[Plugin: five skills]:::new
  B --> C[install.sh: gates]
  C --> D[Build]
  D --> E[verify]:::new
  classDef new fill:#c8f3d6,stroke:#1c9b5a
```

## Test strategy

The template test builds sample repos and updates one from the last release tag. Offline pytest reads the skills. The plugin install was tried by hand in a throwaway config folder.

## Acceptance criteria

- **AC1** Given a repo made from the last release, when it updates to this one, then the version changes with no conflicts (*Test: `test_template.sh`*)
- **AC2** Given the marketplace file, then it lists exactly five skills that exist (*Test: `test_template.sh`*)
- **AC3** Given no kit, then `decide`, `mock` and `spec` say how to work (*Test: `test_skill_names.py::test_five_skills_work_without_the_kit`*)
- **AC4** Given a built change, then `verify` gives met, not met or cannot tell and edits nothing (*Test: `test_skill_names.py::test_verify_skill_is_read_only_and_has_three_verdicts`*)
- **AC5** Given an unclear ask, then `spec` asks at most 3 questions or writes the assumption (*Test: `test_skill_names.py::test_spec_skill_clarifies_with_a_limit`*)
- **AC6** Given a release, then `close` updates "How it works today", creating it if missing (*Test: `test_skill_names.py::test_close_skill_keeps_the_living_spec`*)
- **AC7** Given a new repo, then `specs/SPEC.md` has that section (*Test: `test_template.sh`*)
- **AC8** Given any kit skill, then its name matches its folder and it has a description (*Test: `test_skill_names.py::test_skill_front_matter_names_the_folder`*)
- **AC9** Given a "See also" line, then the skills it names exist (*Test: `test_skill_names.py::test_see_also_names_existing_skills`*)
- **AC10** Given an autopilot run, then the report includes the effort table (*Test: `test_skill_names.py::test_autopilot_reports_effort`*)

## Tasks
- [x] Update test
- [x] Plugin and docs
- [x] Skills and lint
- [x] Version, changelog, ADR
