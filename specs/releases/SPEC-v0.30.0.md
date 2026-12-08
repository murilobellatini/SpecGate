---
type: SPEC
title: SPEC v0.30.0 Brand look from the app icon
description: Acceptance criteria for v0.30.0.
issue: 56
version: 0.30.0
prd: PRD-v0.30.0.md
---
# SPEC v0.30.0

**Issue:** #56. **PRD:** [PRD-v0.30.0](PRD-v0.30.0.md).
**Files:** `template/scripts/generators/brand.py`, `template/scripts/generators/make_brand_hero.py`, `template/scripts/generators/make_banners.py`, `template/scripts/setup/onboard.py`, `template/scripts/dev.sh`, `template/.sdd/config.env.jinja`, `template/tests/sdd/test_brand.py`, `docs/brand-look.md`.

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant Onboard as onboard.py
    participant Config as config.env
    participant Brand as brand.py
    participant Gen as hero and banner generators
    rect rgb(210, 245, 220)
    Onboard->>Owner: icon and palette?
    Owner-->>Onboard: icon path, colours, name, tagline
    Onboard->>Brand: resolve(palette, icon)
    Brand-->>Onboard: colour pair (palette, icon or default)
    Onboard->>Config: SDD_BRAND_*, SDD_APP_NAME, SDD_TAGLINE
    end
    Gen->>Brand: resolve()
    rect rgb(255, 245, 190)
    Brand->>Config: read palette and icon path
    Brand-->>Gen: colour pair
    end
    Gen-->>Owner: brand-hero.svg and banners
```

- **AC1** The pair is the explicit palette, else colours picked from the icon (SVG or PNG), else the kit default (*Test: `test_brand.py`*)
- **AC2** Grey, white and black are never picked; one hue still gives two colours (*Test: `test_brand.py`*)
- **AC3** An unreadable icon gives the default pair and a clear note (*Test: `test_brand.py`*)
- **AC4** Onboarding saves the flags, asks only in a terminal, and without either changes nothing (*Test: `test_brand.py`*)
- **AC5** `make_brand_hero.py` writes the hero with name, tagline, chips, version and colours; `--check` fails when stale (*Test: `test_brand.py`*)
- **AC6** Banners and the diagram generator read the same pair (*Test: `test_brand.py`*)
