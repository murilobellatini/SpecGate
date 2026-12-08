---
type: ADR
title: 0009 Every release needs a PR and the owner's yes
description: Every release needs a PR and the owner's yes.
---
# 0009 Every release needs a PR and the owner's yes

**Status:** Accepted | **Date:** 2026-12-08

## Context
Direct pushes to main hide work, and a green PR that merges alone skips the owner's acceptance.

## Decision
Main changes only by a pull request, squashed with `(#n)` in the title. The pre-push hook opens a draft PR, CI refuses a main commit without a PR, and the ruleset needs a green check. With gates on, a ready PR waits in Acceptance and Done merges it. With gates off, a green PR merges by itself. Batching several issues in one PR is fine. Rejected: an Action that opens PRs, which needs a repo setting.

## Consequences
- Every release has a PR, an issue and a trail.
- The owner's yes is the merge.
- A repo needs the ruleset applied once.
