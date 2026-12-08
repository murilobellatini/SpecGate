#!/usr/bin/env python3
"""Find the decisions and specs that bear on a topic, from their headers, so advice and new issues start from what is decided.

Usage: python scripts/checks/context.py "topic words"        list related ADRs, PRDs and SPECs (path, type, title)
Reads docs/adr/*.md and specs/**/*.md (templates and READMEs skipped). `new_issue.py` calls `related()` and refuses an issue
that cites none of them (and says `Related: none, <why>` is the way out). Agents run this before they advise on a concept.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd() if (Path.cwd() / ".sdd").exists() else Path(__file__).resolve().parents[2]
STOP = frozenset("the and for with from that this into when then than are was not but all any can has have will per via our your its out new add use make".split())
MIN_SHARED, MIN_SHARE = 2, 0.25


def tokens(text: str) -> set[str]:
    """Return the meaningful lowercase words of a text (3+ letters, no stop words, crude plural trimmed)."""
    words = (w.rstrip("s") if len(w) > 4 else w for w in re.findall(r"[a-z][a-z0-9-]{2,}", text.lower()))
    return {w for w in words if w not in STOP}


def documents(root: Path = ROOT) -> list[dict[str, str]]:
    """Return path, type, title and searchable text of every ADR, PRD and SPEC under root."""
    paths = sorted((root / "docs" / "adr").glob("*.md")) + sorted((root / "specs").glob("**/*.md"))
    found = []
    for path in paths:
        if path.name in {"README.md", "TEMPLATE.md"} or path.name.startswith("TEMPLATE-"):
            continue
        text = path.read_text()
        meta = dict(re.findall(r"^([\w-]+):\s*(.*)$", (re.match(r"---\n(.*?)\n---\n", text, re.S) or [None, ""])[1], re.M))
        found.append({"path": path.relative_to(root).as_posix(), "type": meta.get("type", "?"), "title": meta.get("title", path.stem),
                      "text": f"{meta.get('title', '')} {meta.get('description', '')} {text[:1500]}"})
    return found


def related(query: str, root: Path = ROOT) -> list[dict[str, str]]:
    """Return the documents that share enough words with the query, best first (at most 5)."""
    wanted = tokens(query)
    scored = []
    for doc in documents(root):
        shared = wanted & tokens(doc["text"])
        share = len(shared) / len(wanted) if wanted else 0
        if len(shared) >= MIN_SHARED and share >= MIN_SHARE:
            scored.append((share, doc))
    return [d for _, d in sorted(scored, key=lambda p: -p[0])[:5]]


def cited(body: str, docs: list[dict[str, str]]) -> bool:
    """Return True when the text names one of the documents (path, file name or `ADR NNNN`) or says `Related: none`."""
    if re.search(r"(?im)^related:\s*none", body):
        return True
    for doc in docs:
        name = Path(doc["path"]).name
        number = re.match(r"(\d{4})-", name)
        if doc["path"] in body or name in body or (number and re.search(rf"ADR[ -]?{number.group(1)}\b", body)):
            return True
    return False


def main(argv: list[str]) -> int:
    """Print the related documents for the topic."""
    if not argv:
        print(__doc__)
        return 2
    docs = related(" ".join(argv))
    for doc in docs:
        print(f"{doc['path']}  [{doc['type']}] {doc['title']}")
    if not docs:
        print("no related ADR, PRD or SPEC: this may be a new concept, say so in the issue")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
