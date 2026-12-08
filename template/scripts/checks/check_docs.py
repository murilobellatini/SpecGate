#!/usr/bin/env python3
"""Docs stay small and in the owner's style: line and word caps, a lead paragraph, no filler shapes.

Usage: python scripts/checks/check_docs.py [--root DIR] [files...]
Default files: README.md, CONTRIBUTING.md and every docs/**/*.md (generated files and ADRs are skipped).
Rules (skill `write-short`): README at most 120 lines, other docs 100; at most 600 words outside code; the first prose paragraph
(after the title, banner and a centred hero block) has at most 3 sentences and 60 words and is not a list, table or quote;
no sub-bullets; no em dashes. Exit 1 with one line per broken rule. Split a long page into several small ones.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LINE_CAPS = {"README.md": 120}
DEFAULT_LINES, WORDS, LEAD_WORDS, LEAD_SENTENCES = 100, 600, 60, 3
EM_DASH = "—"
SKIP = ("docs/adr/", "docs/traceability.md", ".pytest_cache", "node_modules", ".venv")


def strip_code(text: str) -> str:
    """Remove fenced code blocks so their lines are not judged as prose."""
    return re.sub(r"```.*?```", "", text, flags=re.S)


def strip_front_matter(text: str) -> str:
    """Remove the leading OKF front matter block."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


def strip_hero(text: str) -> str:
    """Remove a leading centred hero block (<div align=...> ... </div>): badges and a tagline are not prose."""
    return re.sub(r"\A\s*<div[^>]*>.*?</div>", "", text, count=1, flags=re.S)


def lead_of(text: str) -> str:
    """Return the first prose paragraph: skip headings, images, html, rules, blank lines and details blocks."""
    body = re.sub(r"<details>.*?</details>", "", strip_hero(strip_front_matter(strip_code(text))), flags=re.S)
    for para in re.split(r"\n\s*\n", body):
        lines = [x for x in para.strip().split("\n") if x.strip()]
        lines = [x for x in lines if not re.match(r"\s*(#|!\[|\[!\[|<|---|<!--)", x)]
        if lines:
            return " ".join(x.strip() for x in lines)
    return ""


def problems(name: str, text: str) -> list[str]:
    """Return one message per broken rule for one doc."""
    found: list[str] = []
    cap = LINE_CAPS.get(name, DEFAULT_LINES)
    if len(text.splitlines()) > cap:
        found.append(f"{len(text.splitlines())} lines, the cap is {cap}: split it into smaller pages")
    prose = strip_code(text)
    words = len(re.sub(r"https?://\S+|\S*\.(svg|png)\S*", "x", prose).split())
    if words > WORDS:
        found.append(f"{words} words, the cap is {WORDS}: cut filler or split the page")
    lead = lead_of(text)
    if not lead:
        found.append("no lead paragraph: open with what this page is and why it matters")
    else:
        if lead.startswith(("-", "*", "|", ">", "1.")):
            found.append("open with a lead paragraph, not a list, table or quote")
        sentences = len(re.findall(r"[.!?](?:\s|$)", lead)) or 1
        if len(lead.split()) > LEAD_WORDS or sentences > LEAD_SENTENCES:
            found.append(f"lead paragraph is too long: at most {LEAD_SENTENCES} sentences and {LEAD_WORDS} words")
    if re.search(r"^[ \t]{2,}[-*] ", prose, re.M):
        found.append("no sub-bullets: one level of bullets only")
    if EM_DASH in prose:
        found.append("no em dashes: use a full stop or a comma")
    return found


def default_files(root: Path) -> list[Path]:
    """Return the docs to check under root."""
    files = [p for p in (root / "README.md", root / "CONTRIBUTING.md") if p.exists()]
    files += sorted((root / "docs").glob("**/*.md"))
    return [p for p in files if not any(s in p.as_posix() for s in SKIP)]


def main(argv: list[str]) -> int:
    """Check the docs; print broken rules and return 1, or print the count and return 0."""
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    named = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--root")]
    files = [Path(a) for a in named] or default_files(root)
    found: list[str] = []
    for path in files:
        text = path.read_text()
        if text.lstrip().startswith("<!-- generated"):
            continue
        found += [f"{path}: {msg}" for msg in problems(path.name if path.parent == root else path.as_posix(), text)]
    base = root / ".sdd" / "docs-baseline.txt"
    if "--adopt" in argv:  # an existing repo: old findings go on a list that only shrinks
        base.parent.mkdir(exist_ok=True)
        base.write_text("\n".join(sorted(found)) + ("\n" if found else ""))
        print(f"docs: baseline written with {len(found)} old finding(s): commit .sdd/docs-baseline.txt")
        return 0
    if base.exists():
        old = base.read_text().splitlines()
        found = [m for m in found if m not in old]  # only new findings fail
    for line in found:
        print(line)
    print(f"docs: {len(files)} checked, {len(found)} problem(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
