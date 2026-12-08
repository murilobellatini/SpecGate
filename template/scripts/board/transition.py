#!/usr/bin/env python3
"""Move a card and say why in one step, so every state change leaves a comment on the issue.

Usage: python scripts/board/transition.py <issue> "<Column>" --note "what was done and why" [--prd PATH] [--spec PATH] [--pr N|commit:SHA] [--file PATH ...]
           [--no-prd "why"] [--skipped "spec, urgent"] [--comment-only]
Every comment ends with clickable links, high level to low level: PRD, SPEC, PR, then files. Required: Specification and Spec Review a PRD
or SPEC; In Development a PRD or SPEC (or --no-prd "why"); Acceptance a PR and a file; Done a PR. Paths must exist in the repo.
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import REPO, ROOT  # noqa: E402

MOVE = re.compile(r"<!-- sdd-move to=([^>]+?) -->")
APPROVAL = re.compile(r"<!-- sdd-approval gate=(\d) ")
GATE_COLUMN = {"1": "In Development", "2": "Done"}


NEEDS = {"Specification": "prd or spec", "Spec Review": "prd or spec", "In Development": "prd or spec", "Acceptance": "pr and file", "Done": "pr"}


def link_problems(column: str, prd: str, spec: str, pr: str, files: list[str], no_prd: str = "") -> str:
    """Return what links a move into the column still needs (see NEEDS), or an empty string."""
    need = NEEDS.get(column, "")
    if column == "In Development" and not (prd or spec):
        return "In Development needs a real --prd or --spec: the PRD and SPEC are written even when approval is skipped"
    if "prd or spec" in need and not (prd or spec or no_prd):
        return f"moving to {column} needs a --prd or --spec link (or --no-prd \"why\")"
    if "pr" in need.split() and not pr:
        return f"moving to {column} needs the pull request: --pr <number>"
    if "file" in need and not files:
        return f"moving to {column} needs at least one --file the owner can open to test"
    return ""


def permanent_ref() -> str:
    """Return the commit that links point to. A branch is deleted after the merge and its links break; a commit stays."""
    done = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else "main"


def links_line(repo: str, branch: str, prd: str, spec: str, pr: str, files: list[str], no_prd: str = "") -> str:
    """Return the `Links:` line, high level to low level: PRD, SPEC, pull request, files, each a clickable URL.

    Files are linked by commit (`branch` is the ref passed in, see permanent_ref), so they still open after the branch is deleted.
    """
    base = f"https://github.com/{repo}"
    parts = [f"[PRD]({base}/blob/{branch}/{prd})"] if prd else ([f"No PRD: {no_prd}"] if no_prd else [])
    parts += [f"[SPEC]({base}/blob/{branch}/{spec})"] if spec else []
    if pr.startswith("commit:"):
        parts.append(f"[commit {pr[7:14]}]({base}/commit/{pr[7:]})")
    elif pr:
        parts.append(f"[PR #{pr}]({base}/pull/{pr})")
    parts += [f"[{Path(f).name}]({base}/blob/{branch}/{f})" for f in files]
    return "Links: " + " · ".join(parts) if parts else ""


def comment_text(column: str, note: str, skipped: str = "", links: str = "") -> str:
    """Return the issue comment for a transition, with its hidden marker."""
    flag = f"\n\nSkipped on purpose: {skipped}." if skipped else ""
    tail = f"\n\n{links}" if links else ""
    return f"<!-- sdd-move to={column} -->\n**Now in {column}.** {note}{flag}{tail}"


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


def transition(issue: int, column: str, note: str, skipped: str = "", move: bool = True, links: str = "") -> None:
    """Move the card (unless move is False), post the comment, and flag a skip."""
    from approvals import move_card  # noqa: PLC0415
    from check_writing import problems  # noqa: PLC0415

    from effort import effort_problem, issue_body  # noqa: PLC0415

    if move and (need := effort_problem(issue, column, issue_body(issue))):
        raise SystemExit("effort: " + need)
    bad = problems("comment", note)
    if bad:
        raise SystemExit("note breaks the writing style: " + "; ".join(bad))
    if move:
        from fields import check_move  # noqa: PLC0415

        if not skipped and (gap := check_move(issue, column)):
            raise SystemExit("fields: " + gap)
        move_card(issue, column)
    if move and column == "Done":
        subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "merge_queue.py")], check=False)  # the owner's yes: merge now
    subprocess.run(["gh", "issue", "comment", str(issue), "--repo", REPO, "--body", comment_text(column, note, skipped, links)], check=True, capture_output=True)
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

    files = [argv[i + 1] for i, a in enumerate(argv) if a == "--file" and i + 1 < len(argv)]
    prd, spec, pr, no_prd = opt("--prd"), opt("--spec"), opt("--pr"), opt("--no-prd")
    if problem := link_problems(argv[1], prd, spec, pr, files, no_prd):
        raise SystemExit("links: " + problem)
    missing = [p for p in [prd, spec, *files] if p and not (ROOT / p).exists()]
    if missing:
        raise SystemExit("links: not in the repo: " + ", ".join(missing))
    line = links_line(REPO, permanent_ref(), prd, spec, pr, files, no_prd)
    transition(int(argv[0]), argv[1], opt("--note"), opt("--skipped"), "--comment-only" not in argv, line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
