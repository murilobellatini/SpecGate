---
type: SPEC
title: SPEC v0.36.0 Six backlog fixes
description: Acceptance criteria for v0.36.0.
issue: 71
version: 0.36.0
prd: PRD-v0.36.0.md
---
# SPEC v0.36.0

**Issue:** #71 (also #72, #73, #74, #79, #55). **PRD:** [PRD-v0.36.0](PRD-v0.36.0.md).
**Files:** `template/`, `specs/`, `docs/adr/`, `docs/assets/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

A banner keeps its title and subtitle; your logo replaces the hexagon mark. No new screen.

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant Hook as pre-push
    participant Tests
    Owner->>Hook: git push
    rect rgb(255, 243, 205)
    Hook->>Tests: run without the hook's git variables
    end
    rect rgb(210, 245, 220)
    Tests->>Tests: conftest removes GIT_ variables
    end
```

## Test strategy

Offline pytest. Skill and constitution wording is checked by reading.

## Acceptance criteria

- **AC1** Given GIT_ variables from a hook, when the tests load, then they are removed (*Test: `test_git_env.py::test_git_variables_are_cleared`*)
- **AC2** Given a tag that is not a version, then release notes ignore it (*Test: `test_semver.py::test_release_tags_skip_other_tags`*)
- **AC3** Given an icon in the config, then banners show it and tint the background (*Test: `test_brand.py::test_banner_shows_own_logo_and_tinted_background`*)
- **AC4** Given a `Files:` line naming a dot folder, then the dot is kept (*Test: `test_agent_overlap.py::test_files_line_keeps_leading_dot`*)
- **AC5** The constitution, mock, spec and agile-delivery skills carry the new rules (*Test: manual read*)
