---
type: PRD
title: PRD v0.20.1 Fix YAML in front matter
description: GitHub showed a YAML error on files whose description holds a colon.
issue: 30
spec: SPEC-v0.20.1.md
version: 0.20.1
---
# PRD v0.20.1: Fix YAML in front matter

**Issue:** #30. **SPEC:** [SPEC-v0.20.1](SPEC-v0.20.1.md).

**Problem:** a description such as `Use it: now` is not valid YAML. GitHub shows an error, and tools may skip the skill.
**Goal:** every front matter is valid YAML, checked by code, with an automatic fix.
