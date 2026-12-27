---
type: ADR
title: 0035 Skills also ship as a plugin
description: Five skills install as a Claude Code plugin, from the template folder, with no copies.
---
# 0035 Skills also ship as a plugin

**Status:** Accepted | **Date:** 2026-12-27 | **Issue:** #95

## Context
Trying SpecGate needed Python, `gh`, Copier and a board before any value.

## Decision
A marketplace file at the repo root points at `template/.claude/skills` and lists five skills that work alone. Rejected: a copy in a plugin folder (two homes for one rule), a light install mode (more paths to test), all skills (most need the board).

## Consequences
- Claude Code only, and no gates.
- The plugin download also holds the other skill folders; they are not loaded.
- The five skills must keep working without the kit.
