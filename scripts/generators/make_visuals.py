#!/usr/bin/env python3
"""Write SpecGate's logo, social card and diagrams (docs/assets/) as adaptive SVG. No dependencies.

Usage: python scripts/generators/make_visuals.py [--check]
Light and dark GitHub themes are handled inside each SVG by a media query.
"""

from __future__ import annotations

import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets"
W = 1280
BLUE, ORANGE, GREEN, MUTE = "#22d3ee", "#8b5cf6", "#4cd08a", "#7f9bbf"  # cyan, violet: the brand pair
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"
CHECK = "M8 12l3 3 5-6"


def svg(h: int, body: str, label: str, width: int = W) -> str:
    """Wrap a body in a transparent, animated SVG. Boxes carry their own dark fill, so it reads on any page theme."""
    css = (
        ".t{fill:#fff}.m{fill:#6f86a8}.f{fill:#0d1b36}"
        ".flow{stroke-dasharray:7 6;animation:d 1.1s linear infinite}@keyframes d{to{stroke-dashoffset:-26}}"
        ".pulse{animation:p 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes p{50%{transform:scale(1.08)}}"
        "@media (prefers-reduced-motion:reduce){.flow,.pulse{animation:none}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" '
        f'role="img" aria-label="{escape(label)}"><style>{css}</style>{DEFS}'
        f'<g font-family="{FONT}">{body}</g></svg>\n'
    )


def text(x: float, y: float, s: str, size: int = 16, cls: str = "t", weight: int = 400, anchor: str = "middle") -> str:
    """One line of text."""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" class="{cls}" text-anchor="{anchor}">{escape(s)}</text>'


def box(x: float, y: float, w: float, h: float, color: str, title: str, sub: str = "") -> str:
    """A rounded card with a coloured edge and a title, and an optional caption below it."""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="f" fill-opacity=".92" stroke="{color}" stroke-width="2"/>'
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


CYAN, VIOLET = "#22d3ee", "#8b5cf6"
DEFS = (
    '<defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22d3ee"/>'
    '<stop offset="1" stop-color="#8b5cf6"/></linearGradient>'
    '<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="5" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<radialGradient id="bgA" cx=".15" cy=".3" r=".6"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/>'
    '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="bgB" cx=".9" cy=".8" r=".6"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".25"/>'
    '<stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#060b18"/>'
    '<stop offset="1" stop-color="#0d1b36"/></linearGradient></defs>'
)
# The mark, drawn in a 256 box: a hexagon, a check, and three circuit nodes. Gradient edge, soft glow.
MARK = (
    '<g filter="url(#glow)" fill="none" stroke="url(#gr)" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M128 24l86 50v108l-86 50-86-50V74z" stroke-width="9"/>'
    '<path d="M86 132l30 30 56-66" stroke-width="16"/></g>'
    '<g stroke="url(#gr)" stroke-width="3" opacity=".7"><path d="M42 74H12M214 182h30M128 24V4"/></g>'
    f'<circle cx="12" cy="74" r="6" fill="{CYAN}"/><circle cx="244" cy="182" r="6" fill="{VIOLET}"/><circle cx="128" cy="4" r="6" fill="{CYAN}"/>'
)


def logo() -> str:
    """The icon: the mark on a dark tile (for avatars and favicons)."""
    body = DEFS + '<rect width="256" height="256" rx="56" fill="url(#bg)"/><g transform="translate(34 34) scale(.73)">' + MARK + "</g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256" role="img" aria-label="SpecGate logo">{body}</svg>\n'


def social() -> str:
    """The 1280x640 social card (upload it under Settings, Social preview)."""
    body = (
        DEFS + '<rect width="1280" height="640" fill="url(#bg)"/><rect width="1280" height="640" fill="url(#bgA)"/>'
        '<rect width="1280" height="640" fill="url(#bgB)"/>'
        '<g transform="translate(110 170) scale(1.2)">' + MARK + "</g>"
        '<text x="500" y="320" font-size="112" font-weight="700" fill="#ffffff" letter-spacing="-2">SpecGate</text>'
        '<text x="504" y="392" font-size="36" fill="#a9c1e0">Your agent does the work. You hold the gate.</text>'
        f'<text x="504" y="456" font-size="24" fill="{MUTE}" letter-spacing="3">BOARD  ·  RULES  ·  GATES  ·  RELEASES</text>'
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640" font-family="{FONT}">{body}</svg>\n'


def hero(version: str) -> str:
    """The README banner: the mark, the name, the promise and four pills, over a dark glow."""
    grid = "".join(f'<path d="M{x} 0V340"/>' for x in range(0, 1280, 64)) + "".join(f'<path d="M0 {y}H1280"/>' for y in range(0, 340, 64))
    pills = ""
    for i, label in enumerate(("BOARD", "RULES", "GATES", "RELEASES")):
        x = 340 + i * 150
        pills += (
            f'<rect x="{x}" y="248" width="132" height="34" rx="17" fill="#ffffff" fill-opacity=".05" stroke="url(#gr)" stroke-opacity=".7"/>'
            f'<text x="{x + 66}" y="270" font-size="14" font-weight="600" fill="#cfe3ff" text-anchor="middle" letter-spacing="2">{label}</text>'
        )
    body = (
        DEFS + '<rect width="1280" height="340" rx="22" fill="url(#bg)"/><rect width="1280" height="340" rx="22" fill="url(#bgA)"/>'
        '<rect width="1280" height="340" rx="22" fill="url(#bgB)"/>'
        f'<g stroke="#ffffff" stroke-opacity=".04">{grid}</g>'
        '<g transform="translate(70 40) scale(.98)">' + MARK + "</g>"
        '<text x="338" y="160" font-size="92" font-weight="700" fill="#ffffff" letter-spacing="-2">SpecGate</text>'
        '<text x="342" y="214" font-size="28" fill="#a9c1e0">Your agent does the work. You hold the gate.</text>' + pills +
        f'<text x="1236" y="312" font-size="14" fill="{MUTE}" text-anchor="end" letter-spacing="3">AI-NATIVE  ·  SPEC-DRIVEN  ·  v{escape(version)}</text>'
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="340" viewBox="0 0 1280 340" role="img" aria-label="SpecGate: your agent does the work, you hold the gate" font-family="{FONT}">{body}</svg>\n'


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
    body += arrow(262, 520, 135, BLUE) + text(391, 120, "copier copy", 17, "m", 700)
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


def mark(cx: float, cy: float, kind: str) -> str:
    """A yes (green tick), partly (violet half circle) or no (muted cross) marker."""
    if kind == "yes":
        return (f'<circle cx="{cx}" cy="{cy}" r="17" fill="{GREEN}"/><path d="M{cx - 8} {cy}l5 6 11-12" fill="none" stroke="#06220f" '
                'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "partly":
        return (f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{ORANGE}" stroke-width="2.5"/>'
                f'<path d="M{cx} {cy - 17}a17 17 0 0 0 0 34z" fill="{ORANGE}"/>')
    return (f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{MUTE}" stroke-opacity=".6" stroke-width="2"/>'
            f'<path d="M{cx - 6} {cy - 6}l12 12M{cx + 6} {cy - 6}l-12 12" stroke="{MUTE}" stroke-width="2.6" stroke-linecap="round"/>')


def compare() -> str:
    """Matrix of SpecGate against Spec Kit and OpenSpec, with ticks, half marks and crosses."""
    cols = ["Spec writing", "Project board", "Gates in hooks + CI", "Approval recorded", "Releases + tags", "Updatable"]
    rows = [("Spec Kit", ["yes", "no", "partly", "no", "no", "no"]), ("OpenSpec", ["yes", "no", "no", "no", "no", "no"]),
            ("SpecGate", ["yes"] * 6)]
    x0, label_w, cell = 40, 190, 170
    body = text(40, 40, "WHAT EACH TOOL COVERS", 14, "m", 700, "start")
    for i, name in enumerate(cols):
        body += text(x0 + label_w + i * cell + cell / 2, 86, name, 14, "m", 700)
    for r, (name, marks) in enumerate(rows):
        y = 110 + r * 84
        ours = name == "SpecGate"
        edge = f'stroke="url(#gr)" stroke-width="2.4"' if ours else 'stroke="#7f9bbf" stroke-opacity=".35" stroke-width="1.5"'
        body += f'<rect x="{x0}" y="{y}" width="{label_w + cell * 6 - 20}" height="70" rx="16" class="f" fill-opacity=".92" {edge}/>'
        body += text(x0 + 28, y + 42, name, 19, "t", 700, "start")
        for i, kind in enumerate(marks):
            body += mark(x0 + label_w + i * cell + cell / 2, y + 35, kind)
    for lx, kind, label in ((40, "yes", "covers it"), (200, "partly", "partly"), (330, "no", "not covered")):
        body += {"yes": f'<circle cx="{lx + 8}" cy="388" r="8" fill="{GREEN}"/>', "partly": f'<circle cx="{lx + 8}" cy="388" r="8" fill="{ORANGE}"/>',
                 "no": f'<circle cx="{lx + 8}" cy="388" r="7" fill="none" stroke="{MUTE}" stroke-width="2"/>'}[kind]
        body += text(lx + 28, 393, label, 14, "m", 400, "start")
    body += text(1240, 393, "Our reading of their public docs", 13, "m", 400, "end")
    return svg(420, body, "Comparison: SpecGate covers spec writing, board, gates, approval, releases and updates; Spec Kit and OpenSpec cover spec writing")


def main(argv: list[str]) -> int:
    """Write every visual, or with --check list the stale ones and return 1."""
    (OUT / "diagrams").mkdir(parents=True, exist_ok=True)
    version = (ROOT / "VERSION").read_text().strip()
    files = {
        "logo.svg": logo(),
        "social.svg": social(),
        "banners/hero.svg": hero(version),
        "diagrams/lifecycle.svg": lifecycle(),
        "diagrams/install.svg": install(),
        "diagrams/traceability.svg": trace(),
        "diagrams/compare.svg": compare(),
    }
    stale = [n for n, c in files.items() if not (OUT / n).exists() or (OUT / n).read_text() != c]
    if "--check" in argv:
        print("stale visuals (run scripts/generators/make_visuals.py): " + ", ".join(stale) if stale else "visuals: current")
        return 1 if stale else 0
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", f"docs/assets/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
