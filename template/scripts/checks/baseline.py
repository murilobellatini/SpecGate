#!/usr/bin/env python3
"""Adopt a rule in an existing codebase: old findings sit on a baseline that only shrinks, new ones fail.

Used by check_code.py (docstrings, nesting) and check_shapes.py. Not run on its own.
`.sdd/<kind>-baseline.txt` holds one key per line (no line numbers, so edits above do not matter). The first local run writes it
(CI refuses to). A key that is no longer found fails until it is removed (`--shrink` does it), so the list only gets shorter.
"""

from __future__ import annotations

import os
from collections import Counter
from pathlib import Path


def root() -> Path:
    """Return the repo root: the working folder when it holds .sdd, else three levels above this file."""
    return Path.cwd() if (Path.cwd() / ".sdd").exists() else Path(__file__).resolve().parents[2]


def compare(found: list[str], baseline: list[str]) -> tuple[list[str], list[str]]:
    """Return (new keys, stale baseline keys), counting repeats."""
    now, old = Counter(found), Counter(baseline)
    return sorted((now - old).elements()), sorted((old - now).elements())


def gate(kind: str, keys: list[str], shrink: bool = False, hint: str = "fix it") -> int:
    """Check the keys against `.sdd/<kind>-baseline.txt`; print problems and return 1 on any."""
    file = root() / ".sdd" / f"{kind}-baseline.txt"
    if not file.exists():
        if os.environ.get("CI"):
            print(f"{kind}: {file.name} is missing: run the check locally once and commit .sdd/{file.name}")
            return 1
        file.parent.mkdir(exist_ok=True)
        file.write_text("\n".join(sorted(keys)) + ("\n" if keys else ""))
        print(f"{kind}: baseline written with {len(keys)} old finding(s): commit .sdd/{file.name}")
        return 0
    baseline = [x for x in file.read_text().splitlines() if x.strip()]
    new, stale = compare(keys, baseline)
    if shrink and stale:
        gone = Counter(stale)
        kept = []
        for item in baseline:
            if gone[item] > 0:
                gone[item] -= 1
            else:
                kept.append(item)
        file.write_text("\n".join(sorted(kept)) + ("\n" if kept else ""))
        stale = []
    for item in new:
        print(f"{kind}: new finding {item}: {hint}")
    for item in stale:
        print(f"{kind}: {item} is fixed: remove it from .sdd/{file.name} (--shrink) so the list only gets shorter")
    print(f"{kind}: {'failed' if new or stale else 'ok'} ({len(keys)} old finding(s) left)")
    return 1 if new or stale else 0
