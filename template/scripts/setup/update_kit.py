#!/usr/bin/env python3
"""Bring a newer SpecGate version into this repo on a branch, and open a Critical issue when your edits clash. No AI needed.

Usage: python scripts/setup/update_kit.py [--vcs-ref TAG]       (also: scripts/dev.sh update)
1. Needs a clean working tree. Creates branch `chore/specgate-update-<date>`.
2. Runs `copier update` with inline conflict markers, so your edits and the new version meet in the file.
3. No clash: commits the update on the branch for you to review.
4. A clash (conflict markers or *.rej files): leaves them uncommitted on the branch and creates a board issue, Priority 1 Critical,
   label `kit-update`, listing every file. An AI agent picks it up first (AGENTS.md), resolves each file keeping your intent and
   the kit's rule, and pre-push refuses to push while a marker is left. If the issue already exists it gets a comment instead.
"""

from __future__ import annotations

import datetime
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "board"))
from sddconfig import REPO, ROOT  # noqa: E402

LABEL, TITLE = "kit-update", "Resolve kit update conflicts"
KIT_URL = "https://github.com/murilobellatini/SpecGate"  # where the kit lives; a local path only works on one machine
MARKER = "<<<<<<< "


def run(*args: str) -> subprocess.CompletedProcess[str]:
    """Run a command in the repo and return the finished process."""
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def conflict_files() -> list[str]:
    """Return tracked files that hold a conflict marker, plus any *.rej file, sorted."""
    marked = run("git", "grep", "-l", "-e", f"^{MARKER}", "--", ".").stdout.split()
    rejects = [p.relative_to(ROOT).as_posix() for p in ROOT.glob("**/*.rej") if ".git" not in p.parts]
    return sorted(set(marked) | set(rejects))


def issue_body(files: list[str], branch: str, before: str, after: str) -> str:
    """Return the issue text: what happened, the files, how to resolve, in the owner's style."""
    listed = "\n".join(f"- `{f}`" for f in files)
    return (
        f"The kit update from {before} to {after} clashes with edits made in this repo. Resolve every file on branch `{branch}`, keeping "
        "the repo's intent and the kit's rule.\n\n"
        f"**Files**\n{listed}\n\n"
        "**Check before closing**\n"
        "- [ ] No conflict marker or `.rej` file is left: `git grep -n '^<<<<<<< '` finds nothing (owner)\n"
        "- [ ] The checks pass: `scripts/dev.sh check` (owner)\n\n"
        "Related: none, created by `scripts/setup/update_kit.py` with no AI.\n\n"
        "PRD: No PRD: mechanical merge of a kit update"
    )


def create_issue(files: list[str], branch: str, before: str, after: str) -> str:
    """Create the Critical board issue (or comment on the open one); return its URL."""
    from new_issue import gh, put_on_board  # noqa: PLC0415

    run("gh", "label", "create", LABEL, "--color", "d93f0b", "--description", "A kit update clashed with local edits", "--repo", REPO)
    open_ones = run("gh", "issue", "list", "--repo", REPO, "--label", LABEL, "--state", "open", "--json", "url,number").stdout
    if '"number"' in open_ones:
        import json  # noqa: PLC0415

        found = json.loads(open_ones)[0]
        gh("issue", "comment", str(found["number"]), "--repo", REPO, "--body", f"Another update clashed on `{branch}`: " + ", ".join(files))
        return found["url"]
    url = gh("issue", "create", "--repo", REPO, "--title", TITLE, "--label", LABEL, "--body", issue_body(files, branch, before, after)).strip()
    put_on_board(url, "1", "Kit update")
    return url


def kit_version() -> str:
    """Return the kit version recorded in .copier-answers.yml, or `unknown`."""
    answers = ROOT / ".copier-answers.yml"
    for line in answers.read_text().splitlines() if answers.exists() else []:
        if line.startswith("_commit:"):
            return line.split(":", 1)[1].strip()
    return "unknown"


def use_github_source() -> None:
    """Point `_src_path` at the GitHub URL when it is a local path, so any machine can update."""
    answers = ROOT / ".copier-answers.yml"
    if not answers.exists():
        return
    text = answers.read_text()
    fixed = re.sub(r"(?m)^_src_path:\s*(?!https?://|git@)\S+", f"_src_path: {KIT_URL}", text)
    if fixed != text:
        answers.write_text(fixed)


def main(argv: list[str]) -> int:
    """Update on a branch; open the Critical issue when files clash."""
    if run("git", "status", "--porcelain").stdout.strip():
        print("update: commit or stash your changes first, the update needs a clean tree")
        return 1
    before = kit_version()
    branch = f"chore/specgate-update-{datetime.date.today():%Y%m%d}"
    if run("git", "switch", "-c", branch).returncode != 0:
        print(f"update: could not create branch {branch} (does it exist?)")
        return 1
    use_github_source()
    ref = ["--vcs-ref", argv[argv.index("--vcs-ref") + 1]] if "--vcs-ref" in argv else []
    done = run("copier", "update", "--trust", "--defaults", "--skip-answered", "--conflict", "inline", *ref)
    print((done.stdout + done.stderr).strip()[-600:])
    if done.returncode != 0 and not conflict_files():
        print("update: copier failed without conflicts; the branch is left for you to inspect")
        return 1
    after = kit_version()
    run(sys.executable, "scripts/setup/onboard.py", "--adopt")  # an older repo: set aside what the newer checks would reject
    files = conflict_files()
    if not files:
        run("git", "add", "-A")
        run("git", "commit", "-qm", f"chore(kit): update SpecGate to {after}", "--no-verify")
        print(f"update: clean, committed on {branch}. Review the diff, then push.")
        return 0
    print(f"update: {len(files)} file(s) clash. Left uncommitted on {branch}:\n  " + "\n  ".join(files))
    print("issue: " + create_issue(files, branch, before, after))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
