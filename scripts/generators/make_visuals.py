#!/usr/bin/env python3
"""Write specgate's logo, social card and diagrams (docs/assets/) as adaptive SVG. No dependencies.

Usage: python scripts/generators/make_visuals.py
Light and dark GitHub themes are handled inside each SVG by a media query.
"""

from __future__ import annotations

import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets"
W = 1280
BLUE, ORANGE, GREEN, MUTE = "#5ab0ff", "#f0883e", "#4cd08a", "#7f9bbf"
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"
CHECK = "M8 12l3 3 5-6"


def svg(h: int, body: str, label: str, width: int = W) -> str:
    """Wrap a body in an adaptive, animated SVG (light and dark via media query)."""
    dark = "--t:#f2f6fc;--m:#9db5d4;--f:#ffffff12;--l:#ffffff30"
    light = "--t:#0b1f3a;--m:#4a6585;--f:#0b1f3a0d;--l:#0b1f3a30"
    css = (
        f":root{{{light}}}@media (prefers-color-scheme:dark){{:root{{{dark}}}}}"
        ".t{fill:var(--t)}.m{fill:var(--m)}.f{fill:var(--f)}.ln{stroke:var(--l)}"
        ".flow{stroke-dasharray:7 6;animation:d 1.1s linear infinite}@keyframes d{to{stroke-dashoffset:-26}}"
        ".pulse{animation:p 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes p{50%{transform:scale(1.08)}}"
        "@media (prefers-reduced-motion:reduce){.flow,.pulse{animation:none}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" '
        f'role="img" aria-label="{escape(label)}"><style>{css}</style>'
        f'<g font-family="{FONT}">{body}</g></svg>\n'
    )


def text(x: float, y: float, s: str, size: int = 16, cls: str = "t", weight: int = 400, anchor: str = "middle") -> str:
    """One line of text."""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" class="{cls}" text-anchor="{anchor}">{escape(s)}</text>'


def box(x: float, y: float, w: float, h: float, color: str, title: str, sub: str = "") -> str:
    """A rounded card with a coloured edge and a title, and an optional caption below it."""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="f" stroke="{color}" stroke-width="2"/>'
    out += text(x + w / 2, y + h / 2 + 6, title, 17, weight=600)
    return out + (text(x + w / 2, y + h + 26, sub, 14, "m") if sub else "")


def arrow(x1: float, x2: float, y: float, color: str = MUTE) -> str:
    """An animated dashed arrow from left to right."""
    return (
        f'<path d="M{x1} {y}H{x2 - 8}" stroke="{color}" stroke-width="2.4" fill="none" class="flow"/>'
        f'<path d="M{x2 - 10} {y - 6}L{x2} {y}L{x2 - 10} {y + 6}z" fill="{color}"/>'
    )


def gate(cx: float, cy: float, label: str) -> str:
    """A green gate marker: a circle with a check and a small label."""
    return (
        f'<g class="pulse"><circle cx="{cx}" cy="{cy}" r="20" fill="{GREEN}"/></g>'
        f'<g transform="translate({cx - 12} {cy - 11})" fill="none" stroke="#06220f" stroke-width="2.6" '
        f'stroke-linecap="round" stroke-linejoin="round"><path d="{CHECK}"/></g>' + text(cx, cy - 34, label, 13, "m", 700)
    )


MARK = (
    f'<path d="M58 206V112a70 70 0 0 1 140 0v94" fill="none" stroke="{BLUE}" stroke-width="9" stroke-linecap="round"/>'
    '<rect x="94" y="84" width="68" height="88" rx="9" fill="#ffffff" fill-opacity=".14" stroke="#ffffff" stroke-opacity=".85" stroke-width="5"/>'
    '<path d="M108 108h40M108 126h40M108 144h24" stroke="#ffffff" stroke-opacity=".85" stroke-width="5" stroke-linecap="round"/>'
    f'<circle cx="168" cy="178" r="30" fill="{GREEN}" stroke="#0a1c36" stroke-width="6"/>'
    '<path d="M154 178l10 10 18-21" fill="none" stroke="#06220f" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
)


def logo() -> str:
    """The icon: a gate arch holding a spec page, with a green check badge, on a blue tile."""
    body = (
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1c36"/>'
        '<stop offset="1" stop-color="#1a4a8a"/></linearGradient></defs>'
        '<rect width="256" height="256" rx="56" fill="url(#g)"/>' + MARK
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256" role="img" aria-label="specgate logo">{body}</svg>\n'


def social() -> str:
    """The 1280x640 social card (upload it under Settings, Social preview)."""
    body = (
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1c36"/>'
        '<stop offset="1" stop-color="#14396b"/></linearGradient></defs><rect width="1280" height="640" fill="url(#g)"/>'
        f'<g transform="translate(100 150) scale(1.35)">{MARK}</g>'
        '<text x="500" y="320" font-size="108" font-weight="700" fill="#ffffff">specgate</text>'
        '<text x="504" y="392" font-size="36" fill="#a9c1e0">Your agent does the work. You hold the gate.</text>'
        f'<text x="504" y="456" font-size="24" fill="{MUTE}" letter-spacing="2">BOARD · RULES · GATES · RELEASES, ONE COMMAND</text>'
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640" font-family="{FONT}">{body}</svg>\n'


def lifecycle() -> str:
    """Six columns, three gates: who acts in each and where the owner says yes."""
    names = [
        ("Backlog", BLUE, "an idea"),
        ("Specification", ORANGE, "agent drafts PRD + SPEC"),
        ("Spec Review", BLUE, "you review the draft"),
        ("In Development", ORANGE, "tests, code, pull request"),
        ("Acceptance", BLUE, "you check the proof"),
        ("Done", GREEN, "shipped and tagged"),
    ]
    w, gap, x0, y = 156, 56, 40, 120
    body = text(40, 44, "FROM IDEA TO DONE", 14, "m", 700, "start")
    for i, (name, color, sub) in enumerate(names):
        x = x0 + i * (w + gap)
        body += box(x, y, w, 76, color, name, sub)
        if i < len(names) - 1 and i not in (0, 2, 4):
            nx = x + w
            body += arrow(nx + 4, nx + gap - 4, y + 38)
    gates = {0: "GATE 0", 2: "GATE 1", 4: "GATE 2"}
    for i, label in gates.items():
        cx = x0 + i * (w + gap) + w + gap / 2
        body += gate(cx, y + 38, label)
    legend_y = 292
    for lx, color, label in ((40, BLUE, "you decide"), (200, ORANGE, "agent works"), (360, GREEN, "you say yes")):
        body += f'<circle cx="{lx + 6}" cy="{legend_y - 5}" r="6" fill="{color}"/>' + text(lx + 20, legend_y, label, 14, "m", 400, "start")
    body += text(1240, legend_y, "Checks fail a build without the yes", 14, "m", 400, "end")
    return svg(320, body, "Lifecycle: six columns and three gates where the owner says yes")


def install() -> str:
    """One command in, five layers out, and updates flow back in."""
    body = text(40, 44, "ONE COMMAND IN, FIVE LAYERS OUT", 14, "m", 700, "start")
    body += box(40, 90, 210, 90, MUTE, "your repo", "any language")
    body += arrow(262, 520, 135, BLUE) + text(391, 120, "copier copy", 17, "t", 600)
    layers = [("Board", "6 columns, fields"), ("Rules", "AGENTS.md + 13 skills"), ("Gates", "approvals, checks"), ("Hooks + CI", "pre-push, merge queue"), ("Releases", "tags, notes, banners")]
    for i, (name, sub) in enumerate(layers):
        x = 540 + (i % 3) * 232
        y = 62 + (i // 3) * 112
        body += box(x, y, 208, 70, GREEN if i == 4 else BLUE, name, sub)
    loop_y = 318
    body += f'<path d="M1000 {loop_y - 12}H300" stroke="{ORANGE}" stroke-width="2.4" fill="none" class="flow"/>'
    body += f'<path d="M310 {loop_y - 18}L300 {loop_y - 12}L310 {loop_y - 6}z" fill="{ORANGE}"/>'
    body += text(650, loop_y + 14, "copier update brings new versions and keeps your edits", 15, "m")
    return svg(350, body, "One copier command installs five layers; copier update keeps them current")


def trace() -> str:
    """The chain every requirement follows, ending in a released version."""
    steps = [("Ask", "issue on the board"), ("PRD", "why and what"), ("SPEC", "criteria AC1, AC2"), ("Test", "named, must exist"), ("Release", "tag + notes")]
    w, gap, x0, y = 190, 70, 40, 90
    body = text(40, 44, "EVERY REQUIREMENT, TRACED", 14, "m", 700, "start")
    for i, (name, sub) in enumerate(steps):
        x = x0 + i * (w + gap)
        body += box(x, y, w, 70, GREEN if i == 4 else BLUE, name, sub)
        if i < len(steps) - 1:
            body += arrow(x + w + 4, x + w + gap - 4, y + 35)
    body += text(640, 232, "A criterion without a test fails the push and CI. The matrix is generated into docs/traceability.md.", 15, "m")
    return svg(260, body, "Traceability chain from ask to release")


def main() -> int:
    """Write every visual."""
    (OUT / "diagrams").mkdir(parents=True, exist_ok=True)
    files = {
        "logo.svg": logo(),
        "social.svg": social(),
        "diagrams/lifecycle.svg": lifecycle(),
        "diagrams/install.svg": install(),
        "diagrams/traceability.svg": trace(),
    }
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", f"docs/assets/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
