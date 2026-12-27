"""Tests of the kit-edit check, offline, in temporary git repos."""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "checks"))
import check_kit_files as ck  # noqa: E402


def git(repo: Path, *args: str) -> None:
    """Run git quietly in a repo."""
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True)


def commit(repo: Path, message: str, **files: str) -> None:
    """Write the files (`__` stands for `/`) and commit them."""
    for name, text in files.items():
        (repo / name.replace("__", "/")).parent.mkdir(parents=True, exist_ok=True)
        (repo / name.replace("__", "/")).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


@pytest.fixture()
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repo on `main` with a manifest listing scripts/kit.sh, as the working folder."""
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    commit(tmp_path, "chore: start", **{".sdd__kit-files.txt": "scripts/kit.sh\n", "scripts__kit.sh": "1\n", "app.py": "1\n"})
    git(tmp_path, "checkout", "-q", "-b", "feat/x")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def run() -> int:
    """Run the check against main."""
    return ck.main(["--base", "main"])


def test_kit_edit_without_trailer_fails(repo: Path) -> None:
    """A commit that edits a manifest file with no trailer fails."""
    commit(repo, "fix: tweak", **{"scripts__kit.sh": "2\n"})
    assert run() == 1


def test_kit_edit_with_trailer_passes(repo: Path) -> None:
    """The same edit with a `Kit-edit:` trailer passes."""
    commit(repo, "fix: tweak\n\nKit-edit: the hook broke on tags", **{"scripts__kit.sh": "2\n"})
    assert run() == 0


def test_kit_update_commit_with_only_kit_files_passes(repo: Path) -> None:
    """A chore(kit) commit that touches only manifest files passes."""
    commit(repo, "chore(kit): update SpecGate to 1.0", **{"scripts__kit.sh": "2\n"})
    assert run() == 0


def test_kit_update_commit_with_other_files_fails(repo: Path) -> None:
    """A chore(kit) commit that also touches a project file fails."""
    commit(repo, "chore(kit): update SpecGate to 1.0", **{"scripts__kit.sh": "2\n", "app.py": "2\n"})
    assert run() == 1


def test_no_manifest_is_skipped(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A repo with no manifest prints the skip line and passes."""
    (repo / ".sdd" / "kit-files.txt").unlink()
    assert run() == 0
    assert "no manifest, skipped" in capsys.readouterr().out


def test_kit_update_commit_may_delete_move_and_document(repo: Path) -> None:
    """v0.41.1: an update removes old manifest paths, changes the manifest, baselines and the kit's docs."""
    (repo / "scripts" / "kit.sh").unlink()
    commit(
        repo,
        "chore(kit): update SpecGate to 1.0",
        **{".sdd__kit-files.txt": "scripts/new.sh\n", "scripts__new.sh": "1\n", ".sdd__kit-extras.txt": "docs/modes.md\n",
           "docs__modes.md": "m\n", ".sdd__shapes.baseline": "b\n"},
    )
    assert run() == 0


def test_kit_update_commit_may_not_touch_the_repo_own_docs(repo: Path) -> None:
    """v0.41.1: a doc the kit does not own is still another file."""
    commit(repo, "chore(kit): update SpecGate to 1.0", **{".sdd__kit-extras.txt": "docs/modes.md\n", "docs__mine.md": "m\n"})
    assert run() == 1


def test_kit_update_commit_may_write_extras_and_create_seeds(repo: Path) -> None:
    """v0.41.1: workflows are rewritten by an update; a `+` file is the repo's own and may only be created."""
    listing = ".github/workflows/ci.yml\n+SECURITY.md\n"
    commit(repo, "chore(kit): update SpecGate to 1.0", **{".sdd__kit-extras.txt": listing, ".github__workflows__ci.yml": "1\n", "SECURITY.md": "1\n"})
    assert run() == 0
    commit(repo, "chore(kit): update SpecGate to 1.1", **{"SECURITY.md": "2\n"})
    assert run() == 1
