"""Tests of the onboarding helpers that need no GitHub."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts" / "setup"))
sys.path.insert(0, str(root / "scripts" / "lib"))
import onboard  # noqa: E402


def test_board_number_is_saved(tmp_path: Path, monkeypatch) -> None:
    """The real board number replaces the default in config.env, and a second run changes nothing."""
    (tmp_path / ".sdd").mkdir()
    config = tmp_path / ".sdd" / "config.env"
    config.write_text('SDD_OWNER=me\nSDD_PROJECT_NUMBER=1\n')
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
