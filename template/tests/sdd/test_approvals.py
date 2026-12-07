"""Tests of the chat-approval gate: quote rules, spec hash and the check, all offline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "checks"))
import approvals  # noqa: E402


def make_spec(root: Path, text: str) -> None:
    """Write one PRD that names issue 7."""
    folder = root / "specs" / "releases"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "PRD-v0.1.0.md").write_text(f"**Issue:** [#7](https://x/issues/7)\n{text}")


def test_quote_must_be_owner_words() -> None:
    """AC4: an empty or one-word quote is refused."""
    assert not approvals.valid_quote("")
    assert not approvals.valid_quote("yes")
    assert approvals.valid_quote("yes, build it")


def test_no_comment_fails(tmp_path: Path) -> None:
    """AC2: no approval comment, the gate fails."""
    make_spec(tmp_path, "a")
    assert "no gate 1 approval" in approvals.check([], 1, 7, approvals.spec_hash(7, tmp_path))


def test_approval_matches_then_spec_changes(tmp_path: Path) -> None:
    """AC3: an approval holds until the spec files change."""
    make_spec(tmp_path, "a")
    comment = approvals.comment_text(1, 7, "yes build it", approvals.spec_hash(7, tmp_path))
    assert approvals.check([comment], 1, 7, approvals.spec_hash(7, tmp_path)) == ""
    make_spec(tmp_path, "changed")
    assert "spec changed" in approvals.check([comment], 1, 7, approvals.spec_hash(7, tmp_path))


def test_other_issue_does_not_count(tmp_path: Path) -> None:
    """An approval for issue 8 does not open issue 7."""
    make_spec(tmp_path, "a")
    comment = approvals.comment_text(1, 8, "yes build it", "0" * 16)
    assert approvals.check([comment], 1, 7, "0" * 16)


def test_manual_mode_flags_an_agent_mover() -> None:
    """Manual mode: a card moved by a listed agent login fails; the owner or an unknown mover passes."""
    assert "agent 'bot'" in approvals.manual_problem(7, "bot", ["bot"])
    assert approvals.manual_problem(7, "owner", ["bot"]) == ""
    assert approvals.manual_problem(7, "", ["bot"]) == ""
    assert approvals.manual_problem(7, "owner", []) == ""
