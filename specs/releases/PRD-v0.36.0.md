---
type: PRD
title: PRD v0.36.0 Six backlog fixes
description: Safer pushes and releases, plus clearer design, speed and brand rules.
issue: 71
spec: SPEC-v0.36.0.md
version: 0.36.0
---
# PRD v0.36.0: Six backlog fixes

**Issues:** #71, #72, #73, #74, #79, #55. **SPEC:** [SPEC-v0.36.0](SPEC-v0.36.0.md).

**Who benefits:** every repo that uses the kit.
**Problem:** a push can damage the real repo, a backup tag breaks release notes, and design, speed and brand asks are missing.
**Goal:** 6 open issues closed in one release.
**Non-goals:** a custom architecture diagram (the kit has no such generator), the social preview (#9).

## Tasks
- [x] Tests never see the hook's git variables (#71)
- [x] Release notes skip tags that are not versions (#74)
- [x] Design rules: least text, reuse (#79)
- [x] Design review of mocks (#72)
- [x] Finish fast rules (#73)
- [x] Own logo and background colours; `Files:` keeps a leading dot (#55)
