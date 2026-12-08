---
type: PRD
title: PRD v0.29.0 Onboarding tested live, public or private template board
description: A live onboarding run fixed the board number, and the template board becomes a setting.
issue: 5
spec: SPEC-v0.29.0.md
version: 0.29.0
---
# PRD v0.29.0: Onboarding tested live, template board as a setting

**Issues:** #6 and #5. **SPEC:** [SPEC-v0.29.0](SPEC-v0.29.0.md).

**Problem:** onboarding was only tested with fakes. A live run on a private scratch repo showed the board was made as #5 while `config.env` kept 1, so every board script read the wrong board. The template board was also fixed to one public board.
**Goal:** onboarding writes the real board number, the README says it was verified live, and the owner can point the kit at a public or a private template board. Who makes a board public is the owner's decision, not the kit's.
