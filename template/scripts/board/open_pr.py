#!/usr/bin/env python3
"""Open a draft pull request for the current branch if it has none, so every branch has a PR.

Usage: python scripts/board/open_pr.py
Runs on your machine after a push (the pre-push hook starts it), so it works even when the repo does not let
GitHub Actions open PRs (Settings, Actions, General, "Allow GitHub Actions to create and approve pull requests").
Needs gh. Safe to run again.
"""

from __future__ import annotations

import re
import subprocess
import sys


def run(*args: str) -> str:
    """Run a command and return its output, or raise with its error text."""
    done = subprocess.run(args, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip())
    return done.stdout.strip()


def issue_of(subjects: str) -> str:
    """Return the first `#n` named in the commit text, or an empty string."""
    found = re.search(r"#\d+", subjects)
    return found.group(0) if found else ""


def pr_title(subjects: list[str]) -> str:
    """Return the newest subject of the highest ranking commit type: feat, fix, then the others."""
    rank = {"feat": 0, "fix": 1}
    return min(subjects, key=lambda s: rank.get(re.split(r"[(!:]", s)[0], 2))


def main() -> int:
    """Open the draft PR when the branch has none."""
    branch = run("git", "rev-parse", "--abbrev-ref", "HEAD")
    if branch in ("main", "HEAD"):
        return 0
    if run("gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number", "--jq", "length") != "0":
        return 0
    text = run("git", "log", "origin/main..HEAD", "--format=%s%n%b")
    issue = issue_of(text)
    title = pr_title(run("git", "log", "origin/main..HEAD", "--format=%s").split("\n"))
    body = (f"Closes {issue}\n\n" if issue else "") + "Opened by SpecGate. Mark it ready when the work is done; CI runs on ready PRs."
    print(run("gh", "pr", "create", "--draft", "--base", "main", "--head", branch, "--title", title, "--body", body))
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    try:
        sys.exit(main())
    except RuntimeError as error:
        sys.exit(f"open_pr: {error}")
