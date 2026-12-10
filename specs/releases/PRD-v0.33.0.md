---
type: PRD
title: PRD v0.33.0 One template for clickable mocks
description: The mock skill copies one template and a check keeps every mock on it.
issue: 66
spec: SPEC-v0.33.0.md
version: 0.33.0
---
# PRD v0.33.0: One template for clickable mocks

**Issue:** #66. **SPEC:** [SPEC-v0.33.0](SPEC-v0.33.0.md).

**Problem:** the mock skill only said to build a clickable page, so every mock came out different. The FitGo two-tabs mock is the look the owner wants every time.
**Goal:** the kit ships that page as a template. The skill copies it and changes only the data. A check fails a mock that does not use it. Any AI tool that reads AGENTS.md can follow it.
