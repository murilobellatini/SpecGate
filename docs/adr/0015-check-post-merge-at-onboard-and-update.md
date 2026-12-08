---
type: ADR
title: 0015 Check post-merge at onboard and update
description: Onboarding and update run the post-merge steps once and open one Critical issue when one fails.
---
# 0015 Check post-merge at onboard and update

**Status:** Accepted | **Date:** 2026-12-08

## Context
The post-merge hook only warns when the board sync or the branch cleanup fails, so a repo could run broken for weeks and nobody would know.

## Decision
`onboard` and `update` run `scripts/setup/check_post_merge.py` once. It checks the hook is installed, then runs the board sync and the branch cleanup as dry runs. A failure opens one Critical issue in the repo's own board, label `kit-check`, or comments on the one still open. The check only reads: a post-merge hook the repo had before stays in charge through `legacy_chain`. Rejected: an issue on every failed merge, which floods the board when the network or the rate limit is the cause.

## Consequences
- A broken setup shows on the board within one update.
- It costs about three GitHub calls per onboard or update.
- `update_kit.py` and this check share `file_once`, so there is one way to open a Critical issue.
