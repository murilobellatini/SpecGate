---
type: ADR
title: 0033 Mock overview first
description: Every clickable mock opens with one picture of the idea, and the check enforces it.
---
# 0033 Mock overview first

**Status:** Accepted | **Date:** 2026-12-15

## Context
A mock opened on app screens or a wall of text, so the owner could not tell the idea from the app UI.

## Decision
The first screen of every clickable mock is one overview picture (consumer, new thing, result, legend), at most 90 words, inside the mock HTML. `check_mock.py` fails a mock without it. Rejected: a separate diagram file, because it gets lost.

## Consequences
- Older mocks fail the check until they are regenerated from the template.
