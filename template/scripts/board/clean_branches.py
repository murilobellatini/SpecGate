#!/usr/bin/env python3
"""Delete branches whose work is finished, locally and on GitHub, so the repo shows only work in progress.

Usage: python scripts/board/clean_branches.py [--dry-run] [--local]
A branch is finished when its pull request is merged or closed, and no PR for it is open. Squash merges leave
branches that git cannot see as merged, so one `gh pr list` call decides. `--local` skips GitHub and only drops
local branches whose remote is gone. Never touches main or the branch you are on. Runs from the pre-push hook (local)
and from CI on main (remote).
"""

from __future__ import annotations

import json
import subprocess
import sys

KEEP = {"main", "master"}


def git(*args: str) -> str:
    """Run git and return its output (empty on failure)."""
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def finished_branches(prs: list[dict]) -> set[str]:
    """Return branch names that have a merged or closed PR and no open one."""
    open_heads = {p["headRefName"] for p in prs if p["state"] == "OPEN"}
    return {p["headRefName"] for p in prs if p["state"] in ("MERGED", "CLOSED")} - open_heads - KEEP


def gone_locals() -> set[str]:
    """Return local branches whose upstream was deleted on the remote."""
    rows = git("for-each-ref", "--format=%(refname:short) %(upstream:track)", "refs/heads").splitlines()
    return {r.split()[0] for r in rows if "[gone]" in r}


def remote_branches() -> set[str]:
    """Return the branch names on origin."""
    return {b.removeprefix("origin/") for b in git("branch", "-r", "--format=%(refname:short)").split() if "->" not in b} - {"origin", "HEAD"}


def main(argv: list[str]) -> int:
    """Delete finished branches; print one line each."""
    dry, local_only = "--dry-run" in argv, "--local" in argv
    git("fetch", "--prune", "origin")
    current = git("rev-parse", "--abbrev-ref", "HEAD")
    done = gone_locals()
    remote = set()
    if not local_only:
        listed = subprocess.run(
            ["gh", "pr", "list", "--state", "all", "--limit", "200", "--json", "headRefName,state"], capture_output=True, text=True
        )
        if listed.returncode != 0:
            print(f"clean: skipped GitHub ({listed.stderr.strip()[:80]})")
        else:
            done |= finished_branches(json.loads(listed.stdout))
            remote = done & remote_branches()
    for name in sorted(done - KEEP - {current}):
        local = name in git("branch", "--format=%(refname:short)").split()
        if local:
            print(f"clean: local {name}")
            if not dry:
                git("branch", "-D", name)
        if name in remote:
            print(f"clean: remote {name}")
            if not dry:
                git("push", "origin", "--delete", name)
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
