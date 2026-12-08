---
type: Guide
title: Traceability
description: Criterion, test and release in one matrix.
---
![traceability](assets/banners/traceability.svg)

`scripts/dev.sh trace` writes `docs/traceability.md`. It lists every acceptance criterion with its test and its release.

![traceability](assets/diagrams/traceability.svg)

| Release | Criterion | Test | Status |
|---|---|---|---|
| v0.1.0 | AC1 | `test_approvals::test_quote_must_be_owner_words` | pass |
| v0.2.0 | AC1 | `test_approvals::test_manual_mode_flags_an_agent_mover` | pass |
| v0.2.0 | AC2 | `manual` | manual |

A criterion that names no test, or a test that does not exist, fails the push and CI.

[Back to the README](../README.md)
