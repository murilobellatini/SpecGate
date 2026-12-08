---
type: SPEC
title: SPEC v0.19.0 Fewer GitHub calls, always document
description: Acceptance criteria for v0.19.0.
issue: 24
version: 0.19.0
prd: PRD-v0.19.0.md
---
# SPEC v0.19.0

**Issue:** #24. **PRD:** [PRD-v0.19.0](PRD-v0.19.0.md).

No diagram: the change is in checks and scripts that the criteria below name.

- **AC1** One cached board read is shared by every script and a rate limit is waited out (*Test: `test_board_read_is_cached_and_the_limit_is_recognised`*)
- **AC2** Finished branches are deleted, local and remote (*Test: manual*)
- **AC3** Onboarding an existing repo sets old docs, releases and commits aside (*Test: `test_existing_repo_fixes`*)
- **AC4** feat and fix PRs always carry a PRD and SPEC, and a feat records an ADR (*Test: `test_existing_repo_fixes`*)
