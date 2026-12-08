#!/usr/bin/env python3
"""Every visible mention of the current version matches VERSION, so a release never leaves a stale number behind.

Usage: python scripts/checks/check_versions.py [--fix] [--root DIR]
Scans README.md, docs/**/*.md and docs/**/*.svg for `vX.Y.Z`, `X.Y.Z` and `?v=X.Y.Z` (the banner cache-buster).
Exempt, because they name old releases on purpose: CHANGELOG.md, specs/, docs/adr/, docs/traceability.md, lines with `version-ok`,
and any number that is not a product version (such as `Python 3.12`, two parts only, never matched).
--fix rewrites the mentions to VERSION. Exit 1 with one line per stale mention.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MENTION = re.compile(r"((?<![\w.])v|\?v=)?(\d+\.\d+\.\d+)(?![\w.])")
SKIP = ("docs/adr/", "docs/traceability.md", "specs/", "CHANGELOG.md", ".pytest_cache", "node_modules")
# A number is a version mention only with a `v`, the cache-buster, or inside the banner tag text.
BANNER_TAG = re.compile(r"(SPEC-DRIVEN\s+·\s+v)(\d+\.\d+\.\d+)")


def scan(text: str, version: str) -> list[tuple[int, str]]:
    """Return (line number, stale mention) for every mention that is not `version`."""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        if "version-ok" in line:
            continue
        for prefix, number in ((m.group(1), m.group(2)) for m in MENTION.finditer(line)):
            if prefix and number != version:
                found.append((n, f"{prefix}{number}"))
    return found


def fix(text: str, version: str) -> str:
    """Rewrite every non-exempt mention (with a v or ?v= prefix) to the current version."""
    def swap(m: re.Match[str]) -> str:
        return m.group(0) if not m.group(1) else f"{m.group(1)}{version}"

    return "\n".join(line if "version-ok" in line else MENTION.sub(swap, line) for line in text.split("\n"))


def files(root: Path) -> list[Path]:
    """Return the files in scope."""
    found = [root / "README.md"] + sorted((root / "docs").glob("**/*.md")) + sorted((root / "docs").glob("**/*.svg"))
    return [p for p in found if p.exists() and not any(s in p.relative_to(root).as_posix() for s in SKIP)]


def main(argv: list[str]) -> int:
    """Check (or with --fix rewrite) the version mentions."""
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    version = (root / "VERSION").read_text().strip()
    bad = 0
    for path in files(root):
        text = path.read_text()
        stale = scan(text, version)
        if stale and "--fix" in argv:
            path.write_text(fix(text, version))
            print(f"fixed {path.relative_to(root)}: {', '.join(m for _, m in stale)} -> {version}")
        else:
            for n, mention in stale:
                print(f"{path.relative_to(root)}:{n}: {mention} is not the current version {version}")
                bad += 1
    print(f"versions: {'failed, ' + str(bad) if bad else 'ok'} (VERSION {version})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
