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


def test_template_board_is_ignored(capsys) -> None:
    """AC8: an old template board setting or flag is ignored with one note; the board is built by code."""
    assert "board is built by code" in onboard.template_note(["--template-board", "me/9"], "")
    assert "board is built by code" in onboard.template_note([], "me/9")
    assert onboard.template_note([], "") == ""
    assert not hasattr(onboard, "copy_template_board")


def test_missing_board_is_created_from_scratch(monkeypatch) -> None:
    """A missing board is always created, never copied, then linked to the repo."""
    made: list[tuple] = []
    monkeypatch.setattr(onboard, "find_project", lambda: None if not made else {"number": 3})
    monkeypatch.setattr(onboard, "gh", lambda *a, **k: made.append(a) or "")
    assert onboard.ensure_project()["number"] == 3
    assert made[0][:2] == ("project", "create")
    assert not [c for c in made if c[:2] == ("project", "copy")]


def test_fields_created_in_order_existing_kept(monkeypatch) -> None:
    """AC9: missing fields are created in the template's order with option colours; a field that exists (an older
    board's text Package) is never changed."""
    sent: list[dict] = []
    monkeypatch.setattr(onboard, "field_list", lambda project: [{"name": "Status"}, {"name": "Package", "type": "ProjectV2Field"}])
    monkeypatch.setattr(onboard, "graphql", lambda query, variables: sent.append(variables) or type("Done", (), {"returncode": 0})())
    onboard.ensure_fields({"number": 4, "id": "PVT_4"})
    assert [v["n"] for v in sent] == [f.name for f in onboard.board_spec.FIELDS if f.name != "Package"]
    priority = next(v for v in sent if v["n"] == "Priority")
    assert priority["t"] == "SINGLE_SELECT" and priority["o"][0] == {"name": "1 Critical", "color": "RED", "description": ""}
    assert next(v for v in sent if v["n"] == "PRD")["o"] is None
