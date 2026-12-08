---
type: ADR
title: 0001 Copier is the engine
---
# 0001 Copier is the engine

**Status:** Accepted | **Date:** 2026-12-03

## Context
We need a template that installs in one command and can be updated later without losing edits. Cookiecutter cannot update. Spec Kit and OpenSpec write specs but do not install a process.

## Decision
Use [Copier ↗](https://copier.readthedocs.io). Rejected: Cookiecutter (no update), a plain git template repo (no questions, no update), a custom installer (more to maintain).

## Consequences
- `copier update` merges new versions and keeps edits.
- Files the owner edits are listed in `_skip_if_exists`.
- Copier reads git HEAD, so template tests commit first.
