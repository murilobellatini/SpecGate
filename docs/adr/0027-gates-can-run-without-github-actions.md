---
type: ADR
title: 0027 Gates can run without GitHub Actions
description: A copier option turns the workflows off; the hooks, the queue and the release run on the owner's machine.
---
# 0027 Gates can run without GitHub Actions

**Status:** Accepted | **Date:** 2026-12-09

## Context
Actions minutes are paid, about 2000 a month on a free plan. They only matter when a team shares the repo. A solo owner already runs every check in the pre-push hook.

## Decision
A copier option `github_actions`, yes by default. No leaves out the workflow files and sets `SDD_GITHUB_ACTIONS=false`. The pre-push hook then runs the pull request checks, the merge queue treats no checks as green, and the post-merge hook tags and publishes the release with `gh`. `gh` and the board stay in use. Rejected: removing the workflows by hand, because a kit update would bring them back.

## Consequences
- A solo repo spends no paid minutes.
- A hook only guards the machine it runs on, so teams keep Actions on.
