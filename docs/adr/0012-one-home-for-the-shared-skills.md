---
type: ADR
title: 0012 One home for the shared skills
description: The shared skills live in template/.claude/skills and SpecGate links them into its own folder.
---
# 0012 One home for the shared skills

**Status:** Accepted | **Date:** 2026-12-08

## Context
Skills are the owner's know-how. Copies in several places drift apart, and SpecGate's own agent did not see the skills it ships.

## Decision
The shared skills live once, in `template/.claude/skills`, and ship to every repo. SpecGate's own `.claude/skills` is one symlink to that folder, so the skills are never copied. The four templated skills (`.jinja`) show there as templates. A new skill is added there, named in AGENTS.md and the skills page, and counted in the docs. Rejected: copies in each place, and a second skills repo.

## Consequences
- One edit reaches SpecGate and every repo.
- The four templated skills are not loaded as skills in SpecGate itself.
