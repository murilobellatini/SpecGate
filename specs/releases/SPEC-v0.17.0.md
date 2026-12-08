---
type: SPEC
title: SPEC v0.17.0 Merge after the owner's yes
description: Acceptance criteria for v0.17.0.
issue: 21
version: 0.17.0
prd: PRD-v0.17.0.md
---
# SPEC v0.17.0

**Issue:** #21. **PRD:** [PRD-v0.17.0](PRD-v0.17.0.md).

No diagram: the change is in checks and scripts that the criteria below name.

- **AC1** With gates on, a ready PR waits in Acceptance and Done merges it (*Test: `test_gated_pr_waits_in_acceptance_then_merges_from_done`*)
- **AC2** With gates off, a green PR merges by itself (*Test: `test_gated_pr_waits_in_acceptance_then_merges_from_done`*)
