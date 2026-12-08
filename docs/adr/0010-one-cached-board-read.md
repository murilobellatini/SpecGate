---
type: ADR
title: 0010 One cached board read
description: One cached board read.
---
# 0010 One cached board read

**Status:** Accepted | **Date:** 2026-12-08

## Context
Every script read the whole board on its own, and a busy day hit the GitHub rate limit and stopped work.

## Decision
`scripts/lib/boardcache.py` keeps one board read for 60 seconds, and fields for 10 minutes. Writes drop the cache. A rate limit is waited out until the reset, with a message. `board clean` decides finished branches with one `gh pr list` call. Rejected: retrying at once, and calling the API in a loop.

## Consequences
- About 3 times fewer calls.
- A read can be up to a minute old, so writes drop it.
