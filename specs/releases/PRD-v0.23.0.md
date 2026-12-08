---
type: PRD
title: PRD v0.23.0 Kit updates and feedback to SpecGate
description: A repo updates the kit by itself and reports kit problems upstream with a skill.
issue: 36
spec: SPEC-v0.23.0.md
version: 0.23.0
---
# PRD v0.23.0: Kit updates and feedback to SpecGate

**Issue:** #36. **SPEC:** [SPEC-v0.23.0](SPEC-v0.23.0.md).

**Problem:** an older repo such as FitGo could not update cleanly: the kit source was a local path, new config keys were missing, and old releases and commits failed the new checks. A repo also had no way to tell SpecGate about a problem.
**Problem:** the Estimate, Actual and Ratio fields stayed empty on cards.
**Goal:** those fields are filled by code and required. `dev.sh update` works from any machine and sets old work aside. Release notes read like a changelog: a lead and bullets, with a link to the full one. A `kit-feedback` skill and `board report` open an issue on SpecGate, and sync puts new issues in Backlog.
