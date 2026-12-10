#!/usr/bin/env python3
"""Branch and version rules, enforced: the change type decides how far VERSION must move (SemVer).

Usage: python scripts/checks/check_semver.py --branch feat/dark-mode [--title "feat(ui): add dark mode"] [--base origin/main] [--suggest]
       --suggest prints the branch name the VERSION bump asks for (feat for minor, fix for patch)
Rules: branch is feat|fix|docs|ci|chore|refactor|test|perf / lowercase-topic. Title is type(scope): words.
       feat needs a minor bump, fix and perf a patch bump, a breaking change (type! or BREAKING) a major bump.
       A bump bigger than the type allows needs a breaking change. Other types may leave VERSION alone.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRANCH = re.compile(r"^(feat|fix|docs|ci|chore|refactor|test|perf)/[a-z0-9][a-z0-9._-]*$")
TITLE = re.compile(r"^(\w+)(\([^)]*\))?(!)?:")
NEEDS = {"feat": 1, "fix": 2, "perf": 2}  # 0 major, 1 minor, 2 patch; lower is bigger
NAMES = {0: "major", 1: "minor", 2: "patch", 3: "no"}


def parse(version: str) -> tuple[int, int, int]:
    """Return (major, minor, patch) of a version like 1.2.3."""
    major, minor, patch = (int(n) for n in version.strip().split("."))
    return major, minor, patch


def bump_level(old: str, new: str) -> int:
    """Return 0 major, 1 minor, 2 patch, 3 none or lower: how far the version moved."""
    (a, b, c), (x, y, z) = parse(old), parse(new)
    if x != a:
        return 0 if x > a else 3
    if y != b:
        return 1 if y > b else 3
    return 2 if z > c else 3


def problems(branch: str, title: str, old: str, new: str) -> list[str]:
    """Return one message per broken rule; old is "" for the first version."""
    found = []
    if branch and not BRANCH.match(branch):
        found.append(f"branch '{branch}' must look like feat/<topic> (types: feat fix docs ci chore refactor test perf)")
    match = TITLE.match(title) if title else None
    kind = match.group(1) if match else branch.split("/")[0] if branch else ""
    breaking = bool(match and match.group(3)) or "BREAKING" in title
    if not old:
        return found
    level = bump_level(old, new)
    need = 0 if breaking else NEEDS.get(kind)
    if need is not None and level > need:
        found.append(f"{'breaking change' if breaking else kind} needs a {NAMES[need]} bump of VERSION: {old} -> {new} is {NAMES[level]}; `scripts/dev.sh branch` renames the branch to fit the bump")
    if need is not None and not breaking and level < need:
        found.append(f"VERSION {old} -> {new} is a {NAMES[level]} bump, but '{kind}' allows at most {NAMES[need]}: mark a breaking change with '!'")
    return found


def suggest(branch: str, old: str, new: str) -> str:
    """Return the branch name its VERSION bump asks for: feat for minor or major, fix for patch; other types stay."""
    kind, _, topic = branch.partition("/")
    level = bump_level(old, new) if old else 3
    if level in (0, 1):
        return f"feat/{topic}"
    if level == 2:
        return f"fix/{topic}"
    return branch if kind in ("docs", "ci", "chore", "refactor", "test") else f"chore/{topic}"


def base_version(base: str) -> str:
    """Return VERSION at the base ref, or "" when the ref or the file does not exist."""
    done = subprocess.run(["git", "show", f"{base}:VERSION"], capture_output=True, text=True, cwd=ROOT)
    return done.stdout.strip() if done.returncode == 0 else ""


def arg(argv: list[str], flag: str, default: str = "") -> str:
    """Return the value after a flag, or the default."""
    return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else default


def main(argv: list[str]) -> int:
    """Check branch name and version bump against the base; return 1 on a broken rule."""
    branch, title, base = arg(argv, "--branch"), arg(argv, "--title"), arg(argv, "--base", "origin/main")
    old = base_version(base)
    new = (ROOT / "VERSION").read_text().strip()
    if "--suggest" in argv:
        print(suggest(branch, old, new))
        return 0
    found = problems(branch, title, old, new)
    for line in found:
        print(f"semver: {line}")
    print("semver: " + (f"failed, {len(found)} problem{'s' * (len(found) != 1)}" if found else "ok"))
    return 1 if found else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
