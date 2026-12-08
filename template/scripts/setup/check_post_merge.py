#!/usr/bin/env python3
"""Check once that the post-merge steps work, and open one Critical issue when one fails. Read only: the repo's own hook is never changed.

Usage: python scripts/setup/check_post_merge.py [--no-issue]       (runs at the end of onboard and update)
1. Is the hook installed? `core.hooksPath` is `scripts/hooks` and `post-merge` is executable.
2. Does the board sync work? `sync_board.py --dry-run` exits 0.
3. Does the branch cleanup work? `clean_branches.py --dry-run --local` exits 0.
A failure opens one issue, Priority 1 Critical, label `kit-check`; an issue still open gets a comment. Everything passes: nothing is created.
A hook the repo had before SpecGate keeps running through `legacy_chain`; this script does not touch it.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "board"))
from sddconfig import ROOT  # noqa: E402

LABEL, TITLE = "kit-check", "Fix the post-merge steps"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    """Run a command in the repo and return the finished process."""
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def hook_problem(root: Path, hooks_path: str) -> str:
    """Return what is wrong with the installed post-merge hook, or an empty string."""
    hook = root / "scripts/hooks/post-merge"
    if hooks_path.strip() != "scripts/hooks":
        return f"git hooks point at `{hooks_path.strip() or 'nothing'}`, not `scripts/hooks`: run `scripts/dev.sh hooks`"
    if not hook.exists() or not hook.stat().st_mode & 0o111:
        return "`scripts/hooks/post-merge` is missing or not executable: run `scripts/dev.sh hooks`"
    return ""


def failures() -> list[str]:
    """Run the three checks; return one line per failure."""
    found = [hook_problem(ROOT, run("git", "config", "core.hooksPath").stdout)]
    steps = (("board sync", "scripts/board/sync_board.py", "--dry-run"), ("branch cleanup", "scripts/board/clean_branches.py", "--dry-run", "--local"))
    for name, *command in steps:
        done = run(sys.executable, *command)
        found.append("" if done.returncode == 0 else f"{name} fails: {(done.stdout + done.stderr).strip()[-200:]}")
    return [line for line in found if line]


def issue_body(problems: list[str]) -> str:
    """Return the issue text in the owner's style: what failed, how to fix, what to check."""
    listed = "\n".join(f"- {p}" for p in problems)
    return (
        "The post-merge steps failed when the kit was installed or updated. After a merge the board and the branches would not tidy themselves.\n\n"
        f"**What failed**\n{listed}\n\n"
        "**Check before closing**\n"
        "- [ ] `python3 scripts/setup/check_post_merge.py --no-issue` prints no failure (owner)\n\n"
        "Related: none, created by `scripts/setup/check_post_merge.py` with no AI.\n\n"
        "PRD: No PRD: the kit checks its own setup"
    )


def main(argv: list[str]) -> int:
    """Check the steps and file one issue on failure; always exit 0 so onboarding and update go on."""
    problems = failures()
    if not problems:
        print("post-merge check: hook, board sync and branch cleanup work")
        return 0
    print("post-merge check failed:\n  " + "\n  ".join(problems))
    if "--no-issue" not in argv:
        from new_issue import file_once  # noqa: PLC0415

        print("issue: " + file_once(LABEL, "d93f0b", "A kit setup check failed", TITLE, issue_body(problems), "Failed again: " + "; ".join(problems)))
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
