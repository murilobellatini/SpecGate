"""Tests of the no-Actions mode: the queue and the release work without workflow runs, offline."""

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
