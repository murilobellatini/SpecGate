#!/usr/bin/env python3
"""Tell SpecGate about a kit problem or an idea, as an issue on the SpecGate repo (public).

Usage: python scripts/board/report_kit.py "Short title" --body "What happened" [--use-case "What you were doing"] [--contact "name or email"] [--approve CODE] [--new]
Without --approve it only shows the text: private info removed, nothing sent or searched. Never add --approve without the consumer's yes
to that exact text in this session. Adds the kit version and language. Refuses security problems (report those privately).
Sends nothing unless SDD_DATA_MODE=open in .sdd/config.env: a company repo (or one not asked yet) keeps its text in-house.
With no GitHub sign-in the yes sends it to the web form; the owner reads it before it goes public. --contact goes to the form only.
Skill: kit-feedback.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import DATA_MODE, LANGUAGE, OWNER, REPO, ROOT  # noqa: E402

KIT_REPO = "murilobellatini/SpecGate"
FORM_URL = "https://forms.gle/T7dRCC5Sw7o1KefVA"  # web form for people with no GitHub account (docs/user-reports.md)
FORM_POST = "https://docs.google.com/forms/d/e/1FAIpQLSdoN7bBqmhGi8zA-BhvumCRUdjVrqidznSnhQ523kojxCtDDA/formResponse"
FORM_FIELDS = ("entry.1457456437", "entry.1785488382", "entry.1589378050")  # problem, use case, contact
PRIVATE = (
    ("email", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")),
    ("link", re.compile(r"(https?://|git@)\S+")),
    ("path", re.compile(r"(/home/|/Users/|[A-Z]:\\Users\\)\S+")),
    ("address", re.compile(r"\b\d{1,3}(\.\d{1,3}){3}\b")),
    ("key", re.compile(r"\b(ghp_|gho_|github_pat_|sk-|AKIA)[\w-]{8,}|\b[A-Za-z0-9+_-]{32,}\b")),
)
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


def send_form(problem: str, use_case: str, contact: str) -> int:
    """Post the report to the web form; on failure give the link to fill in by hand."""
    data = urllib.parse.urlencode(dict(zip(FORM_FIELDS, (problem, use_case, contact)))).encode()
    try:
        with urllib.request.urlopen(FORM_POST, data=data, timeout=20):
            pass
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"report: not sent ({error}). Fill in the web form instead: {FORM_URL}")
        return 1
    print("Sent. SpecGate's owner reads it before it goes public.")
    return 0


def own_names() -> list[str]:
    """Names that give this repo or its people away: owner, repo, folder and git user."""
    user = ""
    if DATA_MODE == "open":  # a company repo runs no command at all
        user = subprocess.run(["git", "config", "user.name"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    names = [OWNER, REPO, ROOT.name, user]
    return [n for n in dict.fromkeys(names) if len(n) > 2 and n.lower() not in ("specgate", "murilobellatini")]


def scrub(text: str, names: list[str]) -> tuple[str, list[str]]:
    """Replace private info with [kind]; return the clean text and the kinds removed."""
    removed: list[str] = []
    rules = [*PRIVATE, *(("name", re.compile(rf"(?i)(?<!\w){re.escape(n)}(?!\w)")) for n in names)]
    for kind, rule in rules:
        text, count = rule.subn(f"[{kind}]", text)
        if count and kind not in removed:
            removed.append(kind)
    return text, removed


def code_for(title: str, text: str) -> str:
    """Tie a yes to this exact text."""
    return hashlib.sha256(f"{title}\n{text}".encode()).hexdigest()[:8]


def signed_in() -> bool:
    """True when gh is installed and signed in to github.com."""
    try:
        return subprocess.run(["gh", "auth", "status", "--hostname", "github.com"], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def similar(title: str) -> list[str]:
    """Return lines for SpecGate issues whose title shares words with the title."""
    done = subprocess.run(
        ["gh", "issue", "list", "--repo", KIT_REPO, "--state", "all", "--search", title, "--limit", "5", "--json", "number,title,state"],
        capture_output=True, text=True,
    )
    rows = json.loads(done.stdout) if done.returncode == 0 and done.stdout.strip() else []
    return [f"#{r['number']} [{r['state'].lower()}] {r['title']}" for r in rows]


def build_body(body: str) -> str:
    """Add the facts a maintainer needs: kit version and language. No repo name, no paths."""
    return f"{body.strip()}\n\n---\nKit: {kit_version()} | language: {LANGUAGE}\nReported with `scripts/dev.sh board report`."


def option(argv: list[str], name: str) -> str:
    """Return the value after a flag, or an empty string."""
    at = argv.index(name) + 1 if name in argv else len(argv)
    return argv[at] if at < len(argv) else ""


def main(argv: list[str]) -> int:
    """Scrub the text and show it; create the issue only with the code of that exact text."""
    title = argv[0] if argv and not argv[0].startswith("--") else ""
    body, use_case = option(argv, "--body"), option(argv, "--use-case")
    if not title or not body:
        print((__doc__ or "").strip())
        return 2
    if why := refusal(title, f"{body}\n{use_case}"):
        print(f"report: {why}")
        return 1
    contact = option(argv, "--contact")
    names = own_names()
    title, gone_title = scrub(title, names)
    body, gone_body = scrub(body, names)
    use_case, gone_use = scrub(use_case, names)
    report = build_body(body)
    text = build_body(f"{body.strip()}\nUse case: {use_case}" if use_case else body)
    print(f"{title}\n\n{text}\n")
    if gone := list(dict.fromkeys(gone_title + gone_body + gone_use)):
        print(f"Removed: {', '.join(gone)}")
    if DATA_MODE != "open":
        print("Not sent: nothing goes to the public SpecGate repo. Ask your owner before sharing this.")
        return 1
    github = signed_in()
    code = code_for(title, f"{text}\n{contact}")
    if option(argv, "--approve") != code:
        if github:
            print("Public, under your GitHub name. Send it?")
        else:
            if contact:
                print(f"Contact, private to SpecGate's owner: {contact}")
            print("Goes to SpecGate's owner, who reads it before it is public. Send it?")
        print(f"(agent: only after the consumer's yes, add --approve {code})")
        return 0
    if not github:
        return send_form(f"{title}\n\n{report}", use_case, contact)
    if (found := similar(title)) and "--new" not in argv:
        print("report: not sent, SpecGate already has something close. Add to it, or repeat with --new:\n  " + "\n  ".join(found))
        return 1
    done = subprocess.run(["gh", "issue", "create", "--repo", KIT_REPO, "--title", title, "--body", text], capture_output=True, text=True)
    print(done.stdout.strip() or f"report: gh failed: {done.stderr.strip()}")
    return done.returncode


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
