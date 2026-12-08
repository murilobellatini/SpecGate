#!/usr/bin/env python3
"""Move a card and say why in one step, so every state change leaves a comment on the issue.

Usage: python scripts/board/transition.py <issue> "<Column>" --note "what was done and why" [--skipped "spec, urgent"] [--comment-only]
       python scripts/board/transition.py trail <issue>      print the recorded moves of an issue
The comment carries a hidden marker `<!-- sdd-move to=<Column> -->`; gates.py `trail` fails a push when a card sits in a
column that no comment records. --skipped also sets the Skipped pill (building without a spec review, still in In Development).
--comment-only (manual gate mode, the owner moved the card): only post the comment. The note follows the owner's writing style.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import REPO  # noqa: E402

MOVE = re.compile(r"<!-- sdd-move to=([^>]+?) -->")
APPROVAL = re.compile(r"<!-- sdd-approval gate=(\d) ")
GATE_COLUMN = {"1": "In Development", "2": "Done"}


def comment_text(column: str, note: str, skipped: str = "") -> str:
    """Return the issue comment for a transition, with its hidden marker."""
    flag = f"\n\nSkipped on purpose: {skipped}." if skipped else ""
    return f"<!-- sdd-move to={column} -->\n**Now in {column}.** {note}{flag}"


def recorded_columns(comments: list[str]) -> list[str]:
    """Return the columns that comments record, oldest first (transition markers and gate approvals)."""
    found = []
    for body in comments:
        for column in MOVE.findall(body):
            found.append(column.strip())
        for gate in APPROVAL.findall(body):
            found.append(GATE_COLUMN[gate])
    return found


def trail_problem(issue: int, status: str, comments: list[str]) -> str:
    """Return a message when the card's column is not the last one a comment records, else an empty string."""
    columns = recorded_columns(comments)
    if columns and columns[-1] == status:
        return ""
    last = columns[-1] if columns else "nothing"
    return f"#{issue} sits in '{status}' but its last recorded move is {last}: use `scripts/dev.sh board move {issue} \"{status}\" --note \"...\"`"


def transition(issue: int, column: str, note: str, skipped: str = "", move: bool = True) -> None:
    """Move the card (unless move is False), post the comment, and flag a skip."""
    from approvals import move_card  # noqa: PLC0415
    from check_writing import problems  # noqa: PLC0415

    bad = problems("comment", note)
    if bad:
        raise SystemExit("note breaks the writing style: " + "; ".join(bad))
    if move:
        move_card(issue, column)
    subprocess.run(["gh", "issue", "comment", str(issue), "--repo", REPO, "--body", comment_text(column, note, skipped)], check=True, capture_output=True)
    if skipped:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from flag_skipped import flag  # noqa: PLC0415

        flag(issue, skipped)
    print(f"#{issue} {'moved to' if move else 'recorded in'} {column}: {note}")


def main(argv: list[str]) -> int:
    """Run a transition from the command line."""
    if len(argv) < 3 or "--note" not in argv:
        print(__doc__)
        return 2

    def opt(flag: str) -> str:
        return argv[argv.index(flag) + 1] if flag in argv else ""

    transition(int(argv[0]), argv[1], opt("--note"), opt("--skipped"), "--comment-only" not in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
