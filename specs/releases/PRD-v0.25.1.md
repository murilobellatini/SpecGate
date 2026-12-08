---
type: PRD
title: PRD v0.25.1 Plan agents by files
description: Tasks that share files become one agent before any agent starts.
issue: 42
spec: SPEC-v0.25.1.md
version: 0.25.1
---
# PRD v0.25.1: Plan agents by files

**Issue:** #42. **SPEC:** [SPEC-v0.25.1](SPEC-v0.25.1.md).

**Problem:** the overlap hook only catches a conflict when a second agent starts. The plan before spinning off agents did not look at files.
**Goal:** a plan step groups tasks that share files into one agent, so conflicts are avoided before any agent starts and the rest run in parallel. The hook blocks an agent that is not in the plan.
