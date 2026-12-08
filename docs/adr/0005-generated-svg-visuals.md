---
type: ADR
title: 0005 Generated SVG visuals in one palette
---
# 0005 Generated SVG visuals in one palette

**Status:** Accepted | **Date:** 2026-12-08

## Context
Banners and diagrams must look professional, stay current and read on light and dark pages.

## Decision
Generate SVGs from code with one cyan and violet palette, boxes with their own dark fill and no page background. Version numbers come from `VERSION` and are checked. Rejected: hand-drawn images, background colours that clash with a theme.

## Consequences
- Visuals are reproducible and checked in CI.
- Repos can change banner colours and icons in config.
