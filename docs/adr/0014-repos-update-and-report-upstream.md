---
type: ADR
title: 0014 Repos update and report upstream
description: A repo updates the kit from GitHub and reports kit problems as issues on SpecGate.
---
# 0014 Repos update and report upstream

**Status:** Accepted | **Date:** 2026-12-08

## Context
A repo that adopted the kit early could not update cleanly, and a problem found in a repo reached SpecGate only through chat.

## Decision
`dev.sh update` points the kit source at the GitHub URL, runs the update on a branch (ADR 0007) and then sets aside what an older repo cannot satisfy. `dev.sh board report` opens a public issue on SpecGate with the kit version, after a search for a duplicate and a check for secrets. A security problem goes to the private advisory. The skill `kit-feedback` holds the steps, and `board sync` puts any new issue in Backlog. Rejected: a private channel, and asking the owner to relay each problem.

## Consequences
- Fixes reach every repo through the next update.
- Issues are public, so the text must hold no private data.
