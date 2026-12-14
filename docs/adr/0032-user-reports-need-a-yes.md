---
type: ADR
title: 0032 User reports need a yes
description: Reports are scrubbed, shown, and sent only with the code of that exact text.
---
# 0032 User reports need a yes

**Status:** Accepted | **Date:** 2026-12-14

## Context
Users need to report to a public repo without leaking private info.

## Decision
Extend `board report`: scrub, preview, send with a code of the exact text. People with no account use a Google Form the owner publishes by hand. Rejected: a hosted server, posting form text unread.

## Consequences
- The code ties a yes to the text; it cannot prove a human gave it, so the skill and constitution forbid sending without one.
- Scrubbing does not catch every name.
- v0.38.0: with no GitHub account, the yes posts to the web form; the owner still reads it first.
