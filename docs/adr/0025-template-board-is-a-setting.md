---
type: ADR
title: 0025 The template board is a setting
description: Onboarding copies a board named in config, public by default, private when the owner chooses.
---
# 0025 The template board is a setting

**Status:** Superseded by 0030 | **Date:** 2026-12-08

## Context
Onboarding copied one hard-coded board, the owner's public one. A team or a private fork could not use its own, and the kit never said who decides a board's visibility. ADR 0006: the kit ships instructions, each repo keeps its identity.

## Decision
`SDD_TEMPLATE_BOARD` (`OWNER/NUMBER` or `none`) in `.sdd/config.env`, or `onboard.py --template-board`, names the board to copy. Empty means the kit's public board. A board `gh` cannot read means a build from scratch, with a note. The code never changes a board's visibility. Rejected: a second hard-coded private board, and making the existing board private from the kit.

## Consequences
- A private template works for anyone whose `gh` login can read it.
- Going public or private stays the owner's call, made by hand on GitHub.
