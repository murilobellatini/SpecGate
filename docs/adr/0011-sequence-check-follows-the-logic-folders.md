---
type: ADR
title: 0011 The sequence check follows the logic folders
description: Each repo says where its logic lives, and a tidy-up skill keeps it readable.
---
# 0011 The sequence check follows the logic folders

**Status:** Accepted | **Date:** 2026-12-08

## Context
The diagram check only watched `src/`. SpecGate keeps its logic in scripts, so its changes were never drawn. Repos also grow flat folders and long files that are hard to scan.

## Decision
`SDD_LOGIC_DIRS` in `.sdd/config.env` names the folders (default `src`). The check watches code files there, not tests. A `tidy-up` skill, next to `visual-docs`, groups code, folders and docs into layers with an index per folder and no behaviour change. Rejected: watching every folder, and a separate tidy-up tool.

## Consequences
- SpecGate's own flows are drawn.
- Repos choose their logic folders once.
- Tidy-ups stay small refactor PRs.
