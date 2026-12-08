#!/usr/bin/env python3
"""Write the README hero in the app's own look: icon, name, tagline, chips and version in the brand colours.

Usage: python scripts/generators/make_brand_hero.py [--check]
Reads .sdd/config.env: SDD_APP_NAME, SDD_TAGLINE, SDD_BRAND_ICON (an .svg or .png path), SDD_BRAND_CHIPS ("one|two|three", optional),
and the brand colours (SDD_BRAND_FROM/TO, else picked from the icon, else the kit pair). Writes docs/assets/banners/brand-hero.svg.
Nothing set (no app name and no icon): nothing is written. --check fails when the file is stale (CI).
"""

from __future__ import annotations

import base64
import re
import sys
from html import escape
from pathlib import Path

from brand import Brand, config_values, resolve
from make_banners import CYAN, DEFS, VIOLET

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "banners" / "brand-hero.svg"
INK = "#9fb3d1"
ICON_BOX = 148  # px, the icon is drawn at this size inside the ring


def pill_width(label: str) -> int:
    """Return the width of the pill for this label."""
    return 26 + int(len(label) * 8.6)


def chip(x: int, label: str, colour: str) -> str:
    """Return an outlined pill at x, tinted with the brand colour."""
    w = pill_width(label)
    return (
        f'<rect x="{x}" y="212" width="{w}" height="34" rx="17" fill="{colour}" fill-opacity=".08"'
        f' stroke="{colour}" stroke-opacity=".5"/>'
        f'<text x="{x + w / 2}" y="234" text-anchor="middle" font-size="15" fill="#e6eefb">{escape(label)}</text>'
    )


def chips_row(labels: list[str], colour: str) -> str:
    """Return the pills side by side, dropping the ones that would run past the banner."""
    out, x = "", 330
    for label in labels:
        if x + pill_width(label) > 1220:
            break
        out += chip(x, label, colour)
        x += pill_width(label) + 12
    return out


def icon_markup(path: Path) -> str:
    """Return the icon drawn in a ICON_BOX square at (86, 76): an SVG nested as is, a PNG embedded as a data URI."""
    if path.suffix.lower() == ".png":
        data = base64.b64encode(path.read_bytes()).decode()
        return f'<image x="86" y="76" width="{ICON_BOX}" height="{ICON_BOX}" href="data:image/png;base64,{data}"/>'
    text = path.read_text()
    root = re.search(r"<svg\b[^>]*>", text)
    head = root.group(0) if root else ""
    inner = re.sub(r"^.*?<svg\b[^>]*>|</svg>\s*$", "", text.strip(), flags=re.S)
    box = re.search(r'viewBox="([^"]+)"', head)
    view = box.group(1) if box else "0 0 64 64"
    return f'<svg x="86" y="76" width="{ICON_BOX}" height="{ICON_BOX}" viewBox="{view}">{inner}</svg>'


def name_size(name: str) -> int:
    """Return a font size that keeps the name left of the banner edge."""
    return max(40, min(78, int(78 * 9 / max(len(name), 9))))


def compose(app: dict[str, str], icon: str, brand: Brand, version: str) -> str:
    """Return the finished hero SVG; `icon` is the already drawn icon markup (may be empty)."""
    w, h, start, end = 1280, 300, brand.start, brand.end
    name, tagline = app["name"], app["tagline"]
    labels = [c.strip() for c in app["chips"].split("|") if c.strip()]
    grid = "".join(f'<path d="M{x} 0V{h}"/>' for x in range(0, w, 64)) + "".join(f'<path d="M0 {y}H{w}"/>' for y in range(0, h, 64))
    glow = (
        f'<radialGradient id="halo"><stop offset="0" stop-color="{start}" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="{start}" stop-opacity="0"/></radialGradient>'
        '<circle cx="160" cy="150" r="130" fill="url(#halo)"/>'
        f'<rect x="83" y="73" width="154" height="154" rx="38" fill="none" stroke="{start}" stroke-opacity=".35"/>'
        '<rect x="284" y="64" width="2" height="172" rx="1" fill="#ffffff" fill-opacity=".10"/>'
    ) if icon else ""
    left = 326 if icon else 60
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(name)}" '
        "font-family=\"'Segoe UI',Helvetica,Arial,sans-serif\">"
        + DEFS.replace(CYAN, start).replace(VIOLET, end)
        + f'<rect width="{w}" height="{h}" rx="22" fill="url(#bg)"/><rect width="{w}" height="{h}" rx="22" fill="url(#bgA)"/>'
        f'<rect width="{w}" height="{h}" rx="22" fill="url(#bgB)"/><g stroke="#ffffff" stroke-opacity=".04">{grid}</g>'
        + glow
        + icon
        + f'<text x="{left}" y="146" font-size="{name_size(name)}" font-weight="700" fill="#ffffff" letter-spacing="-1.5">{escape(name)}</text>'
        f'<text x="{left + 4}" y="186" font-size="25" fill="{INK}">{escape(tagline)}</text>'
        + chips_row(labels, start)
        + f'<text x="1236" y="52" text-anchor="end" font-size="14" letter-spacing="2" fill="{INK}">v{escape(version)}</text>'
        '<rect x="60" y="282" width="1160" height="3" rx="1.5" fill="url(#gr)" fill-opacity=".55"/></svg>\n'
    )


def build(root: Path) -> tuple[str, Brand] | None:
    """Return the hero text and the brand used, or None when no app name and no icon are set."""
    cfg = config_values(root)
    icon_path = cfg.get("SDD_BRAND_ICON", "")
    name = cfg.get("SDD_APP_NAME", "")
    if not name and not icon_path:
        return None
    version = (root / "VERSION").read_text().strip() if (root / "VERSION").exists() else "0.0.0"
    app = {"name": name or cfg.get("SDD_REPO", "App"), "tagline": cfg.get("SDD_TAGLINE", ""), "chips": cfg.get("SDD_BRAND_CHIPS", "")}
    icon = icon_markup(root / icon_path) if icon_path and (root / icon_path).is_file() else ""
    brand = resolve(root)
    return compose(app, icon, brand, version), brand


def main(argv: list[str]) -> int:
    """Write the hero, or with --check say whether it is current and return 1 when stale."""
    built = build(ROOT)
    if built is None:
        print("brand hero: no SDD_APP_NAME or SDD_BRAND_ICON in .sdd/config.env, nothing to do")
        return 0
    text, brand = built
    if brand.note:
        print("note:", brand.note)
    if "--check" in argv:
        current = OUT.exists() and OUT.read_text() == text
        print("brand hero: current" if current else "stale brand hero (run scripts/generators/make_brand_hero.py)")
        return 0 if current else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text)
    print("wrote", OUT.relative_to(ROOT), f"(colours from {brand.source})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
