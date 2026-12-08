#!/usr/bin/env python3
"""Delete branches whose work is finished, locally and on GitHub, so the repo shows only work in progress.

Usage: python scripts/board/clean_branches.py [--dry-run] [--local]
A branch is finished when its pull request is merged or closed, and no PR for it is open. Squash merges leave
branches that git cannot see as merged, so one `gh pr list` call decides. A branch with no PR is obsolete when its
changes are already in main (every file it touched has main's content, as after a squash or a cherry-pick).
`--local` skips GitHub and only drops local branches whose remote is gone or whose changes are in main.
Never touches main, the branch you are on, a branch checked out in a worktree, or a branch with an open PR.
Runs from the pre-push and post-merge hooks (local) and from CI on main (remote).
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


def open_heads(prs: list[dict]) -> set[str]:
    """Return branch names that have an open PR."""
    return {p["headRefName"] for p in prs if p["state"] == "OPEN"}


def worktree_branches() -> set[str]:
    """Return branches checked out in any worktree: they are in use."""
    rows = git("worktree", "list", "--porcelain").splitlines()
    return {r.removeprefix("branch refs/heads/") for r in rows if r.startswith("branch refs/heads/")}


def changes_in_main(ref: str, base: str) -> bool:
    """Return True when every file `ref` changed since it left `base` already has base's content."""
    fork = git("merge-base", base, ref)
    if not fork:
        return False
    files = git("diff", "--name-only", fork, ref).splitlines()
    if not files:
        return True  # nothing of its own: it is part of main
    return subprocess.run(["git", "diff", "--quiet", base, ref, "--", *files], capture_output=True).returncode == 0


def merged_locals(skip: set[str], base: str) -> set[str]:
    """Return local branches with no PR whose changes are already in main."""
    names = set(git("branch", "--format=%(refname:short)").split())
    return {b for b in names - skip if changes_in_main(f"refs/heads/{b}", base)}


def merged_remotes(skip: set[str], base: str) -> set[str]:
    """Return remote branches with no open PR whose changes are already in main."""
    return {b for b in remote_branches() - skip if changes_in_main(f"origin/{b}", base)}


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
    base = "origin/main" if git("rev-parse", "--verify", "-q", "origin/main") else "main"
    protected = KEEP | {current} | worktree_branches()
    if not local_only:
        listed = subprocess.run(
            ["gh", "pr", "list", "--state", "all", "--limit", "200", "--json", "headRefName,state"], capture_output=True, text=True
        )
        if listed.returncode != 0:
            print(f"clean: skipped GitHub ({listed.stderr.strip()[:80]})")
        else:
            prs = json.loads(listed.stdout)
            protected |= open_heads(prs)
            done |= finished_branches(prs) | merged_remotes(protected, base)
            remote = done & remote_branches()
    done |= merged_locals(protected, base)
    for name in sorted(done - protected):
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
