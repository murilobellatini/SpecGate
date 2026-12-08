---
type: ADR
title: 0022 Obsolete branches go by content
description: A branch whose changes are already in main is deleted, even with no pull request.
---
# 0022 Obsolete branches go by content

**Status:** Accepted | **Date:** 2026-12-08

## Context
The cleanup judged a branch only by its pull request. A branch with no PR, such as one an agent made in a worktree and whose commit was cherry-picked, stayed forever, and `git branch -d` refuses it after a squash.

## Decision
`board clean` also treats a branch as obsolete when every file it changed has the content of main. That holds after a squash merge or a cherry-pick. It never touches main, the current branch, a branch in a worktree or a branch with an open PR. The rule uses local git only, so the pre-push and post-merge hooks apply it, and CI applies it to remote branches on main. Rejected: a time limit, which deletes live work, and `git branch --merged`, which misses squash merges.

## Consequences
- The branch list shows only work in progress.
- A branch whose files changed again in main is kept, which is safe.
