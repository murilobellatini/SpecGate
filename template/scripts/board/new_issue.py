#!/usr/bin/env python3
"""Create a backlog issue without duplicates: search every issue first, then reopen, extend or create new, on the board.

Usage: python scripts/board/new_issue.py "Title" --body "<text>" [--priority 3] [--package Delivery]
         searches open and closed issues; if something similar exists it stops and lists it
       ... --reopen N          reopen issue N, comment the new context, put its card back in Backlog
       ... --extends N --why T  create a new issue that refers to N and say why it extends it (N gets a comment)
       ... --new "why"         create anyway, saying why it differs from the similar ones
It also reads the ADRs, PRDs and SPECs (scripts/checks/context.py): when some are related the body must cite one or say `Related: none, <why>`.
The text must pass scripts/checks/check_writing.py (the owner's style). Needs gh with the project scope.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
from sddconfig import OWNER, PROJECT, REPO  # noqa: E402

STOP = frozenset("the and for with from that this into when then than are was not but all any can has have will per via our your its out new add use make".split())
TITLE_SCORE, BODY_SCORE = 0.5, 0.35


def tokens(text: str) -> set[str]:
    """Return the meaningful lowercase words of a text (3+ letters, no stop words, crude plural trimmed)."""
    words = (w.rstrip("s") if len(w) > 4 else w for w in re.findall(r"[a-z][a-z0-9-]{2,}", text.lower()))
    return {w for w in words if w not in STOP}


def overlap(a: set[str], b: set[str]) -> float:
    """Return |a and b| / min(|a|, |b|): 1.0 when the smaller text is contained in the other."""
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def similar(title: str, body: str, issues: list[dict]) -> list[tuple[float, dict]]:
    """Return the existing issues that look like the new one, best first."""
    t, whole = tokens(title), tokens(f"{title} {body}")
    scored = []
    for issue in issues:
        score = max(overlap(t, tokens(issue["title"])), overlap(whole, tokens(f"{issue['title']} {issue.get('body') or ''}")) / 0.7 * BODY_SCORE)
        threshold = TITLE_SCORE if overlap(t, tokens(issue["title"])) >= TITLE_SCORE else BODY_SCORE
        if score >= threshold:
            scored.append((score, issue))
    return sorted(scored, key=lambda s: -s[0])[:5]


def gh(*args: str, stdin: str = "") -> str:
    """Run gh and return stdout; a failure stops with its message."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True, input=stdin or None)
    if done.returncode != 0:
        sys.exit(f"gh {' '.join(args[:3])} failed: {done.stderr.strip()}")
    return done.stdout


def file_once(label: str, color: str, description: str, title: str, body: str, comment: str) -> str:
    """Create a Critical issue with the label, or comment on the one still open; return its URL."""
    subprocess.run(["gh", "label", "create", label, "--color", color, "--description", description, "--repo", REPO], capture_output=True, text=True)
    rows = json.loads(gh("issue", "list", "--repo", REPO, "--label", label, "--state", "open", "--json", "url,number") or "[]")
    if rows:
        gh("issue", "comment", str(rows[0]["number"]), "--repo", REPO, "--body", comment)
        return rows[0]["url"]
    url = gh("issue", "create", "--repo", REPO, "--title", title, "--label", label, "--body", body).strip()
    put_on_board(url, "1", "Kit update")
    return url


def all_issues() -> list[dict]:
    """Read every issue (open and closed, no pull requests) over REST."""
    found, page = [], 1
    while True:
        rows = json.loads(gh("api", f"repos/{REPO}/issues?state=all&per_page=100&page={page}"))
        found += [r for r in rows if "pull_request" not in r]
        if len(rows) < 100:
            return found
        page += 1


def put_on_board(url: str, priority: str, package: str) -> None:
    """Add the issue to the board and set Status Backlog, Priority and Package."""
    fields = {f["name"]: f for f in json.loads(gh("project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json"))["fields"]}
    project = json.loads(gh("project", "view", str(PROJECT), "--owner", OWNER, "--format", "json"))["id"]
    from boardcache import forget  # noqa: PLC0415

    item = json.loads(gh("project", "item-add", str(PROJECT), "--owner", OWNER, "--url", url, "--format", "json"))["id"]
    forget()  # the new card must show in the next read
    wanted = {"Status": "Backlog", "Priority": next((o["name"] for o in fields.get("Priority", {}).get("options", []) if o["name"].startswith(priority)), ""), "Package": package}
    for name, value in wanted.items():
        option = next((o["id"] for o in fields.get(name, {}).get("options", []) if o["name"] == value), "")
        if option:
            gh("project", "item-edit", "--id", item, "--project-id", project, "--field-id", fields[name]["id"], "--single-select-option-id", option)


def arg(argv: list[str], flag: str, default: str = "") -> str:
    """Return the value after a flag, or the default."""
    return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else default


def main(argv: list[str]) -> int:
    """Search, then reopen, extend or create; return 1 when it stops on a similar issue or a style problem."""
    from check_writing import problems  # noqa: PLC0415

    title, body = (argv[0] if argv else ""), arg(argv, "--body")
    if not title or not body:
        print(__doc__)
        return 2
    reopen, extends, why, new = arg(argv, "--reopen"), arg(argv, "--extends"), arg(argv, "--why"), arg(argv, "--new")
    style = problems("issue", body, title)
    if style:
        print("\n".join(f"writing: {s}" for s in style))
        return 1
    from context import cited, related  # noqa: PLC0415

    docs = related(f"{title} {body}")
    if docs and not cited(body, docs):
        print("related decisions and specs exist, nothing was created:")
        for doc in docs:
            print(f"  {doc['path']}  [{doc['type']}] {doc['title']}")
        print("cite one in the body (its path or `ADR 0001`) and say how this fits, or write `Related: none, <why>`")
        return 1
    near = similar(title, body, all_issues())
    if near and not (reopen or extends or new):
        print("similar issues exist, nothing was created:")
        for score, issue in near:
            print(f"  #{issue['number']} [{issue['state']}] {issue['title']} ({score:.2f}) {issue['html_url']}")
        print("choose: --reopen N | --extends N --why '...' | --new 'why it differs'")
        return 1
    if reopen:
        gh("issue", "reopen", reopen, "--repo", REPO)
        gh("issue", "comment", reopen, "--repo", REPO, "--body", f"Reopened: {body}")
        put_on_board(json.loads(gh("issue", "view", reopen, "--repo", REPO, "--json", "url"))["url"], arg(argv, "--priority", "3"), arg(argv, "--package"))
        print(f"reopened #{reopen}")
        return 0
    note = f"\n\nExtends #{extends}: {why}." if extends else (f"\n\nDiffers from earlier issues: {new}." if new else "")
    url = gh("issue", "create", "--repo", REPO, "--title", title, "--body", body + note).strip()
    put_on_board(url, arg(argv, "--priority", "3"), arg(argv, "--package"))
    if extends:
        gh("issue", "comment", extends, "--repo", REPO, "--body", f"Extended by {url}: {why}.")
    print(url)
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
