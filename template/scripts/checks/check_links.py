#!/usr/bin/env python3
"""Check that repo links in a text (issue, pull request, comment) really exist.

Usage: python scripts/checks/check_links.py --text "..."      or   python scripts/checks/check_links.py <file>
Rule: a link to a file must open, and keep opening after the merge. Link a file by its commit (blob/<sha>/<path>, from
`git rev-parse HEAD`), by a tag, or by main once merged. Never by a branch name: branches are deleted after the merge.
Checks files, folders, issues and pull requests of this repo through the GitHub API (needs gh).
"""

from __future__ import annotations

import re
import subprocess
import sys
import sys as _sys
from pathlib import Path
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import GH_HOST, REPO  # noqa: E402

FILE_LINK = re.compile(rf"https://{re.escape(GH_HOST)}/{REPO}/(?:blob|tree)/([^\s)\]]+)")
ITEM_LINK = re.compile(rf"https://{re.escape(GH_HOST)}/{REPO}/(?:issues|pull)/(\d+)")


def find_links(text: str) -> list[str]:
    """Return the API paths to check for every repo link in the text."""
    paths = [f"repos/{REPO}/issues/{n}" for n in ITEM_LINK.findall(text)]
    for ref_and_path in FILE_LINK.findall(text):
        ref_and_path = ref_and_path.split("#")[0].rstrip(".,;:")
        paths.append(ref_and_path)
    return list(dict.fromkeys(paths))


SHA = re.compile(r"^[0-9a-f]{7,40}$")
TAG = re.compile(r"^v\d+(\.\d+)*$")


def branch_link(path: str) -> bool:
    """True when the file link names a branch (not main, a tag or a commit): it breaks once the branch is deleted."""
    parts = path.split("/")
    if parts[0] == "repos" or len(parts) < 2:
        return False
    ref = parts[0]
    return not (ref in ("main", "master") or SHA.match(ref) or TAG.match(ref))


def exists(path: str) -> bool:
    """True when GitHub knows the issue, or the file exists on its branch."""
    if path.startswith("repos/"):
        return _gh(path)
    parts = path.split("/")
    # Branch names can hold slashes (fix/topic): try the longest branch first.
    for cut in range(len(parts) - 1, 0, -1):
        ref, file = "/".join(parts[:cut]), "/".join(parts[cut:])
        if _gh(f"repos/{REPO}/contents/{file}?ref={ref}"):
            return True
    return False


def _gh(api_path: str) -> bool:
    """Gh."""
    done = subprocess.run(["gh", "api", api_path], capture_output=True, text=True, check=False)
    return done.returncode == 0


def main(argv: list[str]) -> int:
    """Main."""
    if len(argv) >= 2 and argv[0] == "--text":
        text = argv[1]
    elif argv:
        text = Path(argv[0]).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    links = find_links(text)
    fragile = [p for p in links if branch_link(p)]
    broken = [p for p in links if p not in fragile and not exists(p)]
    for p in fragile:
        print(f"fragile link: {p} names a branch, which is deleted after the merge")
    for p in broken:
        print(f"broken link: {p}")
    if broken or fragile:
        print("Link files by commit (blob/<sha>/..., `git rev-parse HEAD`), by tag, or by main after the merge.")
    return 1 if broken or fragile else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
