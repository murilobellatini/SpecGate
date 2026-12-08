---
type: PRD
title: PRD v0.26.0 Cards list their files
description: A Files field on the card and an agent plan read from the board.
issue: 44
spec: SPEC-v0.26.0.md
version: 0.26.0
---
# PRD v0.26.0: Cards list their files

**Issue:** #44. **SPEC:** [SPEC-v0.26.0](SPEC-v0.26.0.md).

**Problem:** the agent plan took tasks typed by hand, and the files a card touches were not on the board.
**Goal:** a `Files` field is part of ready to build. `dev.sh agents` reads the In Development cards and groups cards that share files into one agent; a card with no files is estimated first. It works with any AI tool, and the docs say that only the blocking is Claude Code only.
