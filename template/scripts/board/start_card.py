#!/usr/bin/env python3
"""Start a card in one command: open the issue, write the estimate, move it to In Development.

Usage: python scripts/board/start_card.py "Title" --body T --estimate "build 100k tokens, 20 min (why)" --prd PATH --spec PATH [--note T] [--skipped T]
       python scripts/board/start_card.py --issue N --estimate "..." --prd PATH --spec PATH      use a card that exists
It runs `new_issue.py`, `effort.py estimate` and `transition.py` in turn and stops at the first one that fails, so nothing is half done
without a message. The same rules apply as when you run them by hand: the writing style, no duplicates, the PRD and SPEC must exist.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def arg(argv: list[str], flag: str, default: str = "") -> str:
    """Return the value after a flag, or the default."""
    return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else default


def run(script: str, *args: str) -> tuple[int, str]:
    """Run a sibling script, show its output, and return (exit code, output)."""
    done = subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True)
    out = (done.stdout + done.stderr).strip()
    print(out)
    return done.returncode, out


def issue_number(output: str) -> str:
    """Return the issue number from the URL new_issue.py prints, or an empty string."""
    found = re.findall(r"/issues/(\d+)", output)
    return found[-1] if found else ""


def create(argv: list[str]) -> str:
    """Open the issue from the title and body; return its number, or an empty string when it stopped."""
    passthrough = [a for flag in ("--priority", "--package", "--extends", "--why", "--new", "--reopen") for a in (flag, arg(argv, flag)) if arg(argv, flag)]
    code, out = run("new_issue.py", argv[0], "--body", arg(argv, "--body"), *passthrough)
    return issue_number(out) if code == 0 else ""


def main(argv: list[str]) -> int:
    """Create or pick the card, then estimate and move it; return 1 at the first step that fails."""
    estimate, prd, spec = arg(argv, "--estimate"), arg(argv, "--prd"), arg(argv, "--spec")
    number = arg(argv, "--issue")
    if not estimate or not (prd and spec) or not (number or (argv and not argv[0].startswith("--") and arg(argv, "--body"))):
        print((__doc__ or "").strip())
        return 2
    number = number or create(argv)
    if not number:
        return 1
    if run("effort.py", "estimate", number, estimate)[0]:
        return 1
    move = ["transition.py", number, "In Development", "--note", arg(argv, "--note", "Building it now."), "--prd", prd, "--spec", spec]
    if arg(argv, "--skipped"):
        move += ["--skipped", arg(argv, "--skipped")]
    return run(*move)[0]


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
