---
type: ADR
title: 0026 Brand look from the app icon
description: One colour pair, from the owner's palette, else the app icon, else the kit default, shared by hero, banners and diagrams.
---
# 0026 Brand look from the app icon

**Status:** Accepted | **Date:** 2026-12-08

## Context
FitGo built its hero and banner colours by hand from its app icon. Every repo has its own look (ADR 0006), but the kit only offered two config colours and no way to start from an icon.

## Decision
One module, `scripts/generators/brand.py`, resolves the pair: the owner's palette (flags or `SDD_BRAND_FROM/TO`), else vivid colours picked from `SDD_BRAND_ICON` (`.svg` colours or a PNG read with the standard library), else the kit's cyan and violet. Onboarding asks about icon and palette, in a terminal or through the AI, and saves the answers. `make_brand_hero.py` and `make_banners.py` use it; diagram generators call it too. Rejected: Pillow (a new dependency for every repo), asking only in a terminal.

## Consequences
- A PNG icon must be 8-bit and up to 1 megapixel, else the kit says so and uses the default.
- The copier palette questions now default to empty, so "explicit palette" is a real choice.
- Without a terminal and without flags, onboarding changes nothing.
