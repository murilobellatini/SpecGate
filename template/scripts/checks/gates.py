#!/usr/bin/env python3
"""The three board gates in one file: go, close and open.

Usage: python scripts/checks/gates.py track [--range origin/main..HEAD]
         every commit names an issue (`Refs #n`) whose card is In Development, Acceptance or Done: no hidden work
       python scripts/checks/gates.py go [--draft] --text "<PR body>" | --issue 40
         the card is in In Development and the owner approved it in chat (--draft: a spec PR, also Specification or Spec Review, no approval needed)
       python scripts/checks/gates.py close [--text "<PR body>"]
         closed issues sit in Acceptance, with a reason and ticked checks
       python scripts/checks/gates.py open --text "<PR body>" | --issue 65
         every open check is ticked, or `(owner)` with a link
A step skipped on purpose is allowed only with a `Skipped: <steps, why>` line in the PR body; it passes loudly and CI labels the PR `skipped-step`. Work with no issue never passes.
All need gh (project scope for go and close, issues:read for open). Rule: constitution, Close only via Acceptance.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "board"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sys as _sys
from pathlib import Path as _Path

from sync_board import (  # noqa: E402
    IN_DEVELOPMENT,
    SPEC_REVIEW,
    SPECIFICATION,
    board_cards,
    owner_items,
    stuck_items,
)
from sync_board import problems as close_problems  # noqa: E402

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import GATE_MODE, OWNER, PROJECT, REPO, TRACK_FROM  # noqa: E402

CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)")
CLOSES = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)")

# ---- go

CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)")


SKIPPED = re.compile(r"(?im)^skipped:\s*(\S.*)$")


def skip_reason(body: str) -> str:
    """Return the reason from a `Skipped: <steps and why>` line of the PR body, or an empty string."""
    found = SKIPPED.search(body or "")
    return found.group(1).strip() if found else ""


class GhError(RuntimeError):
    """The gh call failed; the message carries its exit code and stderr."""


def closed_issues(body: str) -> list[int]:
    """Return the issue numbers a pull request body closes, without repeats."""
    return list(dict.fromkeys(int(n) for n in CLOSING.findall(body or "")))


def violations(issues: list[int], statuses: dict[int, str], draft: bool = False) -> list[str]:
    """Return one message per closed issue whose card is not allowed (drafts: also Specification, Spec Review)."""
    if not issues:
        return ["the PR closes no issue: add `Closes #<n>` for a card in In Development"]
    later = {"Acceptance", "Done"} if GATE_MODE != "off" else set()  # gates on: a ready PR waits in Acceptance for the owner's yes
    allowed = {SPECIFICATION, SPEC_REVIEW, IN_DEVELOPMENT} if draft else {IN_DEVELOPMENT} | later
    want = f"one of {', '.join(sorted(allowed))}" if draft or later else f"'{IN_DEVELOPMENT}'"
    return [
        f"#{n} is '{statuses.get(n, 'not on the board')}', not {want}" for n in issues if statuses.get(n) not in allowed
    ]


def board_statuses() -> dict[int, str]:
    """Read issue number -> card status for the whole board through gh."""
    from boardcache import item_list  # noqa: PLC0415

    try:
        items = item_list()["items"]
    except RuntimeError as error:
        raise GhError(f"gh failed: {error}") from error
    return {i["content"]["number"]: i.get("status", "") for i in items if i.get("content", {}).get("number")}


def approval_problems(issues: list[int]) -> list[str]:
    """Return one message per issue without a valid gate 1 approval comment."""
    from approvals import check, issue_comments, last_mover, manual_problem, spec_hash  # noqa: PLC0415
    from sddconfig import AGENT_LOGINS  # noqa: PLC0415

    if GATE_MODE == "off":
        return []
    if GATE_MODE == "manual":
        return [m for n in issues if (m := manual_problem(n, last_mover(n), AGENT_LOGINS))]
    messages = [check(issue_comments(n), 1, n, spec_hash(n)) for n in issues]
    return [m for m in messages if m]


def go_main(argv: list[str]) -> int:
    """Check the issues named by --issue or found in --text; return 1 when one is not in In Development."""
    issues: list[int] = []
    if "--issue" in argv:
        issues = [int(argv[argv.index("--issue") + 1])]
    elif "--text" in argv:
        issues = closed_issues(argv[argv.index("--text") + 1])
    else:
        issues = closed_issues(sys.stdin.read())
    try:
        statuses = board_statuses()
    except GhError as error:
        print(f"gate: {error}")
        return 1
    bad = violations(issues, statuses, draft="--draft" in argv)
    if "--draft" not in argv and not bad:
        bad = approval_problems(
            issues
        )  # gate 1: per SDD_GATE_MODE, the owner's chat approval tied to the spec files, or a move by the owner
    text = argv[argv.index("--text") + 1] if "--text" in argv else ""
    if bad and issues and skip_reason(text) and not any("not 'In Development'" in m or "not one of" in m for m in bad):
        for message in bad:
            print(f"gate: FLAGGED, a step was skipped: {message}")
        print(f"gate: skipped on purpose: {skip_reason(text)}. The owner sees the label `skipped-step` and can step in.")
        flag_all([(n, skip_reason(text)) for n in issues])
        return 0
    for message in bad:
        print(f"gate: {message}")
    if not bad:
        print(f"gate: ok, {', '.join(f'#{n}' for n in issues)} in {IN_DEVELOPMENT}")
    return 1 if bad else 0


# ---- track: no hidden work


COMMIT_REF = re.compile(r"#(\d+)")
TRACKED = {IN_DEVELOPMENT}  # building happens only in In Development, even when the spec review was skipped


def track_problems(messages: list[str], statuses: dict[int, str]) -> list[str]:
    """Return one message per commit that hides work: no issue reference, or a card not in a working column.

    The column is a hard gate: a skipped spec review still means the card is moved to In Development, with a comment.
    """
    found: list[str] = []
    for message in messages:
        if message.startswith("chore(kit): update SpecGate"):
            continue  # the mechanical kit update commit made by `dev.sh update`
        title = message.splitlines()[0] if message else ""
        refs = [int(n) for n in COMMIT_REF.findall(message)]
        if not refs:
            found.append(f"'{title}' names no issue: open one (board new) and add `Refs #<n>`, or the work is hidden")
            continue
        for n in refs:
            status = statuses.get(n, "not on the board")
            if status in TRACKED:
                continue
            found.append(f"'{title}' works on #{n}, which is '{status}': building starts in {IN_DEVELOPMENT}. Move it: scripts/dev.sh board move {n} \"{IN_DEVELOPMENT}\" --note \"...\" [--skipped \"spec, why\"]")
    return found


def skipped_refs(messages: list[str]) -> list[tuple[int, str]]:
    """Return (issue, reason) for every issue named by a commit message that carries a `Skipped:` line."""
    return [(int(n), skip_reason(m)) for m in messages if skip_reason(m) for n in dict.fromkeys(COMMIT_REF.findall(m))]


def flag_all(pairs: list[tuple[int, str]]) -> None:
    """Make each skip visible on the board (field pill, label, comment); a failure only warns."""
    from flag_skipped import flag  # noqa: PLC0415

    for issue, reason in dict.fromkeys(pairs):
        try:
            flag(issue, reason)
        except (RuntimeError, StopIteration) as error:
            print(f"track: could not flag #{issue}: {error}")


def trail_all(messages: list[str], statuses: dict[int, str]) -> list[str]:
    """Return a message per referenced issue whose column no comment records (every move leaves a comment)."""
    from transition import trail_problem  # noqa: PLC0415

    found = []
    for n in sorted({int(x) for m in messages for x in COMMIT_REF.findall(m) if int(x) in statuses}):
        try:
            comments = [c["body"] for c in json.loads(subprocess.run(
                ["gh", "api", f"repos/{REPO}/issues/{n}/comments?per_page=100"], capture_output=True, text=True, check=True).stdout)]
        except (subprocess.CalledProcessError, ValueError):
            continue
        if message := trail_problem(n, statuses[n], comments):
            found.append(message)
    return found


def track_main(argv: list[str]) -> int:
    """Check every commit in the push range (default origin/main..HEAD) against the board."""
    rng = argv[argv.index("--range") + 1] if "--range" in argv else "origin/main..HEAD"
    cmd = ["git", "log", "--format=%B%x00", rng] + ([f"^{TRACK_FROM}"] if TRACK_FROM else [])  # older commits predate the kit
    log = subprocess.run(cmd, capture_output=True, text=True)
    messages = [m.strip() for m in log.stdout.split("\x00") if m.strip()]
    if not messages:
        print("track: no new commits")
        return 0
    try:
        statuses = board_statuses()
    except GhError as error:
        print(f"track: {error}")
        return 1
    found = track_problems(messages, statuses)
    flag_all(skipped_refs(messages))
    found += trail_all(messages, statuses)
    for message in found:
        print(f"track: {message}")
    hard = [m for m in found if not m.startswith("FLAGGED")]
    if not found:
        print(f"track: ok, {len(messages)} commit(s) tracked on the board")
    return 1 if hard else 0


# ---- close


def scoped(cards: list[dict], text: str) -> list[dict]:
    """Keep only the cards of the issues a PR body closes."""
    wanted = {int(n) for n in CLOSES.findall(text or "")}
    return [c for c in cards if c["number"] in wanted]


def close_main(argv: list[str]) -> int:
    """Check the cards (all, or those a PR closes), print one line per problem and the owner's open items."""
    cards = board_cards()
    if "--text" in argv:
        cards = scoped(cards, argv[argv.index("--text") + 1])
    bad = [p for c in cards for p in close_problems(c)]
    for c in cards:
        for item in owner_items(c) if c["status"] == "Acceptance" else []:
            print(f"#{c['number']}: owner to tick: {item}")
    for line in bad:
        print(line)
    print("close gate: " + (f"failed, {len(bad)} problem{'s' * (len(bad) != 1)}" if bad else "ok"))
    return 1 if bad else 0


# ---- open


def issue_numbers(text: str) -> list[int]:
    """Return the issue numbers a PR body closes, without repeats."""
    return list(dict.fromkeys(int(n) for n in CLOSES.findall(text or "")))


def issue_body(number: int) -> str:
    """Read one issue body over REST (no GraphQL)."""
    done = subprocess.run(["gh", "api", f"repos/{REPO}/issues/{number}"], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"gh failed for #{number} (exit {done.returncode}): {done.stderr.strip()}")
    return json.loads(done.stdout).get("body") or ""


def problems(number: int, body: str) -> list[str]:
    """Return one message per open item nobody owns, naming the issue and the item."""
    return [
        f"#{number}: open item with no owner link: {item}. Tick it, or end it with (owner) and a link."
        for item in stuck_items(body)
    ]


def open_main(argv: list[str]) -> int:
    """Check the issues named by --issue or closed in --text; return 1 when any item is stuck."""
    if "--issue" in argv:
        numbers = [int(argv[argv.index("--issue") + 1])]
    else:
        numbers = issue_numbers(argv[argv.index("--text") + 1] if "--text" in argv else sys.stdin.read())
    try:
        bad = [p for n in numbers for p in problems(n, issue_body(n))]
    except RuntimeError as error:
        print(f"open items: {error}")
        return 1
    for line in bad:
        print(line)
    print("open items: " + (f"failed, {len(bad)} problem{'s' * (len(bad) != 1)}" if bad else "ok"))
    return 1 if bad else 0


COMMANDS = {"track": track_main, "go": go_main, "close": close_main, "open": open_main}


def main(argv: list[str]) -> int:
    """Run the named gate (go, close or open) with the rest of the arguments."""
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
