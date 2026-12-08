#!/usr/bin/env python3
"""Make a skipped step visible and countable: a `Skipped` field pill on the card, a label on the issue, one comment.

Usage: python scripts/board/flag_skipped.py flag <issue> --reason "spec, urgent fix"
       python scripts/board/flag_skipped.py report        how many cards skipped a step (the vibe-coded share)
The field `Skipped` (Spec, Approval, Spec + approval, Other; empty means the process was followed) is filterable on the board.
gates.py calls `flag` whenever a commit or PR carries a `Skipped:` line. Needs gh with the project scope.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from ghfriendly import explain  # noqa: E402
from sddconfig import OWNER, PROJECT, REPO  # noqa: E402

FIELD, LABEL, MARK = "Skipped", "skipped-step", "<!-- sdd-skipped -->"
OPTIONS = ["Spec", "Approval", "Spec + approval", "Other"]


def classify(reason: str) -> str:
    """Return the field option for a reason: Spec, Approval, Spec + approval or Other."""
    low = reason.lower()
    spec, approval = "spec" in low, "approv" in low
    return "Spec + approval" if spec and approval else "Spec" if spec else "Approval" if approval else "Other"


def share(skipped: int, total: int) -> str:
    """Return 'N of M cards (P%) skipped a step'."""
    return f"{skipped} of {total} cards ({round(100 * skipped / total) if total else 0}%) skipped a step"


def gh(*args: str) -> str:
    """Run gh and return stdout; raise on failure."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(explain(done.stderr))
    return done.stdout


def flag(issue: int, reason: str) -> None:
    """Set the Skipped pill on the card, label the issue and comment once."""
    fields = {f["name"]: f for f in json.loads(gh("project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json"))["fields"]}
    if FIELD in fields:
        option = next(o["id"] for o in fields[FIELD]["options"] if o["name"] == classify(reason))
        project = json.loads(gh("project", "view", str(PROJECT), "--owner", OWNER, "--format", "json"))["id"]
        items = json.loads(gh("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200"))["items"]
        item = next(i["id"] for i in items if i.get("content", {}).get("number") == issue)
        gh("project", "item-edit", "--id", item, "--project-id", project, "--field-id", fields[FIELD]["id"], "--single-select-option-id", option)
    gh("issue", "edit", str(issue), "--repo", REPO, "--add-label", LABEL)
    comments = json.loads(gh("api", f"repos/{REPO}/issues/{issue}/comments?per_page=100"))
    if not any(MARK in c["body"] for c in comments):
        text = f"{MARK}\nA step was skipped on purpose: {reason}. Step in if you want it done properly."
        gh("issue", "comment", str(issue), "--repo", REPO, "--body", text)
    print(f"flagged #{issue}: {classify(reason)} ({reason})")


def report() -> int:
    """Print how many board cards carry a Skipped value."""
    items = json.loads(gh("project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200"))["items"]
    cards = [i for i in items if i.get("content", {}).get("number")]
    skipped = [i for i in cards if i.get(FIELD.lower())]
    print(share(len(skipped), len(cards)))
    for i in skipped:
        print(f"  #{i['content']['number']} {i[FIELD.lower()]}: {i['title']}")
    return 0


def main(argv: list[str]) -> int:
    """Run `flag` or `report`."""
    if argv[:1] == ["report"]:
        return report()
    if argv[:1] == ["flag"] and len(argv) > 2 and "--reason" in argv:
        flag(int(argv[1]), argv[argv.index("--reason") + 1])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
