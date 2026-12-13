#!/usr/bin/env python3
"""Tell SpecGate about a kit problem or an idea, as an issue on the SpecGate repo (public).

Usage: python scripts/board/report_kit.py "Short title" --body "What happened, the command, the message" [--dry-run]
Adds the kit version and language itself. Searches open and closed SpecGate issues first and stops when one looks the same.
Refuses text that looks like a secret, and tells you to use the private security advisory instead. Needs gh.
Sends nothing unless SDD_DATA_MODE=open in .sdd/config.env: a company repo (or one not asked yet) keeps its text in-house.
Skill: kit-feedback.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import DATA_MODE, LANGUAGE, ROOT  # noqa: E402

KIT_REPO = "murilobellatini/SpecGate"
SECRET = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|private key|BEGIN [A-Z ]*KEY|ghp_\w+|sk-\w{10,})")
SECURITY = re.compile(r"(?i)\b(vulnerab\w*|exploit|CVE-\d+|security hole)\b")


def kit_version() -> str:
    """Return the kit version recorded in .copier-answers.yml, or `unknown`."""
    answers = ROOT / ".copier-answers.yml"
    for line in answers.read_text().splitlines() if answers.exists() else []:
        if line.startswith("_commit:"):
            return line.split(":", 1)[1].strip()
    return "unknown"


def refusal(title: str, body: str) -> str:
    """Return why the text must not go to a public issue, or an empty string."""
    text = f"{title}\n{body}"
    if SECURITY.search(text):
        return "this looks like a security problem: report it privately at https://github.com/murilobellatini/SpecGate/security/advisories/new"
    if SECRET.search(text):
        return "the text looks like it holds a secret or a key: remove it, the issue is public"
    return ""


def similar(title: str) -> list[str]:
    """Return lines for SpecGate issues whose title shares words with the title."""
    done = subprocess.run(
        ["gh", "issue", "list", "--repo", KIT_REPO, "--state", "all", "--search", title, "--limit", "5", "--json", "number,title,state"],
        capture_output=True, text=True,
    )
    import json  # noqa: PLC0415

    rows = json.loads(done.stdout) if done.returncode == 0 and done.stdout.strip() else []
    return [f"#{r['number']} [{r['state'].lower()}] {r['title']}" for r in rows]


def build_body(body: str) -> str:
    """Add the facts a maintainer needs: kit version and language. No repo name, no paths."""
    return f"{body.strip()}\n\n---\nKit: {kit_version()} | language: {LANGUAGE}\nReported with `scripts/dev.sh board report`."


def main(argv: list[str]) -> int:
    """Check the text, look for a duplicate, then create the issue (or only show it with --dry-run)."""
    args = [a for a in argv if not a.startswith("--")]
    body = argv[argv.index("--body") + 1] if "--body" in argv else ""
    title = next((a for a in args if a != body), "")
    if not title or not body:
        print((__doc__ or "").strip())
        return 2
    if DATA_MODE != "open":
        print("report: this repo keeps its data in-house (SDD_DATA_MODE is not open), so nothing goes to the public SpecGate repo. "
              "Tell the owner; set SDD_DATA_MODE=open in .sdd/config.env only if your company allows it.")
        return 1
    if why := refusal(title, body):
        print(f"report: {why}")
        return 1
    if found := similar(title):
        print("report: SpecGate already has something close. Add to it instead of a new issue:\n  " + "\n  ".join(found))
        if "--new" not in argv:
            return 1
    text = build_body(body)
    if "--dry-run" in argv:
        print(f"{title}\n\n{text}")
        return 0
    done = subprocess.run(["gh", "issue", "create", "--repo", KIT_REPO, "--title", title, "--body", text], capture_output=True, text=True)
    print(done.stdout.strip() or f"report: gh failed: {done.stderr.strip()}")
    return done.returncode


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
