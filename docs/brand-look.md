---
type: Guide
title: Brand look
description: How the kit takes your app icon and colours into the README hero, banners and diagrams.
---
![brand](assets/banners/brand.svg)

At onboarding the AI asks whether the app has an icon and a colour palette. The hero, banners and diagram colours then follow that look. It works with any AI tool that reads `AGENTS.md`.

## Where the colours come from

1. Your palette: `--brand-from` and `--brand-to`, or `SDD_BRAND_FROM` and `SDD_BRAND_TO`.
2. Else the icon (`.svg` or `.png`): the most vivid colours, no extra packages. Grey, white and black are ignored.
3. Else the kit pair, cyan and violet.

No palette and no icon yet? The AI offers three colour pairs and you pick one.

## Set it up

```
python3 scripts/setup/onboard.py --brand --icon assets/icon.svg --app-name "My App" --tagline "One line"
scripts/dev.sh banners
```

In a terminal, `onboard.py` asks the question itself. Without a terminal and without flags nothing changes.

| Setting in `.sdd/config.env` | Meaning |
|---|---|
| `SDD_BRAND_FROM`, `SDD_BRAND_TO` | gradient colours (hex), empty means picked from the icon |
| `SDD_BRAND_ICON` | icon path, `.svg` or `.png` (PNG: 8-bit, up to 1 megapixel) |
| `SDD_APP_NAME`, `SDD_TAGLINE` | name and line in the hero |
| `SDD_BRAND_CHIPS` | optional pills, `one\|two\|three` |

`scripts/generators/make_brand_hero.py` writes `docs/assets/banners/brand-hero.svg`; `--check` fails in CI when it is stale. Your own diagram generator calls `brand.resolve(ROOT).pair` to use the same two colours.

[Back to the README](../README.md)
