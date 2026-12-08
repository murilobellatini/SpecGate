#!/usr/bin/env python3
"""Decisions are recorded properly: numbered ADRs with a status, all listed in the index.

Usage: python scripts/checks/check_adr.py [--root DIR]
Rules for docs/adr/NNNN-title.md: front matter type ADR; a `**Status:**` line (Proposed, Accepted, Rejected, Deprecated or
Superseded by NNNN); sections Context, Decision and Consequences; numbers run 0001, 0002, ... without gaps; docs/adr/README.md
lists every ADR. Exit 1 with one line per problem. Write one with skill `decide`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

STATUS = re.compile(r"\*\*Status:\*\*\s*(Proposed|Accepted|Rejected|Deprecated|Superseded by \d{4})")
SECTIONS = ("## Context", "## Decision", "## Consequences")
NAME = re.compile(r"^(\d{4})-[a-z0-9][a-z0-9-]*\.md$")


def problems(root: Path) -> list[str]:
    """Return one message per broken ADR rule under root."""
    adr = root / "docs" / "adr"
    if not adr.exists():
        return []
    found, numbers = [], []
    index = (adr / "README.md").read_text() if (adr / "README.md").exists() else ""
    for path in sorted(adr.glob("*.md")):
        if path.name in {"README.md", "TEMPLATE.md"}:
            continue
        match = NAME.match(path.name)
        if not match:
            found.append(f"{path.name}: name it NNNN-short-title.md (lowercase, hyphens)")
            continue
        numbers.append(int(match.group(1)))
        text = path.read_text()
        if not re.search(r"(?m)^type:\s*ADR\s*$", text):
            found.append(f"{path.name}: front matter needs `type: ADR`")
        if not STATUS.search(text):
            found.append(f"{path.name}: add a `**Status:** Accepted` line (Proposed, Accepted, Rejected, Deprecated, Superseded by NNNN)")
        found += [f"{path.name}: missing section '{s}'" for s in SECTIONS if s not in text]
        if path.name not in index:
            found.append(f"{path.name}: list it in docs/adr/README.md")
    if numbers and numbers != list(range(1, len(numbers) + 1)):
        found.append(f"ADR numbers must run 1..{len(numbers)} without gaps, found {numbers}")
    return found


def main(argv: list[str]) -> int:
    """Check the ADRs and print the problems."""
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    found = problems(root)
    for message in found:
        print(f"adr: {message}")
    print(f"adr: {'failed, ' + str(len(found)) if found else 'ok'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
