---
type: ADR
title: 0020 Two visuals from one generator
description: The architecture and the delivery loop are drawn by one script and checked for staleness in CI.
---
# 0020 Two visuals from one generator

**Status:** Accepted | **Date:** 2026-12-08

## Context
The README explained the flow with one older diagram. It showed no architecture, no one acting (you or the AI), no gates and no tests, and it was drawn by hand.

## Decision
`scripts/generators/make_diagrams.py` writes `architecture.svg` and `delivery-loop.svg` from one palette, one icon set and one grid, with no background, so they read on light and dark pages. The cards carry their own fill. Each step carries a YOU or AI pin, the three gates are marked, and a band shows what green looks like (criterion, test, release). `--check` fails CI when a committed SVG is stale, like `make_visuals.py`. Rejected: hand-edited SVGs, which drift, and a PNG export, which does not scale.

## Consequences
- One place to restyle every diagram.
- Both visuals show who acts and where the gates are, so a reader sees the process at a glance.
