"""Skill names and the modes page (SPEC v0.40.0)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_new_and_renamed_skills_ship() -> None:
    """AC1: new and renamed skills exist, the old names are gone."""
    skills = {p.name for p in (ROOT / ".claude" / "skills").iterdir() if p.is_dir()}
    assert {"autopilot", "bold-review", "release-overview", "ai-manifest", "build-spec", "ship-small", "batch-build"} <= skills
    assert not {"deliver", "agile-delivery", "bundle-release"} & skills


def test_modes_page_names_every_mode() -> None:
    """AC2: the modes page lists the five modes."""
    page = (ROOT / "docs" / "modes.md").read_text()
    assert all(mode in page for mode in ("copilot", "build-spec", "ship-small", "batch-build", "autopilot"))
