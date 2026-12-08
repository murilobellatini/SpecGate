"""Tests of the obsolete-branch rule on a throwaway git repository, offline."""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "board"))
import clean_branches as cb  # noqa: E402


def run(root: Path, *args: str) -> None:
    """Run git in the throwaway repo."""
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=root, check=True, capture_output=True)


def commit(root: Path, name: str, text: str) -> None:
    """Write a file and commit it."""
    (root / name).write_text(text)
    run(root, "add", name)
    run(root, "commit", "-qm", f"change {name}")


def test_changes_already_in_main_make_a_branch_obsolete(tmp_path: Path, monkeypatch: object) -> None:
    """A branch whose files match main (after a squash) is obsolete; one with unmerged work, a worktree or an open PR is kept."""
    run(tmp_path, "init", "-q", "-b", "main")
    commit(tmp_path, "a.txt", "one")
    run(tmp_path, "switch", "-qc", "done-work")
    commit(tmp_path, "b.txt", "two")
    run(tmp_path, "switch", "-q", "main")
    commit(tmp_path, "b.txt", "two")  # the squash: same content, another commit
    run(tmp_path, "switch", "-qc", "open-work")
    commit(tmp_path, "c.txt", "three")
    run(tmp_path, "switch", "-q", "main")
    run(tmp_path, "worktree", "add", "-q", str(tmp_path.parent / "wt"), "-b", "in-use")
    monkeypatch.chdir(tmp_path)  # type: ignore[attr-defined]
    keep = cb.KEEP | cb.worktree_branches()
    assert "in-use" in keep
    assert cb.merged_locals(keep, "main") == {"done-work"}
    assert cb.merged_locals(keep | {"done-work"}, "main") == set()
