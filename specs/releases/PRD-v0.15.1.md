---
type: PRD
title: PRD v0.15.1 Baselines at onboarding
description: CI failed on a fresh repo because the baselines did not exist yet.
issue: 8
spec: SPEC-v0.15.1.md
version: 0.15.1
---
# PRD v0.15.1: Baselines at onboarding

**Issue:** #8 (written after the fact, from the changelog). **SPEC:** [SPEC-v0.15.1](SPEC-v0.15.1.md).

**Problem:** CI failed on a fresh repo because the baselines did not exist yet.
**Goal:** Baselines for old code are written at onboarding, so a fresh repo's CI passes and an adopting repo keeps its old findings on a list that only shrinks.
