#!/usr/bin/env python3
"""Write SpecGate's architecture and delivery-loop diagrams (docs/assets/diagrams/) as SVG. No dependencies.

Usage: python scripts/generators/make_diagrams.py [--check]
Both diagrams have a transparent canvas: every card carries its own dark fill, so they read on any page theme.
"""

from __future__ import annotations

import math
import sys
from html import escape
from pathlib import Path

from brand import resolve

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "diagrams"

FONT = "'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','DejaVu Sans Mono','Liberation Mono',monospace"
GREEN, LIGHT, AMBER = "#4cd08a", "#a9c1e0", "#f5b942"
CYAN, VIOLET = resolve(ROOT).pair  # the brand pair: .sdd/config.env, else the app icon, else the kit's cyan and violet
NEUTRAL = "#6b7a96"  # about 4.3:1 on both white and #0d1117
BORDER = "#7f9bbf"
GRADIENT_BOX = (300, 200, 860, 700)  # the default x1, y1, x2, y2 of the edge gradient

ICONS = {
    "shield": '<path d="M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "branch": '<path d="M6 3v12"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    "checklist": '<path d="M10 6h10M10 12h10M10 18h10"/><path d="M3.5 6l1.5 1.5L7.5 5M3.5 12l1.5 1.5L7.5 11M3.5 18l1.5 1.5L7.5 17"/>',
    "board": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16M15 4v9"/>',
    "rocket": (
        '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/>'
        '<path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>'
        '<path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>'
    ),
    "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V5M9 13v1.5M15 13v1.5M2 13v3M22 13v3"/><circle cx="12" cy="4" r="1"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.2-4.2"/>',
    "gate": '<path d="M5 21V10a7 7 0 0 1 14 0v11M3 21h18"/><path d="M9 21v-6a3 3 0 0 1 6 0v6"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    "terminal": '<path d="M4 17l6-5-6-5M12 19h8"/>',
    "cursor": '<path d="M5 3l14 7-6 2-2 6z"/>',
    "spark": '<path d="M12 3l2.2 6.8L21 12l-6.8 2.2L12 21l-2.2-6.8L3 12l6.8-2.2z"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "pr": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="18" r="3"/><path d="M6 9v6M18 15V9a3 3 0 0 0-3-3h-3"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14-4L4 9M4 4v5h5M4 13a8 8 0 0 0 14 4l2-2M20 20v-5h-5"/>',
    "flag": '<path d="M5 21V4M5 4h12l-2 4 2 4H5"/>',
    "flask": '<path d="M9 3h6M10 3v6L4.6 18.5a1.6 1.6 0 0 0 1.4 2.5h12a1.6 1.6 0 0 0 1.4-2.5L14 9V3"/><path d="M7.5 14.5h9"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1"/>',
}


def defs(grad: tuple[float, float, float, float] = GRADIENT_BOX) -> str:
    """The shared gradients: the card fill, the soft inner glow and the violet-to-cyan edge."""
    x1, y1, x2, y2 = grad
    return f"""<defs>
<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f1b36"/><stop offset="1" stop-color="#12224a"/></linearGradient>
<radialGradient id="inner" cx=".5" cy=".38" r=".7"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".16"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<linearGradient id="gr" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
</defs>"""


def svg(w: int, h: int, body: str, label: str, grad: tuple[float, float, float, float] = GRADIENT_BOX) -> str:
    """Wrap a body in a transparent SVG with an accessible label."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}" font-family="{FONT}">' + defs(grad) + body + "</svg>\n"
    )


def text_width(s: str, size: int, k: float = 0.54) -> float:
    """Estimate the rendered width of a string; good enough to size chips around it."""
    return len(s) * size * k


def text(x: float | str, y: float | str, s: str, size: int = 14, fill: str = "#fff", weight: int = 400,
         anchor: str = "start", spacing: float = 0, mono: bool = False) -> str:
    """One line of text, optionally in the mono face."""
    face = f' font-family="{MONO}"' if mono else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}" letter-spacing="{spacing}"{face}>{escape(s)}</text>'
    )


def label(x: float, y: float, s: str, fill: str = NEUTRAL, anchor: str = "start") -> str:
    """A small, spaced, upper-case section label."""
    return text(x, y, s, 11, fill, 700, anchor, 2.2)


def icon(name: str, x: float, y: float, size: float, color: str) -> str:
    """A 24-unit line icon from ICONS, scaled to `size` with its top-left corner at (x, y)."""
    s = size / 24
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" fill="none" stroke="{color}" '
        f'stroke-width="{1.6 / s:.3f}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>'
    )


def icon_square(name: str, x: float, y: float, side: int, color: str, icon_size: int | None = None) -> str:
    """An icon centred on a softly tinted rounded square."""
    icon_size = icon_size or round(side * 0.58)
    tint = f'<rect x="{x}" y="{y}" width="{side}" height="{side}" rx="{max(6, side // 4)}" fill="{color}" fill-opacity=".12"/>'
    return tint + icon(name, x + (side - icon_size) / 2, y + (side - icon_size) / 2, icon_size, color)


def card(x: float, y: float, w: float, h: float, radius: int = 16, stroke: str = BORDER, opacity: float = 0.4,
         glow: bool = False) -> str:
    """A rounded card with the dark gradient fill and an optional violet inner glow."""
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="url(#card)" '
        f'stroke="{stroke}" stroke-opacity="{opacity}" stroke-width="1.5"/>'
    )
    if glow:
        out += f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="{radius - 1}" fill="url(#inner)"/>'
    return out


def pill(cx: float, cy: float, w: float, s: str, color: str = VIOLET) -> str:
    """A centred 32-high pill with one label."""
    return (
        f'<rect x="{cx - w / 2}" y="{cy - 16}" width="{w}" height="32" rx="16" fill="url(#card)" '
        f'stroke="{color}" stroke-opacity=".7" stroke-width="1.5"/>' + text(cx, cy + 5, s, 14, "#fff", 600, "middle")
    )


def tag_badge(x: float, cy: float, s: str) -> str:
    """An amber dotted badge starting at x, vertically centred on cy."""
    width = text_width(s, 11, 0.56) + 32
    return (
        f'<rect x="{x:.0f}" y="{cy - 11}" width="{width:.0f}" height="22" rx="11" fill="{AMBER}" fill-opacity=".12" '
        f'stroke="{AMBER}" stroke-opacity=".55" stroke-width="1"/>'
        f'<circle cx="{x + 13:.0f}" cy="{cy}" r="3" fill="{AMBER}"/>' + text(f"{x + 23:.0f}", cy + 4, s, 11, "#f3d9a4", 600)
    )


def chip(x: float, y: float, w: float, h: float, s: str, icon_name: str, color: str = LIGHT, dashed: bool = False,
         tag: str | None = None) -> str:
    """A pill with an icon and a title; dashed for the open-ended entry, with an optional amber tag."""
    dash = ' pathLength="48" stroke-dasharray="0.55 0.45"' if dashed else ""
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="url(#card)" '
        f'stroke="{BORDER}" stroke-opacity="{0.8 if dashed else 0.4}" stroke-width="1.5"{dash}/>'
    )
    side = h - 20
    out += icon_square(icon_name, x + 10, y + 10, side, color, 16)
    tx = x + 10 + side + 12
    out += text(tx, y + h / 2 + 5, s, 14, LIGHT if dashed else "#fff", 500 if dashed else 600)
    if tag:
        out += tag_badge(tx + text_width(s, 14) + 14, y + h / 2, tag)
    return out


def arrow(x1: float, y1: float, x2: float, y2: float, color: str = NEUTRAL) -> str:
    """A thin line from (x1, y1) to (x2, y2) that ends in a small arrowhead."""
    a = math.atan2(y2 - y1, x2 - x1)
    length, half = 8, 3.6
    base = (x2 - length * math.cos(a), y2 - length * math.sin(a))
    head = [
        (x2, y2),
        (base[0] + half * math.sin(a), base[1] - half * math.cos(a)),
        (base[0] - half * math.sin(a), base[1] + half * math.cos(a)),
    ]
    points = " ".join(f"{px:.1f},{py:.1f}" for px, py in head)
    end = (x2 - 7 * math.cos(a), y2 - 7 * math.sin(a))
    return (
        f'<path d="M{x1:.1f} {y1:.1f}L{end[0]:.1f} {end[1]:.1f}" stroke="{color}" stroke-width="1.5" fill="none"/>'
        f'<polygon points="{points}" fill="{color}"/>'
    )


def connector(ys: list[float], edge: float, spine: float, top: float, bottom: float) -> str:
    """A bracket: a vertical spine at `spine` joined by short stubs to each chip edge at `edge`."""
    line = f'stroke="{NEUTRAL}" stroke-width="1.5" stroke-linecap="round" fill="none"'
    stubs = "".join(f'<path d="M{min(edge, spine)} {y}H{max(edge, spine)}" {line}/>' for y in ys)
    return f'<path d="M{spine} {top}V{bottom}" {line}/>' + stubs


# ---------------------------------------------------------------- architecture

TOOLS = [("Claude Code", "terminal"), ("GitHub Copilot", "bot"), ("Cursor", "cursor"), ("Gemini", "spark"), ("+ any AI tool", "plus")]
REPO = [("Board", "board"), ("Pull requests", "pr"), ("Releases", "tag"), ("Specs and ADRs", "doc"), ("+ your code", "plus")]
PANELS = [
    ("Rules", "shield", VIOLET, ["Constitution", "Skills", "Gate modes", "Specs and ADRs"], 432),
    ("Checks", "checklist", CYAN, ["Git hooks", "CI", "Release flow", "Tests and traceability"], 648),
]
ROLES = [("Spec", "doc", VIOLET), ("Build", "branch", LIGHT), ("Review", "search", CYAN), ("Release", "rocket", GREEN)]
ADD_ONS = [
    ("Update from GitHub", "refresh", LIGHT, None),
    ("Report to SpecGate", "flag", LIGHT, None),
    ("Plan by files", "checklist", VIOLET, None),
    ("Agent guard hook", "shield", CYAN, "Claude Code only"),
]
CHIP_W, CHIP_H, ROW_Y, ROW_STEP = 200, 48, 128, 72


def panel(title: str, icon_name: str, color: str, items: list[str], x: int) -> str:
    """One list panel of the centre card: a header and a row per item."""
    y, w, h = 192, 200, 232
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#0b1630" fill-opacity=".85" '
        f'stroke="{color}" stroke-opacity=".5" stroke-width="1.5"/>'
        + icon_square(icon_name, x + 16, y + 16, 32, color, 18)
        + text(x + 60, y + 38, title, 18, "#fff", 700)
    )
    for j, item in enumerate(items):
        ry = y + 64 + j * 40
        out += f'<path d="M{x + 16} {ry}H{x + w - 16}" stroke="{BORDER}" stroke-opacity=".22" stroke-width="1"/>'
        out += f'<circle cx="{x + 20}" cy="{ry + 20}" r="3" fill="{color}"/>' + text(x + 34, ry + 25, item, 14, "#d4e0f2", 500)
    return out


def role_pills() -> str:
    """The four role pills along the bottom of the centre card."""
    out = ""
    for i, (name, icon_name, color) in enumerate(ROLES):
        x = 432 + i * 106
        out += (
            f'<rect x="{x}" y="440" width="98" height="32" rx="16" fill="#0b1630" fill-opacity=".85" '
            f'stroke="{color}" stroke-opacity=".45" stroke-width="1.5"/>'
            + icon(icon_name, x + 12, 448, 16, color)
            + text(x + 36, 461, name, 14, "#fff", 600)
        )
    return out


def centre_card() -> str:
    """The SpecGate card: title, the Rules and Checks panels, and the role pills."""
    out = card(400, 88, 480, 424, 20, VIOLET, 0.75, glow=True) + icon_square("gate", 432, 120, 40, VIOLET, 24)
    out += text(488, 143, "SpecGate", 26, "#fff", 700) + text(488, 166, "The rules and checks your agents follow", 14, LIGHT)
    return out + "".join(panel(*p) for p in PANELS) + role_pills()


def add_on_strip() -> str:
    """The dashed strip of optional add-ons, with its chips centred."""
    y = 552
    out = (
        f'<rect x="48" y="{y}" width="1184" height="128" rx="24" fill="none" stroke="{NEUTRAL}" stroke-opacity=".65" '
        f'stroke-width="1.5" stroke-dasharray="8 7"/>' + label(80, y + 36, "ADD FOR YOUR REPO")
    )
    widths = [
        round(text_width(s, 14, 0.56) + 10 + 28 + 12 + 24 + (text_width(tag, 11, 0.56) + 32 + 14 if tag else 0))
        for s, _, _, tag in ADD_ONS
    ]
    gap = 16
    x = 48 + (1184 - (sum(widths) + gap * (len(widths) - 1))) / 2
    for (s, icon_name, color, tag), w in zip(ADD_ONS, widths):
        out += chip(round(x), y + 56, w, CHIP_H, s, icon_name, color, tag=tag)
        x += w + gap
    return out


def architecture() -> str:
    """The architecture diagram: AI tools, the SpecGate kit, and the repo."""
    out = label(48, 60, "YOUR TOOLS") + label(640, 60, "OPEN SOURCE  ·  APACHE-2.0", VIOLET, "middle") + label(1232, 60, "YOUR REPO", NEUTRAL, "end")
    for column, x in ((TOOLS, 48), (REPO, 1032)):
        for i, (s, icon_name) in enumerate(column):
            out += chip(x, ROW_Y + i * ROW_STEP, CHIP_W, CHIP_H, s, icon_name, dashed=(i == 4))
    ys = [ROW_Y + i * ROW_STEP + CHIP_H / 2 for i in range(5)]
    mid = ys[2]
    out += connector(ys, 248, 266, ys[0], ys[-1]) + arrow(266, mid, 282, mid) + pill(332, mid, 100, "AGENTS.md") + arrow(382, mid, 396, mid)
    out += connector(ys, 1032, 1014, ys[0], ys[-1]) + arrow(900, mid, 884, mid) + pill(950, mid, 100, "GitHub API", CYAN) + arrow(1000, mid, 1014, mid)
    out += centre_card() + add_on_strip()
    return svg(1280, 720, out, "How SpecGate works: AI tools read AGENTS.md, SpecGate holds the rules and checks, and talks to your repo through the GitHub API")


# ---------------------------------------------------------------- delivery loop

LOOP_W, LOOP_H = 1224, 1036
CX, CY, RADIUS = 612, 450, 250
NODES = [
    ("You ask", "Plain words, one issue", "chat", LIGHT, "YOU", "GATE 0"),
    ("Spec and mock", "PRD, SPEC, ADR, Files", "doc", VIOLET, "AI", None),
    ("You approve", "Three gates, in chat", "shield", GREEN, "YOU", "GATE 1"),
    ("Agents build", "Planned by files, one worktree each", "branch", CYAN, "AI", None),
    ("Prove it", "Every criterion has a test", "flask", CYAN, "AI", None),
    ("Accept and release", "CI green, merge, tag", "rocket", GREEN, "YOU", "GATE 2"),
]
FOOTER = [("Board", "board"), ("Changelog", "doc"), ("ADRs", "gate"), ("Traceability", "flask")]
WHO = {"YOU": (VIOLET, "user", "#e4dcff"), "AI": (CYAN, "spark", "#d9f5fb")}


def on_circle(angle: float, radius: float = RADIUS) -> tuple[float, float]:
    """The point at `angle` degrees on a circle of `radius` around the loop centre."""
    return CX + radius * math.cos(math.radians(angle)), CY + radius * math.sin(math.radians(angle))


def pin(x: float, y: float, kind: str) -> str:
    """A fixed 70x22 badge for who acts (YOU, AI) or which gate it is (GATE n)."""
    frame = (
        f'<rect x="{x:.0f}" y="{y:.0f}" width="70" height="22" rx="11" fill="#0f1b36"/>'
        f'<rect x="{x:.0f}" y="{y:.0f}" width="70" height="22" rx="11" fill="{{c}}" fill-opacity=".14" '
        f'stroke="{{c}}" stroke-opacity=".7" stroke-width="1"/>'
    )
    ty = f"{y + 15:.0f}"
    if kind in WHO:
        color, icon_name, ink = WHO[kind]
        dx = 13 if kind == "YOU" else 18
        return (
            frame.format(c=color) + icon(icon_name, x + dx, y + 5, 12, color)
            + text(f"{x + dx + 18:.0f}", ty, kind, 11, ink, 700, spacing=1)
        )
    return (
        frame.format(c=GREEN) + f'<circle cx="{x + 12:.0f}" cy="{y + 11:.0f}" r="3" fill="{GREEN}"/>'
        + text(f"{x + 22:.0f}", ty, kind, 11, "#d3f5e3", 700, spacing=1)
    )


def legend() -> str:
    """The quiet legend at the top left: who decides and who builds."""
    return (
        pin(48, 40, "YOU") + text(128, 56, "decide", 14, NEUTRAL) + text(190, 56, "·", 14, NEUTRAL)
        + pin(206, 40, "AI") + text(286, 56, "builds", 14, NEUTRAL)
    )


def ring() -> str:
    """Six arcs between the step circles, each with a cyan arrowhead; the last one dotted (the feedback)."""
    out = ""
    for i in range(6):
        start = -90 + 60 * i
        end = start + 60 - 9.8 - 1
        p0, p1 = on_circle(start + 9.8), on_circle(end)
        dash = ' stroke-dasharray="2 7"' if i == 5 else ""
        out += (
            f'<path d="M{p0[0]:.1f} {p0[1]:.1f}A{RADIUS} {RADIUS} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}" fill="none" '
            f'stroke="url(#gr)" stroke-width="2" stroke-linecap="round"{dash}/>' + arc_head(p1, end)
        )
    return out


def arc_head(p: tuple[float, float], angle: float) -> str:
    """The arrowhead at point `p` of a circle, pointing clockwise at `angle` degrees."""
    t = math.radians(angle + 90)
    tx, ty = math.cos(t), math.sin(t)
    nx, ny = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    length, half = 10, 4.5
    pts = (
        f"{p[0] + tx * 4:.1f},{p[1] + ty * 4:.1f} "
        f"{p[0] - tx * (length - 4) + nx * half:.1f},{p[1] - ty * (length - 4) + ny * half:.1f} "
        f"{p[0] - tx * (length - 4) - nx * half:.1f},{p[1] - ty * (length - 4) - ny * half:.1f}"
    )
    return f'<polygon points="{pts}" fill="{CYAN}"/>'


def feedback_pill() -> str:
    """The pill on the dotted arc: reports flow back into the kit."""
    x, y = on_circle(240, RADIUS + 58)
    w = 210
    return (
        f'<rect x="{x - w / 2:.0f}" y="{y - 16:.0f}" width="{w}" height="32" rx="16" fill="url(#card)" '
        f'stroke="{CYAN}" stroke-opacity=".6" stroke-width="1.5"/>' + icon("refresh", x - w / 2 + 12, y - 8, 16, CYAN)
        + text(f"{x - w / 2 + 36:.0f}", f"{y + 5:.0f}", "Reports improve the kit", 14, "#fff", 600)
    )


def centre_hub() -> str:
    """The SpecGate card in the middle of the loop."""
    return (
        card(CX - 172, CY - 98, 344, 196, 22, glow=True) + icon_square("gate", CX - 28, CY - 78, 56, VIOLET, 32)
        + text(CX, CY + 22, "SpecGate", 38, "#fff", 700, "middle", -0.5)
        + text(CX, CY + 56, "Spec-driven delivery. You hold the gate.", 14, LIGHT, 400, "middle")
    )


def step(i: int, node: tuple[str, str, str, str, str, str | None]) -> str:
    """One step: its circle on the ring and the card beside it."""
    title, sub, icon_name, color, who, gate = node
    x, y = on_circle(-90 + 60 * i)
    w, h = 296, 100
    if i in (0, 3):
        kx, ky = x - w / 2, (y - 48 - h if i == 0 else y + 48)
    else:
        kx, ky = (x + 48 if x > CX else x - 48 - w), y - h / 2
    out = card(kx, ky, w, h) + text(kx + 20, ky + 28, f"0{i + 1}", 11, "#7f93b3", 700, spacing=1, mono=True)
    out += text(kx + 20, ky + 58, title, 18, "#fff", 700) + text(kx + 20, ky + 80, sub, 14, LIGHT)
    out += pin(kx + w - 90, ky + 14, who) + (pin(kx + w - 90, ky + 42, gate) if gate else "")
    out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="32" fill="url(#card)" stroke="url(#gr)" stroke-width="1.5"/>'
    return out + icon(icon_name, x - 12, y - 12, 24, color)


def small_chip(x: float, y: float, s: str, color: str) -> tuple[str, float]:
    """A compact tinted chip; returns its markup and its width."""
    w = text_width(s, 11, 0.58) + 24
    out = (
        f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="22" rx="11" fill="{color}" fill-opacity=".12" '
        f'stroke="{color}" stroke-opacity=".6" stroke-width="1"/>'
    )
    ink = "#e6f4ee" if color == GREEN else "#d9f5fb"
    return out + text(f"{x + 12:.0f}", y + 15, s, 11, ink, 600), w


def green_band() -> str:
    """The 'what green looks like' band: Criterion, Test, Release."""
    y, name = 880, "WHAT GREEN LOOKS LIKE"
    name_w = len(name) * 8.4
    chips = [("Criterion", VIOLET), ("Test", CYAN), ("Release", GREEN)]
    width = 24 + name_w + 20 + sum(text_width(s, 11, 0.58) + 24 for s, _ in chips) + 2 * 24 + 24
    out = card(48, y, width, 48, 24, GREEN) + label(72, y + 28, name, "#8fa3c4")
    x = 72 + name_w + 20
    for j, (s, color) in enumerate(chips):
        markup, w = small_chip(x, y + 13, s, color)
        out, x = out + markup, x + w
        if j < 2:
            out += arrow(x + 5, y + 24, x + 19, y + 24, "#8fa3c4")
            x += 24
    return out


def footer() -> str:
    """The bottom line: the open-source note and what the loop also exports to."""
    y = 960
    out = f'<circle cx="54" cy="{y + 20}" r="4" fill="{VIOLET}"/>' + label(68, y + 24, "PART OF SPECGATE  ·  APACHE-2.0")
    x = LOOP_W - 48
    for s, icon_name in reversed(FOOTER):
        w = round(text_width(s, 14, 0.56) + 10 + 24 + 12 + 24)
        x -= w
        out += chip(x, y, w, 40, s, icon_name)
        x -= 12
    return out + label(x - 8, y + 24, "ALSO EXPORTS TO", NEUTRAL, "end")


def delivery_loop() -> str:
    """The delivery-loop diagram: six steps on a ring around the SpecGate card."""
    out = legend() + ring() + feedback_pill() + centre_hub()
    out += "".join(step(i, node) for i, node in enumerate(NODES)) + green_band() + footer()
    grad = (CX - RADIUS, CY - RADIUS, CX + RADIUS, CY + RADIUS)
    return svg(LOOP_W, LOOP_H, out, "SpecGate delivery loop: you ask, spec and mock, you approve, agents build, prove it, accept and release, then reports improve the kit", grad)


def main(argv: list[str]) -> int:
    """Write both diagrams, or with --check list the stale ones and return 1."""
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"architecture.svg": architecture(), "delivery-loop.svg": delivery_loop()}
    stale = [n for n, c in files.items() if not (OUT / n).exists() or (OUT / n).read_text() != c]
    if "--check" in argv:
        print("stale diagrams (run scripts/generators/make_diagrams.py): " + ", ".join(stale) if stale else "diagrams: current")
        return 1 if stale else 0
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", f"docs/assets/diagrams/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
