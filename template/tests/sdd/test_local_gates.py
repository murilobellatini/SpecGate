"""Tests of the no-Actions mode: the queue and the release work without workflow runs, offline."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[2] / "scripts"
for sub in ("board", "ci", "lib"):
    sys.path.insert(0, str(root / sub))
import merge_queue as mq  # noqa: E402
import releases  # noqa: E402


def test_queue_waits_for_checks_with_actions(monkeypatch: pytest.MonkeyPatch) -> None:
    """With Actions on, a pull request with no checks yet is pending."""
    monkeypatch.setattr(mq, "GITHUB_ACTIONS", True)
    assert mq.checks_state([]) == "pending"


def test_queue_merges_without_checks_when_actions_are_off(monkeypatch: pytest.MonkeyPatch) -> None:
    """With Actions off, no checks exist, so an empty list is green (the pre-push hook was the check)."""
    monkeypatch.setattr(mq, "GITHUB_ACTIONS", False)
    assert mq.checks_state([]) == "green"


def test_a_red_check_still_blocks_when_actions_are_off(monkeypatch: pytest.MonkeyPatch) -> None:
    """Another tool's red check is still red."""
    monkeypatch.setattr(mq, "GITHUB_ACTIONS", False)
    assert mq.checks_state([{"name": "x", "conclusion": "FAILURE"}]) == "red"


def test_release_is_published_locally_when_actions_are_off(monkeypatch: pytest.MonkeyPatch) -> None:
    """Without Actions, apply creates the tag then the release with gh, and never starts a workflow."""
    calls: list[tuple[str, ...]] = []

    def fake_sh(*args: str) -> str:
        calls.append(args)
        return "# PRD v1.0.0: First" if args[:2] == ("git", "show") else ""

    monkeypatch.setattr(releases, "GITHUB_ACTIONS", False)
    monkeypatch.setattr(releases, "sh", fake_sh)
    monkeypatch.setattr(releases, "release_names", lambda: set())
    monkeypatch.setattr(releases, "notes", lambda tag: "notes")
    releases.apply(releases.Step("tag", "v1.0.0", "abc", True, False))
    flat = [" ".join(c) for c in calls]
    assert any("git/refs" in c for c in flat)
    assert any(c.startswith("gh release create v1.0.0") and "--latest" in c for c in flat)
    assert not any("workflow" in c for c in flat)


def test_release_starts_the_workflow_when_actions_are_on(monkeypatch: pytest.MonkeyPatch) -> None:
    """With Actions on, apply still starts release.yml."""
    calls: list[tuple[str, ...]] = []
    monkeypatch.setattr(releases, "GITHUB_ACTIONS", True)
    monkeypatch.setattr(releases, "sh", lambda *a: calls.append(a) or "")
    releases.apply(releases.Step("release", "v1.0.0", "abc", True, False))
    assert any("workflow" in c for c in calls)


def test_title_falls_back_to_the_tag_without_a_prd(monkeypatch: pytest.MonkeyPatch) -> None:
    """A tag from before the kit has no PRD file: the title is the tag name."""

    def no_file(*args: str) -> str:
        raise RuntimeError("path exists on disk, but not in v0.1.0")

    monkeypatch.setattr(releases, "sh", no_file)
    assert releases.release_title("v0.1.0") == "v0.1.0"


def test_one_failed_tag_does_not_stop_the_next(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Old tags below SDD_RELEASES_FROM are skipped; a failing tag is reported and the newest still goes out."""
    (tmp_path / "VERSION").write_text("0.3.0\n")
    (tmp_path / "CHANGELOG.md").write_text("## 0.3.0\n\nx\n\n## 0.2.0\n\nx\n\n## 0.1.0\n\nx\n")
    done: list[str] = []

    def apply(step: releases.Step) -> None:
        if step.tag == "v0.2.0":
            raise RuntimeError("boom")
        done.append(step.tag)

    monkeypatch.setattr(releases, "ROOT", tmp_path)
    monkeypatch.setattr(releases, "RELEASES_FROM", "0.2.0")
    monkeypatch.setattr(releases, "remote_tags", lambda: set())
    monkeypatch.setattr(releases, "release_names", lambda: set())
    monkeypatch.setattr(releases, "history", lambda: [("a" * 40, "0.2.0"), ("b" * 40, "0.3.0")])
    monkeypatch.setattr(releases, "sh", lambda *a: "c" * 40)
    monkeypatch.setattr(releases, "apply", apply)
    assert releases.tag_main(["--apply"]) == 1
    assert done == ["v0.3.0"]


@pytest.mark.parametrize(("ref", "code"), [("refs/tags/v1.0.0", 0), ("refs/heads/feat/x", 1)])
def test_pre_push_checks_branches_not_tags(tmp_path: Path, ref: str, code: int) -> None:
    """v0.41.1: a tag-only push runs no branch check (every check here fails)."""
    for rel in ("scripts/hooks/pre-push", "scripts/lib/ui.sh"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root.parent / rel, tmp_path / rel)
    (tmp_path / "scripts" / "dev.sh").write_text("#!/bin/sh\nexit 1\n")
    (tmp_path / "scripts" / "dev.sh").chmod(0o755)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    line = f"{ref} {'1' * 40} {ref} {'0' * 40}\n"
    done = subprocess.run(["bash", "scripts/hooks/pre-push"], cwd=tmp_path, input=line, text=True, capture_output=True)
    assert done.returncode == code, done.stdout + done.stderr
