---
type: ADR
title: 0021 Every visual has a lead-in sentence
description: A diagram always comes with one plain sentence that says what it shows.
---
# 0021 Every visual has a lead-in sentence

**Status:** Accepted | **Date:** 2026-12-08

## Context
The two visuals of 0.27.0 shipped with no text, so a reader had to guess what they show and how to read the YOU and AI pins.

## Decision
Every diagram in the README and the docs has one plain sentence before it: what it shows and how to read it. The `visual-docs` skill asks for it, so target repos get the rule too. Rejected: long captions, which push the README over its word cap.

## Consequences
- A reader gets the point before looking at the picture.
- The README spends about 25 more words, paid for by a shorter table.
