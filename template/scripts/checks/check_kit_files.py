#!/usr/bin/env python3
"""Kit files change only in a kit update, or with a stated reason.

Usage: python scripts/checks/check_kit_files.py [--base origin/main]
Reads `.sdd/kit-files.txt` (no file: skipped). For each non-merge commit from --base to HEAD:
  - a `chore(kit)` commit may touch only manifest files and the update's settings (.copier-answers.yml, .sdd/config.env);
  - any other commit that touches a manifest file needs a trailer line `Kit-edit: <reason>`.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

MANIFEST = Path(".sdd") / "kit-files.txt"
# A kit update also rewrites the repo's own settings; those files travel in the same commit.
UPDATE_FILES = {".copier-answers.yml", ".sdd/config.env"}
HINT = (
    "put the change in a `chore(kit)` update, or add `Kit-edit: <why>` and report it to SpecGate "
    "with `scripts/dev.sh board report`"
)


def git(*args: str) -> str:
    """Run git and return its standard output."""
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def commits(base: str) -> list[str]:
    """Return the non-merge commit ids from base to HEAD, oldest first."""
    return git("rev-list", "--reverse", "--no-merges", f"{base}..HEAD").split()


def touched(sha: str) -> list[str]:
    """Return the files a commit changes."""
    return git("diff-tree", "--no-commit-id", "--name-only", "-r", "--root", sha).split("\n")[:-1]


def has_reason(message: str) -> bool:
    """True when a line of the message is a `Kit-edit:` trailer with a reason."""
    return any(line.startswith("Kit-edit:") and line[9:].strip() for line in message.splitlines())


def commit_problem(sha: str, kit: set[str]) -> str:
    """Return what is wrong with one commit, or an empty string."""
    message = git("log", "-1", "--format=%B", sha)
    files = touched(sha)
    if message.startswith("chore(kit)"):
        others = [f for f in files if f not in kit and f not in UPDATE_FILES]
        return f"{sha[:8]}: a kit update commit holds other files: {', '.join(others)}" if others else ""
    hits = [f for f in files if f in kit]
    if hits and not has_reason(message):
        return f"{sha[:8]} {message.splitlines()[0]}: kit files changed with no reason: {', '.join(hits)}\n  {HINT}"
    return ""


def main(argv: list[str]) -> int:
    """Check every commit of the range and return 1 when one breaks the rule."""
    if not MANIFEST.exists():
        print("kit files: no manifest, skipped")
        return 0
    base = argv[argv.index("--base") + 1] if "--base" in argv else "origin/main"
    if subprocess.run(["git", "rev-parse", "-q", "--verify", base], capture_output=True).returncode:
        print(f"kit files: no {base}, skipped")
        return 0
    kit = set(MANIFEST.read_text().split())
    found = [p for p in (commit_problem(sha, kit) for sha in commits(base)) if p]
    print("\n".join(found) if found else "kit files: ok")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
