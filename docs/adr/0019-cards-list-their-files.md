---
type: ADR
title: 0019 Cards list their files
description: A Files field on the card is part of ready to build, and the agent plan reads it from the board.
---
# 0019 Cards list their files

**Status:** Accepted | **Date:** 2026-12-08

## Context
ADR 0018 plans agents from tasks typed by hand. The board holds the real list of work, and the files each card touches were nowhere on it.

## Decision
A card has a `Files` field, required for In Development, filled from the SPEC's `Files:` line or estimated. `scripts/dev.sh agents` reads the In Development cards, groups cards that share files into one agent, and saves the plan. The field and the command work with any AI tool. The blocking hook stays a Claude Code extra, and the docs say so. Rejected: a Claude-only plan, because other tools would lose it.

## Consequences
- Conflicts are planned away before agents start, in every tool.
- One more field to fill; a wrong estimate is caught by the hook on Claude Code only.
