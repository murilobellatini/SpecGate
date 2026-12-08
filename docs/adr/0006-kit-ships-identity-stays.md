---
type: ADR
title: 0006 The kit ships, each repo keeps its identity
---
# 0006 The kit ships, each repo keeps its identity

**Status:** Accepted | **Date:** 2026-12-08

## Context
Most of what we build here should reach every repo, but specgate's own story must not.

## Decision
Instructions and enforcement go to target repos. specgate's own README, hero, social card, install.sh, specs, ADRs and boards stay here. The split is written in `docs/kit-and-your-repo.md`. Rejected: shipping everything, shipping nothing.

## Consequences
- New features go into `template/` by default.
- specgate decides its own work with its own ADRs and PRDs.
