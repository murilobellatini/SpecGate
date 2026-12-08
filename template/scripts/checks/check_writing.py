#!/usr/bin/env python3
"""The owner's writing style, enforced: short, lead paragraph first, no filler shapes.

Usage: python scripts/checks/check_writing.py issue --title "Save drafts offline" --body "<text>"
       python scripts/checks/check_writing.py comment|pr --text "<text>"
       python scripts/checks/check_writing.py release [--version 1.2.0]    the CHANGELOG entry that becomes the release notes
Rules (skill `write-short`): the text opens with a lead paragraph of at most 3 sentences and 60 words, no heading or bullet above it;
no sub-bullets; no em dashes; length caps (issue 250 words, comment 120, release 120); an issue title has at most 6 words and an issue
ends with a PRD line. Security reports and secrets never go in an issue or comment (private advisory only). Exit 1 with one line per broken rule.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd() if (Path.cwd() / "CHANGELOG.md").exists() else Path(__file__).resolve().parents[2]
CAPS = {"issue": 250, "comment": 120, "release": 200, "pr": 250}
BULLET_WORDS = 25  # one release bullet says one thing
LEAD_WORDS, LEAD_SENTENCES, TITLE_WORDS = 60, 3, 6
OPENERS = ("#", "-", "*", "|", ">", "```", "[ ]", "<!--")
EM_DASH = "—"


def lead_of(text: str) -> str:
    """Return the first paragraph, skipping hidden comment lines."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    paragraphs = [p for p in paragraphs if not p.startswith("<!--")]
    return paragraphs[0] if paragraphs else ""


def sentences(paragraph: str) -> int:
    """Count the sentences of a paragraph (a full stop, question or exclamation mark followed by a space or the end)."""
    return len(re.findall(r"[.!?](?:\s|$)", paragraph)) or 1


SECURITY_WORDS = re.compile(r"(?i)\b(vulnerabilit\w*|CVE-\d{4}-\d+|exploit\w*|zero-day|remote code execution|sql injection|xss|credential leak)\b")
SECRET_SHAPES = re.compile(r"ghp_\w{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY")
SECURITY_MSG = "looks like a security report or a secret: never put it in an issue or comment. Use the private advisory (SECURITY.md)"


def problems(kind: str, text: str, title: str = "") -> list[str]:
    """Return one message per broken rule of the style, for an issue, comment, pr or release text."""
    found: list[str] = []
    if kind in ("issue", "comment") and (SECURITY_WORDS.search(f"{title} {text}") or SECRET_SHAPES.search(text)):
        found.append(SECURITY_MSG)
    lead = lead_of(text)
    if not lead:
        return ["empty: open with a lead paragraph of what and why"]
    if lead.startswith(OPENERS):
        found.append("open with a lead paragraph (what and why), not a heading, bullet, table or code block")
    elif len(lead.split()) > LEAD_WORDS or sentences(lead) > LEAD_SENTENCES:
        found.append(f"lead paragraph is too long: at most {LEAD_SENTENCES} sentences and {LEAD_WORDS} words")
    if re.search(r"^[ \t]{2,}[-*] ", text, re.M):
        found.append("no sub-bullets: one level of bullets only")
    if EM_DASH in text or EM_DASH in title:
        found.append("no em dashes: use a full stop or a comma")
    words = len(re.sub(r"https?://\S+", "x", text).split())
    if words > CAPS[kind]:
        found.append(f"too long: {words} words, the cap for {kind} is {CAPS[kind]}: cut filler and history")
    if kind == "release":
        bullets = re.findall(r"(?m)^- (.+)$", text)
        if not bullets:
            found.append("release notes need bullets after the lead: one line per thing it brings (what a reader gets)")
        found += [f"release bullet is too long ({len(b.split())} words, at most {BULLET_WORDS}): {b[:40]}" for b in bullets if len(b.split()) > BULLET_WORDS]
    if kind == "issue":
        if title and len(title.split()) > TITLE_WORDS:
            found.append(f"title has {len(title.split())} words, at most {TITLE_WORDS}")
        if not re.search(r"(?im)^(PRD:|No PRD)", text):
            found.append("end with a PRD line: `PRD: specs/releases/PRD-vX.Y.Z.md` or `No PRD: <why>`")
    return found


def heading_version(line: str) -> str:
    """Return the version of a changelog heading: `## 1.2.0`, `## 1.2.0 - 2026-01-01` and Keep a Changelog `## [1.2.0] - 2026-01-01`."""
    found = re.match(r"##\s+\[?v?(\d+\.\d+\.\d+)\]?", line)
    return found.group(1) if found else line[3:].strip()


def already_released(version: str, root: Path = ROOT) -> bool:
    """Return True when a git tag for the version exists: released notes are history, not judged."""
    done = subprocess.run(["git", "tag", "--list", f"v{version}", version], cwd=root, capture_output=True, text=True)
    return bool(done.stdout.strip())


def release_text(version: str = "", root: Path = ROOT) -> str:
    """Return the CHANGELOG entry of the version (default: VERSION), without its heading."""
    version = version or (root / "VERSION").read_text().strip()
    lines, keep = [], False
    for line in (root / "CHANGELOG.md").read_text().splitlines():
        if line.startswith("## "):
            keep = heading_version(line) == version
            continue
        if keep:
            lines.append(line)
    return "\n".join(lines).strip()


def arg(argv: list[str], flag: str, default: str = "") -> str:
    """Return the value after a flag, or the default."""
    return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else default


def main(argv: list[str]) -> int:
    """Check one text; print the broken rules and return 1 when there are any."""
    kind = argv[0] if argv and argv[0] in CAPS else ""
    if not kind:
        print(__doc__)
        return 2
    if kind == "release":
        version = arg(argv, "--version") or (ROOT / "VERSION").read_text().strip()
        if already_released(version):
            print(f"writing (release): ok, {version} is already tagged")
            return 0
        text, title = release_text(version), ""
    else:
        text, title = arg(argv, "--body") or arg(argv, "--text") or sys.stdin.read(), arg(argv, "--title")
    found = problems(kind, text, title)
    for line in found:
        print(f"writing ({kind}): {line}")
    print(f"writing ({kind}): " + (f"failed, {len(found)} problem{'s' * (len(found) != 1)}" if found else "ok"))
    return 1 if found else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
