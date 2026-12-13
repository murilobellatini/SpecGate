#!/usr/bin/env python3
"""Every link that leaves the project ends its text with the arrow ↗, so readers know they are leaving.

Usage: python scripts/checks/check_external.py [--root DIR] [files...]
Rule: a markdown link `[text](https://...)` to another site needs `↗` at the end of its text. Exempt: image and badge links,
links to this repo itself, code blocks and inline code. Exit 1 with one line per link.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

LINK = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+)(?:\s+\"[^\"]*\")?\)")
ARROW = "↗"
SKIP = (".pytest_cache", "node_modules", ".venv", "CHANGELOG.md")


def own_repo(root: Path) -> str:
    """Return `owner/repo` from .sdd/config.env, or an empty string."""
    cfg = root / ".sdd" / "config.env"
    values = dict(re.findall(r"^(SDD_\w+)=(.*)$", cfg.read_text(), re.M)) if cfg.exists() else {}
    return f"{values.get('SDD_OWNER', '')}/{values.get('SDD_REPO', '')}".strip('"/')


def own_host(root: Path) -> str:
    """Return the repo's git host from .sdd/config.env (SDD_GH_HOST), github.com when unset."""
    cfg = root / ".sdd" / "config.env"
    values = dict(re.findall(r"^(SDD_\w+)=(.*)$", cfg.read_text(), re.M)) if cfg.exists() else {}
    return values.get("SDD_GH_HOST", "").strip('"') or "github.com"


def problems(text: str, repo: str = "", host: str = "github.com") -> list[str]:
    """Return one message per outside link whose text lacks the arrow; links into the repo on its host are inside."""
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    prose = re.sub(r"`[^`\n]*`", "", prose)
    prose = re.sub(r"!\[[^\]]*\]\([^)]*\)", "IMG", prose)
    found = []
    for label, url in LINK.findall(prose):
        if label == "IMG":
            continue
        if repo and url.startswith(f"https://{host}/{repo}"):
            continue
        if not label.rstrip("* ").endswith(ARROW):
            found.append(f"[{label}]({url}) leaves the project: end the link text with ' {ARROW}'")
    return found


def files(root: Path) -> list[Path]:
    """Return tracked and new markdown files."""
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md", "*.md.jinja"],
                         cwd=root, capture_output=True, text=True).stdout.split("\n")
    return [root / p for p in out if p and not any(s in p for s in SKIP)]


def main(argv: list[str]) -> int:
    """Check the files and print the broken links."""
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    named = [Path(a) for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--root")]
    repo, host, bad = own_repo(root), own_host(root), 0
    for path in named or files(root):
        for msg in problems(path.read_text(), repo, host):
            print(f"{path}: {msg}")
            bad += 1
    print(f"external links: {'failed, ' + str(bad) if bad else 'ok'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
