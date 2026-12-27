#!/usr/bin/env python3
"""Write template/.sdd/kit-files.txt: the files the kit owns, one repo-relative path per line, sorted.

Usage: python scripts/generators/make_kit_manifest.py [--check]
Kit files are everything under template/ (rendered names: a `.jinja` suffix is dropped) except the files a project owns:
the `_skip_if_exists` entries of copier.yml, files left out for other languages, docs/, specs/, README.md, CHANGELOG.md,
VERSION, .sdd/config.env, the manifest itself, .copier-answers.yml and any *.baseline file.
It also writes template/.sdd/kit-extras.txt: every other template file, which an update may write (check_kit_files.py),
with `+` before a `_skip_if_exists` file, which an update only creates.
`--check` lists nothing and returns 1 when a list is stale.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "template"
MANIFEST = TEMPLATE / ".sdd" / "kit-files.txt"
EXTRAS = TEMPLATE / ".sdd" / "kit-extras.txt"
OWNED = {"README.md", "CHANGELOG.md", "VERSION", ".sdd/config.env", ".sdd/kit-files.txt", ".copier-answers.yml"}
OWNED_DIRS = ("docs/", "specs/")
CACHES = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}  # tool leftovers, never kit files


def copier_list(key: str) -> list[str]:
    """Return the `- item` lines under a top-level key of copier.yml, quotes and comments removed."""
    items: list[str] = []
    inside = False
    for line in (ROOT / "copier.yml").read_text().splitlines():
        if re.match(r"^\S", line):
            inside = line.startswith(f"{key}:")
        elif inside and line.lstrip().startswith("- "):
            items.append(line.lstrip()[2:].split(" #")[0].strip().strip("\"'"))
    return items


def conditional_names() -> set[str]:
    """Return the file names that `_exclude` drops under a `[% if ... %]` condition."""
    found = (re.search(r"%\](.+?)\[%", item) for item in copier_list("_exclude") if item.startswith("[%"))
    return {m.group(1) for m in found if m}


def rendered(path: Path) -> str:
    """Return the repo-relative path of a template file as it is after rendering."""
    rel = path.relative_to(TEMPLATE).as_posix()
    return rel.removesuffix(".jinja")


def is_kit_file(rel: str, skipped: set[str], conditional: set[str]) -> bool:
    """True when a rendered path belongs to the kit, not to the project."""
    name = rel.rsplit("/", 1)[-1]
    if rel in OWNED or rel in skipped or name in conditional or name.endswith(".baseline"):
        return False
    return not rel.startswith(OWNED_DIRS)


def build() -> dict[Path, str]:
    """Return the text of both lists for the current template."""
    skipped, conditional = set(copier_list("_skip_if_exists")), conditional_names()
    files = {rendered(p) for p in TEMPLATE.rglob("*") if p.is_file() and not CACHES.intersection(p.parts)}
    files |= {MANIFEST.relative_to(TEMPLATE).as_posix(), EXTRAS.relative_to(TEMPLATE).as_posix()}
    kept = {f for f in files if is_kit_file(f, skipped, conditional)}
    extras = {f"+{f}" if f in skipped else f for f in files - kept - OWNED}
    return {path: "\n".join(sorted(names)) + "\n" for path, names in ((MANIFEST, kept), (EXTRAS, extras))}


def main(argv: list[str]) -> int:
    """Write the lists, or with --check say whether they are current and return 1 when stale."""
    lists = build()
    if "--check" in argv:
        current = all(path.exists() and path.read_text() == text for path, text in lists.items())
        print("kit manifest: current" if current else "stale kit manifest (run scripts/generators/make_kit_manifest.py)")
        return 0 if current else 1
    for path, text in lists.items():
        path.write_text(text)
        print("wrote", path.relative_to(ROOT), f"({text.count(chr(10))} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
