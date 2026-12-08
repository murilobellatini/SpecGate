"""Tests of the green test cache, offline, in temporary git repos."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "checks"))
import green_cache as gc  # noqa: E402


@pytest.fixture()
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A git repo with one tracked file, as the working folder."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "a.py").write_text("x = 1\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "a.py"], check=True)
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("SDD_FORCE_TESTS", raising=False)
    return tmp_path


def test_hash_changes_with_a_tracked_file(repo: Path) -> None:
    """An uncommitted edit of a tracked file gives another hash."""
    before = gc.code_hash()
    (repo / "a.py").write_text("x = 2\n")
    assert gc.code_hash() != before


def test_mark_then_hit_and_a_change_misses(repo: Path) -> None:
    """A marked code hits; after an edit it misses."""
    assert gc.main(["hit"]) == 1
    assert gc.main(["mark"]) == 0
    assert gc.main(["hit"]) == 0
    (repo / "a.py").write_text("x = 3\n")
    assert gc.main(["hit"]) == 1


def test_force_ignores_the_cache(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """--force and SDD_FORCE_TESTS=1 both make a marked code miss."""
    gc.main(["mark"])
    assert gc.main(["hit", "--force"]) == 1
    monkeypatch.setenv("SDD_FORCE_TESTS", "1")
    assert gc.main(["hit"]) == 1


def test_cache_keeps_twenty_entries_in_the_common_folder(repo: Path) -> None:
    """After 25 distinct marks the file holds the last 20."""
    for i in range(25):
        (repo / "a.py").write_text(f"x = {i}\n")
        gc.main(["mark"])
    entries = json.loads((repo / ".git" / "sdd-green.json").read_text())
    assert len(entries) == 20
    assert entries[-1]["hash"] == gc.code_hash()
