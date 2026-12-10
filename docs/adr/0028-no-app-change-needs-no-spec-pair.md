---
type: ADR
title: 0028 No app change needs no spec pair
description: A feat or fix PR that changes no app file may skip the PRD and SPEC; the changed files decide.
---
# 0028 No app change needs no spec pair

**Status:** Accepted | **Date:** 2026-12-10

## Context
A release with no app change took about ten failed pushes. Feat and fix PRs always needed a PRD and a SPEC, even for settings or docs.

## Decision
A feat or fix PR may say `No PRD: <why>` when no changed file sits under `SDD_CODE_DIRS` or `SDD_LOGIC_DIRS` (the kit's own `tests/sdd` does not count). It also needs a `Skipped:` line, so the card gets the Skipped flag. A CHANGELOG entry with `No app change: <why>` needs no PRD or SPEC. The check reads the files, so the agent cannot waive an app change. Rejected: a waiver the agent decides alone, because it would hide real work.

## Consequences
- Settings and docs releases ship with fewer files and fewer failed pushes.
- Every waiver stays visible on the card, in the PR and in the CHANGELOG.
