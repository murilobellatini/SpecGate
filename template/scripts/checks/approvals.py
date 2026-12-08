#!/usr/bin/env python3
"""Owner approvals given in chat: the agent moves the card, the owner only says yes.

Usage: python scripts/checks/approvals.py approve <issue> --gate 1|2 --quote "<owner's own words>"
         posts the approval comment, then moves the card (gate 1: In Development, gate 2: Done)
       python scripts/checks/approvals.py verify <issue> [--gate 1]
         passes only when an approval comment exists and its spec hash matches the spec files now
Rule: CONSTITUTION.md (Gates). The quote is the owner's own words from the chat; no quote, no move.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "board"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import AGENT_LOGINS, GATE_MODE, OWNER, PROJECT, REPO, ROOT  # noqa: E402
from sync_board import DONE, IN_DEVELOPMENT, gh_json, move_item  # noqa: E402

GATE_COLUMN = {1: IN_DEVELOPMENT, 2: DONE}
MARK = re.compile(r"<!-- sdd-approval gate=(\d) issue=(\d+) spec=([0-9a-f]{16}) -->")
MIN_QUOTE = 2  # words


def spec_files(issue: int, root: Path = ROOT) -> list[Path]:
    """Return the PRD and SPEC files of releases that name the issue, sorted."""
    pattern = re.compile(rf"(?:issues/{issue}\b|#{issue}\b)")
    folder = root / "specs" / "releases"
    return sorted(p for p in folder.glob("*.md") if pattern.search(p.read_text())) if folder.is_dir() else []


def spec_hash(issue: int, root: Path = ROOT) -> str:
    """Return a 16-character hash of the issue's spec files (names and contents)."""
    digest = hashlib.sha256()
    for path in spec_files(issue, root):
        digest.update(path.name.encode() + path.read_bytes())
    return digest.hexdigest()[:16]


def comment_text(gate: int, issue: int, quote: str, spec: str) -> str:
    """Return the approval comment: a hidden mark for the check, the owner's words for people."""
    return f'<!-- sdd-approval gate={gate} issue={issue} spec={spec} -->\nOwner approved gate {gate} in chat: "{quote}"'


def approved_hashes(comments: list[str], gate: int, issue: int) -> list[str]:
    """Return the spec hashes of every approval comment for this gate and issue, oldest first."""
    found = [MARK.search(c) for c in comments]
    return [m.group(3) for m in found if m and int(m.group(1)) == gate and int(m.group(2)) == issue]


def check(comments: list[str], gate: int, issue: int, current: str) -> str:
    """Return "" when the latest approval matches the spec now, else the reason it does not."""
    hashes = approved_hashes(comments, gate, issue)
    if not hashes:
        return f"#{issue}: no gate {gate} approval comment: ask the owner in chat, then run approvals.py approve"
    if gate == 1 and hashes[-1] != current:
        return f"#{issue}: the spec changed after the owner approved it: ask again"
    return ""


def valid_quote(quote: str) -> bool:
    """A quote is the owner's own words: at least two words, no placeholder."""
    return len(quote.split()) >= MIN_QUOTE and quote.strip().lower() not in {"yes", "ok", "approved", "todo"}


def issue_comments(issue: int) -> list[str]:
    """Read the comment bodies of one issue over REST."""
    rows = gh_json("api", f"repos/{REPO}/issues/{issue}/comments?per_page=100")
    return [r["body"] for r in rows]  # type: ignore[union-attr]


def move_card(issue: int, column: str) -> None:
    """Move the issue's board card to the column."""
    item = None
    for attempt in range(4):  # a card added a moment ago can take a few seconds to show in the list
        items = gh_json("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200")
        item = next((i for i in items["items"] if i["content"].get("number") == issue), None)  # type: ignore[index]
        if item or attempt == 3:
            break
        time.sleep(5)
    if item is None:
        raise RuntimeError(f"issue #{issue} is not on the board: add it with `gh project item-add`")
    fields = gh_json("project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json")
    status = next(f for f in fields["fields"] if f["name"] == "Status")  # type: ignore[index]
    option = next(o["id"] for o in status["options"] if o["name"] == column)
    project = gh_json("project", "view", str(PROJECT), "--owner", OWNER, "--format", "json")["id"]  # type: ignore[index]
    move_item(item["id"], project, status["id"], option)


def arg(argv: list[str], flag: str, default: str = "") -> str:
    """Return the value after a flag, or the default."""
    return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else default


def approve_main(argv: list[str]) -> int:
    """Post the approval comment, then move the card; refuse without the owner's quote."""
    issue, gate, quote = int(argv[0]), int(arg(argv, "--gate", "1")), arg(argv, "--quote")
    if GATE_MODE != "chat":
        print(
            f"approve: refused, SDD_GATE_MODE is '{GATE_MODE}': the owner moves the card (change it in .sdd/config.env)"
        )
        return 1
    if gate not in GATE_COLUMN:
        print("approve: --gate must be 1 or 2")
        return 2
    if not valid_quote(quote):
        print("approve: refused, --quote must be the owner's own words from the chat (two words or more)")
        return 1
    if gate == 1:
        from effort import effort_problem, issue_body  # noqa: PLC0415

        if need := effort_problem(issue, IN_DEVELOPMENT, issue_body(issue)):
            print("approve: refused, " + need)
            return 1
    body = comment_text(gate, issue, quote.replace('"', "'"), spec_hash(issue))
    subprocess.run(["gh", "issue", "comment", str(issue), "--body", body], check=True, capture_output=True)
    move_card(issue, GATE_COLUMN[gate])
    print(f"approve: #{issue} gate {gate} recorded, card moved to {GATE_COLUMN[gate]}")
    return 0


def last_mover(issue: int) -> str:
    """Return the login that last changed the card's status, "" if unknown."""
    events = gh_json("api", f"repos/{REPO}/issues/{issue}/timeline?per_page=100")
    moves = [e for e in events if e["event"] == "project_v2_item_status_changed"]  # type: ignore[union-attr]
    return moves[-1].get("actor", {}).get("login", "") if moves else ""


def manual_problem(issue: int, mover: str, agents: list[str]) -> str:
    """Return the reason a manual-mode move is not the owner's, or "" (an unknown mover is trusted)."""
    if mover and mover in agents:
        return f"#{issue}: the card was moved by agent '{mover}'; in manual mode only the owner moves it"
    return ""


def verify_main(argv: list[str]) -> int:
    """Return 1 when the issue lacks a valid approval for the gate (chat mode) or a move by the owner (manual mode)."""
    issue, gate = int(argv[0]), int(arg(argv, "--gate", "1"))
    if GATE_MODE == "off":
        print("approval: off, not checked")
        return 0
    if GATE_MODE == "manual":
        reason = manual_problem(issue, last_mover(issue), AGENT_LOGINS)
        print(reason or f"approval: ok, #{issue} moved by the owner (manual mode)")
        return 1 if reason else 0
    reason = check(issue_comments(issue), gate, issue, spec_hash(issue))
    print(reason or f"approval: ok, #{issue} gate {gate}")
    return 1 if reason else 0


def main(argv: list[str]) -> int:
    """Run approve or verify."""
    commands = {"approve": approve_main, "verify": verify_main}
    if len(argv) < 2 or argv[0] not in commands:
        print(__doc__)
        return 2
    return commands[argv[0]](argv[1:])


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
