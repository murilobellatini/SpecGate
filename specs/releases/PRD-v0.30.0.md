---
type: PRD
title: PRD v0.30.0 Brand look from the app icon
description: Onboarding asks for the app icon and palette; hero, banners and diagrams use that look.
issue: 56
spec: SPEC-v0.30.0.md
version: 0.30.0
---
# PRD v0.30.0: Brand look from the app icon

**Issue:** #56. **SPEC:** [SPEC-v0.30.0](SPEC-v0.30.0.md).

**Problem:** FitGo made its README hero, banners and diagram colours by hand from its app icon. Every other repo gets the kit's cyan and violet.
**Goal:** onboarding asks whether the app has an icon and a palette. Colours come from the palette, else the icon, else the kit pair. One generator writes the hero; banners and diagram generators use the same colours. Any AI tool that reads AGENTS.md can run it.
