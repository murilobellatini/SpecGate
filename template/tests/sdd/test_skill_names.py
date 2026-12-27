"""Skill names, skill files and the modes page (SPEC v0.40.0, v0.41.0)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".claude" / "skills"
OLD_NAMES = {"deliver", "agile-delivery", "bundle-release"}
PLUGIN = ("spec", "mock", "decide", "bold-review", "ai-manifest")
# What only a full kit has: its scripts, board and the skills outside the plugin.
KIT_ONLY = r"scripts/|check_\w+\.py|TEMPLATE|\bboard\b|`(issue|build-spec|write-short|cli-design|worktree)`"


def kit_skills() -> dict[str, str]:
    """Return the text of every skill the kit owns (a project's own skills are not judged)."""
    owned = (ROOT / ".sdd" / "kit-files.txt").read_text()
    names = re.findall(r"^\.claude/skills/([^/]+)/SKILL\.md$", owned, re.MULTILINE)
    texts = {}
    for name in names:
        found = sorted((SKILLS / name).glob("SKILL.md*"))
        assert found, f"kit skill {name} is missing"
        texts[name] = found[0].read_text()
    return texts


def test_new_and_renamed_skills_ship() -> None:
    """AC1: new and renamed skills exist, the old names are gone."""
    skills = {p.name for p in (ROOT / ".claude" / "skills").iterdir() if p.is_dir()}
    new = {"autopilot", "bold-review", "release-overview", "ai-manifest"}
    assert new | {"build-spec", "ship-small", "batch-build"} <= skills
    assert not OLD_NAMES & set(kit_skills())  # a project's own skill may use an old name


def test_modes_page_names_every_mode() -> None:
    """AC2: the modes page lists the five modes."""
    page = (ROOT / "docs" / "modes.md").read_text()
    rows = set(re.findall(r"^\| \[?([a-z-]+)", page, re.MULTILINE))
    assert {"copilot", "build-spec", "ship-small", "batch-build", "autopilot"} <= rows


def test_skill_front_matter_names_the_folder() -> None:
    """v0.41.0: every kit skill has a name equal to its folder and a description."""
    for name, text in kit_skills().items():
        front = text.split("---")[1]
        assert re.search(rf"^name: {name}$", front, re.MULTILINE), f"{name}: name is not the folder name"
        assert re.search(r"^description: \S", front, re.MULTILINE), f"{name}: no description"


def test_see_also_names_existing_skills() -> None:
    """v0.41.0: a skill named under "See also" exists."""
    folders = {p.name for p in SKILLS.iterdir() if p.is_dir()}
    for name, text in kit_skills().items():
        named = set(re.findall(r"`([a-z-]+)`", text.partition("## See also")[2]))
        assert named <= folders, f"{name}: unknown skills {sorted(named - folders)}"


def test_verify_skill_is_read_only_and_has_three_verdicts() -> None:
    """v0.41.0: verify ships, gives one of three verdicts and never edits."""
    text = kit_skills()["verify"]
    assert all(verdict in text for verdict in ("**met:**", "**not met:**", "**cannot tell:**"))
    assert "Edit code, tests or the spec" in text.partition("## Never")[2]


def test_spec_skill_clarifies_with_a_limit() -> None:
    """v0.41.0: at most three questions, and an assumption when nobody can answer."""
    text = kit_skills()["spec"]
    assert "at most 3 questions" in text and "write the assumption" in text


def test_close_skill_keeps_the_living_spec() -> None:
    """v0.41.0: close keeps the living spec current, and creates it in an older repo."""
    text = kit_skills()["close"]
    assert "How it works today" in text and "create it if missing" in text


def test_autopilot_reports_effort() -> None:
    """v0.41.0: the autopilot report includes the effort table."""
    assert "board effort report" in kit_skills()["autopilot"]


def test_five_skills_work_without_the_kit() -> None:
    """v0.41.1: a plugin skill that names kit-only things says what to do without them."""
    for name in PLUGIN:
        text = kit_skills()[name]
        if re.search(KIT_ONLY, text):
            assert "**Without the kit:**" in text, f"{name}: kit-only references and no fallback"


def test_handover_to_build_spec_has_a_fallback() -> None:
    """v0.41.1: the plugin has no build-spec, so spec and mock say to build directly."""
    for name in ("spec", "mock"):
        line = re.search(r"^\*\*Without the kit:\*\*.*$", kit_skills()[name], re.MULTILINE)
        assert line and "build directly after the go" in line[0], name


def test_no_skill_names_an_old_skill() -> None:
    """v0.41.1: no kit skill sends the reader to a renamed skill."""
    for name, text in kit_skills().items():
        found = re.findall(r"`(?:deliver|agile-delivery|bundle-release)`|skills? deliver\b|\b(?:agile-delivery|bundle-release)\b", text)
        assert not found, f"{name}: {found}"


def test_build_spec_matches_the_hooks() -> None:
    """v0.41.1: its branch passes pre-push, and it claims no network block the kit does not ship."""
    text = kit_skills()["build-spec"]
    assert "-b feat/<topic>" in text and "release/" not in text
    assert "cannot reach the network" not in text
