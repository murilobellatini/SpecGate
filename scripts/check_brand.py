#!/usr/bin/env python3
"""The name is written SpecGate (PascalCase) in prose; the lowercase `specgate` stays only in code, URLs and paths.

Usage: python scripts/check_brand.py [--fix]
Scans tracked *.md, *.md.jinja, *.json and *.svg. Skipped: fenced code, inline code, link targets, URLs, `gh:` references and
path-like tokens (`specgate/`, `.specgate`). Exit 1 with file:line for each lowercase use; --fix rewrites them. specgate's own check
(not shipped to repos that use the kit).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

BRAND = "SpecGate"
PROTECT = re.compile(r"(`[^`\n]*`|https?://\S+|gh:\S+|\]\([^)]*\)|[\w./-]*specgate[\w./-]*(?=[/.\w-])|<[^>]*>)")


def fix_text(text: str) -> str:
    """Return the text with every prose use of the name in PascalCase."""
    out, fenced = [], False
    for line in text.split("\n"):
        if line.strip().startswith("```"):
            fenced = not fenced
        parts = PROTECT.split(line) if not fenced else [line]
        out.append("".join(p if i % 2 or fenced else re.sub(r"\bspecgate\b", BRAND, p) for i, p in enumerate(parts)))
    return "\n".join(out)


def svg_text_hits(text: str) -> bool:
    """Return True when an SVG shows the name in lowercase as visible text or label."""
    return bool(re.search(r">[^<]*\bspecgate\b[^<]*<|aria-label=\"[^\"]*\bspecgate\b", text))


def main(argv: list[str]) -> int:
    """Check (or with --fix rewrite) the tracked files."""
    names = subprocess.run(["git", "ls-files", "*.md", "*.md.jinja", "*.json", "*.svg"], capture_output=True, text=True).stdout.split()
    bad = 0
    for name in names:
        path = Path(name)
        text = path.read_text()
        fixed = text if name.endswith(".svg") else fix_text(text)
        if name.endswith(".svg") and svg_text_hits(text):
            print(f"{name}: lowercase specgate in the picture: regenerate it (scripts/generators/make_visuals.py)")
            bad += 1
        elif fixed != text and "--fix" in argv:
            path.write_text(fixed)
            print(f"fixed {name}")
        elif fixed != text:
            lines = [n for n, (a, b) in enumerate(zip(text.split("\n"), fixed.split("\n")), 1) if a != b]
            print(f"{name}:{lines[0]}: write the name {BRAND}, not specgate")
            bad += 1
    print(f"brand: {'failed, ' + str(bad) + ' file(s)' if bad else 'ok'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
