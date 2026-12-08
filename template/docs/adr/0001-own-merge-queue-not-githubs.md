---
type: ADR
title: 0001 Own merge queue, not GitHub's
---
# 0001 Own merge queue, not GitHub's

**Status:** Accepted | **Date:** 2026-12-03

## Context
GitHub's [merge queue ↗](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request-with-a-merge-queue) needs an organization-owned repo or Enterprise Cloud. A user-owned repo on the free plan cannot use it.

## Decision
`scripts/board/merge_queue.py` runs as the last step of CI: first in first out, one squash merge per run, conflicts and red PRs labelled `needs-fix` for an agent. Rejected: GitHub's queue (needs an organization), merging by hand (agents wait).

## Consequences
- Nothing but the `main` ruleset forces it: apply the ruleset (`docs/protect-main.md`).
- No merge trains; one PR is tested at a time.
- If the repo moves to an organization, replace it with GitHub's queue.
