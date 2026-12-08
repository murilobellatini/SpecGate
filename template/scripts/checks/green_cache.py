#!/usr/bin/env python3
"""Remember which code already passed the tests, so a push does not run the same suite twice.

Usage: python scripts/checks/green_cache.py hit|mark [--force]
  hit   exit 0 when the current code is cached as green, 1 otherwise
  mark  record the current code as green (call it only after a fully green run)
  --force, or SDD_FORCE_TESTS=1, ignores the cache: `hit` then always exits 1
The code identity is a sha256 over every tracked file name and its worktree content, so an uncommitted edit changes it.
The cache is `sdd-green.json` in the git common folder (the last 20 hashes with a timestamp), shared by every worktree.
A red run is never marked. A project can put `pytest --ff` in SDD_TEST_CMD to run the failed tests first.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

KEEP = 20


def git(*args: str, data: bytes | None = None) -> bytes:
    """Run git and return its standard output."""
    return subprocess.run(["git", *args], input=data, capture_output=True, check=True).stdout


def code_hash() -> str:
    """Return the sha256 of the tracked file names plus the content id of each file as it is on disk."""
    names = [n for n in git("ls-files", "-z").split(b"\0") if n and os.path.isfile(n)]
    ids = git("hash-object", "--stdin-paths", data=b"\n".join(names) + b"\n").split() if names else []
    digest = hashlib.sha256()
    for name, blob in zip(names, ids):
        digest.update(name + b"\0" + blob + b"\0")
    return digest.hexdigest()


def cache_path() -> Path:
    """Return the cache file in the git common folder, which every worktree of the repo shares."""
    common = git("rev-parse", "--git-common-dir").decode().strip()
    return Path(common).resolve() / "sdd-green.json"


def load(path: Path) -> list[dict[str, str]]:
    """Return the cached entries, or an empty list when the file is missing or unreadable."""
    try:
        entries = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    return entries if isinstance(entries, list) else []


def forced(argv: list[str]) -> bool:
    """True when the switch or the environment says to ignore the cache."""
    return "--force" in argv or os.environ.get("SDD_FORCE_TESTS") == "1"


def hit(argv: list[str]) -> int:
    """Return 0 when the current code is cached as green and nothing forces a run."""
    if forced(argv):
        return 1
    current = code_hash()
    return 0 if any(e.get("hash") == current for e in load(cache_path())) else 1


def mark() -> int:
    """Record the current code as green, keeping the last 20 entries."""
    path, current = cache_path(), code_hash()
    entries = [e for e in load(path) if e.get("hash") != current]
    entries.append({"hash": current, "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    path.write_text(json.dumps(entries[-KEEP:], indent=1) + "\n")
    return 0


def main(argv: list[str]) -> int:
    """Run `hit` or `mark`; anything else prints the usage and returns 2."""
    command = next((a for a in argv if not a.startswith("--")), "")
    if command == "hit":
        return hit(argv)
    if command == "mark":
        return mark()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
