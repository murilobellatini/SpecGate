---
type: ADR
title: 0002 Enforce by code, not by prompts
---
# 0002 Enforce by code, not by prompts

**Status:** Accepted | **Date:** 2026-12-03

## Context
A rule written only in a prompt is a wish. Agents are fast and skip steps.

## Decision
Every rule gets a check that fails the git hook and CI. The constitution lists the check next to each rule. Rejected: rules in prompts only, review by hand.

## Consequences
- More scripts to keep, each small and tested.
- A rule with no check is not a rule.
