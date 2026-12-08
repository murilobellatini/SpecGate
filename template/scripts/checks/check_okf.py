#!/usr/bin/env python3
"""Every markdown file opens with Open Knowledge Format front matter, so a scan can read only the header.

Usage: python scripts/checks/check_okf.py [--root DIR]      check, exit 1 listing files that lack it
       python scripts/checks/check_okf.py --list [--root DIR]   print path, type and title/description of every file (cheap repo scan)
Rule: front matter with a non-empty `type` and a `title`, `description` or `name`. Exempt: the root README.md (GitHub shows
front matter there as a table) and the tool files whose format is fixed (CLAUDE.md, GEMINI.md, copilot-instructions.md).
Spec: https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

EXEMPT_NAMES = {"CLAUDE.md", "GEMINI.md", "copilot-instructions.md"}
SKIP = (".pytest_cache", "node_modules", ".venv")


def markdown_files(root: Path) -> list[Path]:
    """Return tracked and new markdown files under root, minus the exempt ones."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md", "*.md.jinja"],
        cwd=root, capture_output=True, text=True,
    ).stdout.split("\n")
    files = [root / p for p in out if p and not any(s in p for s in SKIP)]
    return [f for f in files if f.name not in EXEMPT_NAMES and f.relative_to(root).as_posix() != "README.md"]


def front_matter(text: str) -> dict[str, str]:
    """Parse the leading `---` block into key -> value (one line per key)."""
    found = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return dict(re.findall(r"^([\w-]+):\s*(.*)$", found.group(1), re.M)) if found else {}


def problem(meta: dict[str, str]) -> str:
    """Return what is missing from the front matter, or an empty string."""
    if not meta:
        return "no front matter: start the file with --- / type: ... / title: ... / ---"
    if not meta.get("type"):
        return "front matter has no `type`"
    if not (meta.get("title") or meta.get("description") or meta.get("name")):
        return "front matter has no title or description"
    return ""


def main(argv: list[str]) -> int:
    """Check every markdown file, or with --list print its header line."""
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    bad = 0
    for path in markdown_files(root):
        meta = front_matter(path.read_text())
        rel = path.relative_to(root).as_posix()
        if "--list" in argv:
            print(f"{rel}  [{meta.get('type', '?')}] {meta.get('title') or meta.get('description') or meta.get('name') or ''}")
        elif msg := problem(meta):
            print(f"{rel}: {msg}")
            bad += 1
    if "--list" not in argv:
        print(f"okf: {'failed, ' + str(bad) + ' file(s)' if bad else 'ok'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
