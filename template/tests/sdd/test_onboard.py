"""Tests of the onboarding helpers that need no GitHub."""

import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts" / "setup"))
sys.path.insert(0, str(root / "scripts" / "lib"))
import onboard  # noqa: E402


def test_board_number_is_saved(tmp_path: Path, monkeypatch) -> None:
    """The real board number replaces the default in config.env, and a second run changes nothing."""
    (tmp_path / ".sdd").mkdir()
    config = tmp_path / ".sdd" / "config.env"
    config.write_text("SDD_OWNER=me\nSDD_PROJECT_NUMBER=1\n")
    monkeypatch.setattr(onboard, "ROOT", tmp_path)
    onboard.save_project_number(5)
    assert "SDD_PROJECT_NUMBER=5" in config.read_text()
    before = config.read_text()
    onboard.save_project_number(5)
    assert config.read_text() == before


def test_board_number_is_added_when_missing(tmp_path: Path, monkeypatch) -> None:
    """A config with no board line gets one."""
    (tmp_path / ".sdd").mkdir()
    (tmp_path / ".sdd" / "config.env").write_text("SDD_OWNER=me\n")
    monkeypatch.setattr(onboard, "ROOT", tmp_path)
    onboard.save_project_number(7)
    assert (tmp_path / ".sdd" / "config.env").read_text().endswith("SDD_PROJECT_NUMBER=7\n")


def test_board_text_parses() -> None:
    """OWNER/NUMBER becomes a pair, and none means no template."""
    assert onboard.parse_board("acme/3") == ("acme", "3")
    assert onboard.parse_board("none") is None


def test_bad_board_text_stops() -> None:
    """A text that is not OWNER/NUMBER stops with a message."""
    with pytest.raises(SystemExit):
        onboard.parse_board("acme")


def test_flag_beats_config_beats_public(monkeypatch) -> None:
    """The flag wins, then the config value, then the public kit board."""
    monkeypatch.setattr(onboard, "TEMPLATE_BOARD", "")
    assert onboard.pick_template([], "open") == ("murilobellatini", "2")
    monkeypatch.setattr(onboard, "TEMPLATE_BOARD", "me/9")
    assert onboard.pick_template([]) == ("me", "9")
    assert onboard.pick_template(["--template-board", "you/4"]) == ("you", "4")
    assert onboard.pick_template(["--template-board", "none"]) is None


def test_unreadable_template_means_scratch(monkeypatch) -> None:
    """A template that gh cannot read makes onboarding build the board from scratch."""
    made: list[tuple] = []
    monkeypatch.setattr(onboard, "copy_template_board", lambda template: False)
    monkeypatch.setattr(onboard, "find_project", lambda: None if not made else {"number": 3})
    monkeypatch.setattr(onboard, "gh", lambda *a, **k: made.append(a) or "")
    assert onboard.ensure_project(("me", "9"))["number"] == 3
    assert made[0][:2] == ("project", "create")
