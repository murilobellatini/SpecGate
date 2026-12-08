---
type: PRD
title: PRD v0.20.0 Sequence diagrams where logic lives, tidy-up skill
description: The sequence-diagram check watches the logic folders, and a tidy-up skill keeps repos easy to scan.
issue: 28
spec: SPEC-v0.20.0.md
version: 0.20.0
---
# PRD v0.20.0: Sequence diagrams where logic lives, tidy-up skill

**Issue:** #28. **SPEC:** [SPEC-v0.20.0](SPEC-v0.20.0.md).

**Problem:** the diagram check only watched `src/`, so SpecGate's own scripts had no diagrams. Repos also drift into flat, long files and long docs.
**Goal:** a repo sets its logic folders and the check follows. A `tidy-up` skill groups code, folders and docs into clear layers, from time to time.
