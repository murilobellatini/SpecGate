---
type: SPEC
title: SPEC v0.41.1 Known bugs
description: Acceptance criteria for v0.41.1.
issue: 98
version: 0.41.1
prd: PRD-v0.41.1.md
---
# SPEC v0.41.1

**Issue:** #98. **PRD:** [PRD-v0.41.1](PRD-v0.41.1.md).
**Files:** `template/scripts/`, `template/.claude/skills/`, `template/tests/sdd/`, `.githooks/`, `scripts/generators/`, `tests/test_template.sh`, `docs/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

No new screen: fixes and docs only.

## Test strategy

The template test runs the real `update_kit.py` from v0.39.0 and from the last tag, then checks the update commit. Offline pytest covers the rest.

## Acceptance criteria

- **AC1** Given an update across the skill renames, then the update commit passes the kit files check (*Test: `test_template.sh`, `test_kit_files.py`*)
- **AC2** Given a `gh:` or local source, then the update starts from a clean tree (*Test: `test_update_kit.py`*)
- **AC3** Given the README and docs, then they claim no lock (*Test: `test_template.sh`*)
- **AC4** Given only tags are pushed, then no branch check runs (*Test: `test_local_gates.py`, `test_template.sh`*)
- **AC5** Given mixed commits, then the PR title is a `feat`, then a `fix` (*Test: `test_less_friction.py`*)
- **AC6** Given any kit skill, then it names no old skill, no `release/` branch and no missing network block (*Test: `test_skill_names.py`*)
- **AC7** Given the plugin only, then `spec` and `mock` say to build directly (*Test: `test_skill_names.py`*)
- **AC8** Given a consumer skill named `deliver`, then the kit tests pass (*Test: `test_template.sh`*)

## Tasks
- [x] Kit update
- [x] Gate wording
- [x] Hooks, PR title and skills
- [x] Version and changelog
