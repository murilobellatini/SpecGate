---
type: ADR
title: 0034 Mode names and autopilot
description: Mode names say how much you hand over, and autopilot stops at test.
---
# 0034 Mode names and autopilot

**Status:** Accepted | **Date:** 2026-12-27

## Context
The owner asked for new names (#93): copilot, build-spec, ship-small, batch-build, autopilot.

## Decision
Rename the three skills to match; keep the old phrases as triggers. Add `autopilot`, which stops at the test environment. Rejected: aliases as extra skill folders (two homes for one rule).

## Consequences
An update removes the old folders. A consumer who edited one must move the edit by hand.
