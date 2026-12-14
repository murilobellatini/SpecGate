#!/usr/bin/env python3
"""Write the section banners (docs/assets/banners/) from banners.json and VERSION. No dependencies.

Usage: python scripts/generators/make_banners.py [--check]
--check fails when a banner is stale (CI), so a banner never shows an old version.
"""

from __future__ import annotations

import json
import sys
from html import escape
from pathlib import Path

from brand import background, config_values, icon_markup, resolve

ROOT = Path(__file__).resolve().parents[2]
BANNER_OUT = ROOT / "docs" / "assets" / "banners"
CYAN, VIOLET = "#22d3ee", "#8b5cf6"
MUTE = "#7f9bbf"

# 24x24 stroke icons (Lucide-style paths)
ICONS: dict[str, list[str]] = {
    "shield": ["M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z", "M9 12l2 2 4-4"],
    "alert": ["M12 3l10 18H2z", "M12 10v5", "M12 18h.01"],
    "layers": ["M12 3l9 5-9 5-9-5z", "M3 13l9 5 9-5"],
    "loop": ["M4 12a8 8 0 0 1 14-5.3L20 9", "M20 4v5h-5", "M20 12a8 8 0 0 1-14 5.3L4 15", "M4 20v-5h5"],
    "check": ["M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z", "M8 12l3 3 5-6"],
    "file": ["M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z", "M14 3v5h5", "M9 13h6", "M9 17h6"],
    "bell": ["M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9", "M10 21a2 2 0 0 0 4 0"],
    "search": ["M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14z", "M16 16l5 5"],
    "wrench": ["M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"],
    "clipboard": [
        "M9 4h6v3H9z",
        "M7 5H6a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-1",
        "M8 12h8",
        "M8 16h5",
    ],
}


DEFS = (
    '<defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22d3ee"/>'
    '<stop offset="1" stop-color="#8b5cf6"/></linearGradient>'
    '<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="4" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<radialGradient id="bgA" cx=".12" cy=".4" r=".6"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/>'
    '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="bgB" cx=".92" cy=".8" r=".6"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".25"/>'
    '<stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#060b18"/>'
    '<stop offset="1" stop-color="#0d1b36"/></linearGradient></defs>'
)


def mark(icon: str, size: float) -> str:
    """The brand mark at `size` px: a glowing gradient hexagon with the section icon inside (256-unit box)."""
    paths = "".join(f'<path d="{d}"/>' for d in ICONS[icon])
    return (
        f'<g transform="scale({size / 256})"><g filter="url(#glow)" fill="none" stroke="url(#gr)" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M128 24l86 50v108l-86 50-86-50V74z" stroke-width="9"/>'
        f'<g transform="translate(68 68) scale(5)" stroke-width="2">{paths}</g></g>'
        '<g stroke="url(#gr)" stroke-width="3" opacity=".7"><path d="M42 74H12M214 182h30M128 24V4"/></g>'
        f'<circle cx="12" cy="74" r="6" fill="{CYAN}"/><circle cx="244" cy="182" r="6" fill="{VIOLET}"/><circle cx="128" cy="4" r="6" fill="{CYAN}"/></g>'
    )


def logo(size: float) -> str:
    """The repo's own logo (SDD_BRAND_ICON) at `size` px, or an empty text when none is set."""
    name = config_values(ROOT).get("SDD_BRAND_ICON", "")
    return icon_markup(ROOT / name, 0, 0, size) if name and (ROOT / name).is_file() else ""


def brand() -> tuple[str, str]:
    """Return the banner gradient colours: the palette in .sdd/config.env, else picked from the app icon, else the kit pair."""
    return resolve(ROOT).pair


def banner_svg(b: dict, version: str) -> str:
    """One banner in the brand look: dark glow, grid, the hexagon mark with the section icon, title and subtitle."""
    large = b.get("size") == "large"
    w, h = 1280, 300 if large else 170
    grid = "".join(f'<path d="M{x} 0V{h}"/>' for x in range(0, w, 64)) + "".join(f'<path d="M0 {y}H{w}"/>' for y in range(0, h, 64))
    msz = 250 if large else 150
    my = (h - msz) / 2
    tx = 60 + msz + 30
    tsz, ssz = (84, 28) if large else (44, 22)
    ty = h / 2 + (6 if large else 4)
    start, end = brand()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(b["title"])}" font-family="'Segoe UI',Helvetica,Arial,sans-serif">
{background(DEFS, resolve(ROOT)).replace(CYAN, start).replace(VIOLET, end)}<rect width="{w}" height="{h}" rx="22" fill="url(#bg)"/><rect width="{w}" height="{h}" rx="22" fill="url(#bgA)"/><rect width="{w}" height="{h}" rx="22" fill="url(#bgB)"/>
<g stroke="#ffffff" stroke-opacity=".04">{grid}</g>
<g transform="translate(60 {my})">{logo(msz - 24) or mark(b["icon"], msz - 24).replace(CYAN, start).replace(VIOLET, end)}</g>
<text x="{tx}" y="{ty}" font-size="{tsz}" font-weight="700" fill="#ffffff" letter-spacing="-1">{escape(b["title"])}</text>
<text x="{tx + 3}" y="{ty + ssz + 14}" font-size="{ssz}" fill="#a9c1e0">{escape(b["subtitle"])}</text>
<text x="{w - 44}" y="{h - 26}" font-size="13" fill="{MUTE}" text-anchor="end" letter-spacing="3">AI-NATIVE  ·  SPEC-DRIVEN  ·  v{escape(version)}</text>
</svg>
'''


def expected(version: str) -> dict[str, str]:
    """Return the banner file name and its SVG text, for every entry of banners.json."""
    entries = json.loads((Path(__file__).parent / "banners.json").read_text())
    return {f"{b['id']}.svg": banner_svg(b, version) for b in entries}


def stale_banners(version: str) -> list[str]:
    """Return the names of banners that are missing or differ from what banners.json and VERSION give."""
    return [
        name
        for name, text in expected(version).items()
        if not (BANNER_OUT / name).exists() or (BANNER_OUT / name).read_text() != text
    ]


def main(argv: list[str]) -> int:
    """Write the banners, or with --check list the stale ones and return 1."""
    version = (ROOT / "VERSION").read_text().strip()
    BANNER_OUT.mkdir(parents=True, exist_ok=True)
    if "--check" in argv:
        stale = stale_banners(version)
        if stale:
            print("stale banners (run scripts/generators/make_banners.py):", ", ".join(stale))
        return 1 if stale else 0
    for name, text in expected(version).items():
        (BANNER_OUT / name).write_text(text)
        print("wrote", f"docs/assets/banners/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
