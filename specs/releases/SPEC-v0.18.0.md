---
type: SPEC
title: SPEC v0.18.0 Every release needs a PR and filled fields
description: Acceptance criteria for v0.18.0.
issue: 22
version: 0.18.0
prd: PRD-v0.18.0.md
---
# SPEC v0.18.0

**Issue:** #22. **PRD:** [PRD-v0.18.0](PRD-v0.18.0.md).

No diagram: the change is in checks and scripts that the criteria below name.

- **AC1** CI fails a main commit that did not come by a PR (*Test: `test_main_only_changes_by_pull_request`*)
- **AC2** A card moves on only with the fields its column needs (*Test: `test_required_fields_grow_with_the_column`*)
