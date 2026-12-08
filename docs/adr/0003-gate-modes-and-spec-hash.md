---
type: ADR
title: 0003 Gate modes and approval tied to a spec hash
---
# 0003 Gate modes and approval tied to a spec hash

**Status:** Accepted | **Date:** 2026-12-04

## Context
The owner wants the agent to move cards while they only confirm in chat, but some teams want only humans to move cards.

## Decision
Three modes: `chat` (agent records the owner's words and a hash of the spec files, then moves the card), `manual` (only the owner moves cards), `off`. An edited spec needs a new yes. Rejected: one fixed mode, approval without a hash.

## Consequences
- In `chat` mode the approval is a recorded quote, not a lock. The FAQ says so.
- The mode is one line in `.sdd/config.env`.
