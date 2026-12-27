"""Tests of the kit update script, offline, in a temporary git repo."""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "setup"))
import update_kit as uk  # noqa: E402


@pytest.mark.parametrize(("source", "wanted"), [("gh:murilobellatini/SpecGate", "gh:murilobellatini/SpecGate"), ("/tmp/kit", uk.KIT_URL)])
def test_pointing_at_github_leaves_the_tree_clean(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str, wanted: str) -> None:
    """v0.41.1: copier refuses a dirty tree, so a rewrite of the source is committed, and `gh:` needs none."""
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for key in ("user.name", "user.email"):
        subprocess.run([*git, "config", key, "t@t"], check=True)
    (tmp_path / ".copier-answers.yml").write_text(f"_src_path: {source}\n")
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "feat: init"], check=True)
    monkeypatch.setattr(uk, "ROOT", tmp_path)
    uk.use_github_source()
    assert (tmp_path / ".copier-answers.yml").read_text() == f"_src_path: {wanted}\n"
    assert subprocess.run([*git, "status", "--porcelain"], capture_output=True, text=True).stdout == ""
