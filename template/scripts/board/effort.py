#!/usr/bin/env python3
"""Estimate before, actual after: effort per card, so estimates get better.

Usage: python scripts/board/effort.py estimate <issue> "build 120k tokens, 25 min (why)"   add the Estimate: line to the issue
       python scripts/board/effort.py actual <issue> "build 118k tokens, 37 tool calls, 21 min (PR #5, v0.2.0)"
       python scripts/board/effort.py report [--dry-run]      table of estimate, actual and ratio; fills the NUMBER fields on the board
Lines `Estimate:` and `Actual:` sit in the issue body. Sub-agents report exact tokens, tool calls and minutes when they finish; add
them up per card. Rule: a card needs an Estimate before In Development and an Actual before Acceptance (`transition.py`, gates `track`),
for issues from SDD_EFFORT_FROM on. A ratio above 1.5 or below 0.5 is flagged.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from ghfriendly import explain  # noqa: E402
from sddconfig import EFFORT_FROM, OWNER, PROJECT, REPO  # noqa: E402

LINE = re.compile(r"(?im)^(Estimate|Actual):\s*(.+)$")
TOKENS = re.compile(r"(\d+(?:\.\d+)?)\s*k\s*tokens", re.I)
MINUTES = re.compile(r"(\d+(?:\.\d+)?)\s*min", re.I)
FIELDS = ("Estimate (k tokens)", "Actual (k tokens)", "Ratio")


def parse(body: str) -> dict[str, str]:
    """Return {'estimate': text, 'actual': text} from the issue body lines."""
    return {kind.lower(): text.strip() for kind, text in LINE.findall(body or "")}


def thousands(text: str) -> float | None:
    """Return the k tokens in a line, or None."""
    found = TOKENS.search(text or "")
    return float(found.group(1)) if found else None


def ratio(estimate: float | None, actual: float | None) -> float | None:
    """Return actual over estimate, rounded to one decimal, or None when either is missing or zero."""
    return round(actual / estimate, 1) if estimate and actual is not None else None


def flag(value: float | None) -> str:
    """Return a short flag for a ratio outside 0.5 to 1.5."""
    return "" if value is None or 0.5 <= value <= 1.5 else ("  over: estimate more next time" if value > 1.5 else "  under: estimate less next time")


def effort_problem(issue: int, column: str, body: str) -> str:
    """Return what a move into the column still needs (an Estimate for In Development, an Actual for Acceptance), or an empty string."""
    if issue < EFFORT_FROM:
        return ""
    lines = parse(body)
    if column == "In Development" and "estimate" not in lines:
        return f"#{issue} has no `Estimate:` line: run scripts/dev.sh board effort estimate {issue} \"build 120k tokens, 25 min (why)\""
    if column == "Acceptance" and "actual" not in lines:
        return f"#{issue} has no `Actual:` line: run scripts/dev.sh board effort actual {issue} \"build 118k tokens, 37 tool calls, 21 min (PR #n)\""
    return ""


def gh(*args: str) -> str:
    """Run gh and return stdout."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(explain(done.stderr))
    return done.stdout


def issue_body(number: int) -> str:
    """Read an issue body."""
    return json.loads(gh("issue", "view", str(number), "--repo", REPO, "--json", "body"))["body"] or ""


def add_line(number: int, kind: str, text: str) -> None:
    """Append (or replace) the Estimate:/Actual: line of an issue."""
    body = re.sub(rf"(?im)^{kind}:.*\n?", "", issue_body(number)).rstrip()
    gh("issue", "edit", str(number), "--repo", REPO, "--body", f"{body}\n\n{kind}: {text}\n")
    print(f"#{number} {kind}: {text}")
    write_fields(number, parse(issue_body(number)))


def write_fields(number: int, lines: dict[str, str]) -> None:
    """Write the Estimate, Actual and Ratio NUMBER fields of the card from its lines (skips what is missing)."""
    from fields import set_field  # noqa: PLC0415

    est, act = thousands(lines.get("estimate", "")), thousands(lines.get("actual", ""))
    ratio_now = ratio(est, act)
    quarter = None if ratio_now is None else round(ratio_now * 4) / 4  # GitHub stores a float32: quarters are exact, 1.2 is not
    for name, value in (("Estimate (k tokens)", est), ("Actual (k tokens)", act), ("Ratio", quarter)):
        if value is not None:
            try:
                set_field(number, name, f"{value:g}")
            except RuntimeError as error:
                print(f"#{number} {name}: not written ({error})")


def report(dry: bool) -> int:
    """Print the table and (unless dry) write the NUMBER fields."""
    issues = json.loads(gh("issue", "list", "--repo", REPO, "--state", "all", "--limit", "200", "--json", "number,title,body"))
    rows = []
    for item in sorted(issues, key=lambda i: i["number"]):
        lines = parse(item["body"])
        if lines:
            est, act = thousands(lines.get("estimate", "")), thousands(lines.get("actual", ""))
            rows.append((item["number"], item["title"][:28], est, act, ratio(est, act)))
    if not dry:
        for number, _, _, _, _ in rows:
            write_fields(number, parse(next(i["body"] for i in issues if i["number"] == number)))
    print("card  title                         estimate  actual  ratio")
    for number, title, est, act, value in rows:
        print(f"#{number:<4} {title:<29} {f'{est:g}k' if est else '-':<9} {f'{act:g}k' if act else '-':<7} {value if value is not None else 'open'}{flag(value)}")
    done = [r[4] for r in rows if r[4] is not None]
    print(f"Average ratio: {sum(done) / len(done):.1f} ({len(done)} cards). Over 1.5 means estimate more next time." if done else "No finished cards with both lines yet.")
    return 0


def main(argv: list[str]) -> int:
    """Run estimate, actual or report."""
    if argv[:1] in (["estimate"], ["actual"]) and len(argv) >= 3:
        add_line(int(argv[1]), argv[0].capitalize(), " ".join(a for a in argv[2:] if not a.startswith("--")))
        return 0
    if argv[:1] == ["report"]:
        return report("--dry-run" in argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
