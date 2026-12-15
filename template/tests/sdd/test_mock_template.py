"""Tests of the mock template check: a mock keeps the engine and changes only its data."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts" / "checks"))
import check_mock as cm  # noqa: E402

TEMPLATE = (root / ".claude" / "skills" / "mock" / "template.html").read_text(encoding="utf-8")


def with_data(spec: dict) -> str:
    """Return the template with another data block."""
    found = cm.DATA.search(TEMPLATE)
    assert found
    return TEMPLATE[: found.start(2)] + json.dumps(spec) + TEMPLATE[found.end(2) :]


def spec() -> dict:
    """Return the template's own data, to change in a test."""
    found = cm.DATA.search(TEMPLATE)
    assert found
    return json.loads(found.group(2))


def test_the_template_passes_its_own_check() -> None:
    """The shipped template is a valid mock."""
    assert cm.problems(TEMPLATE, TEMPLATE) == []


def test_new_data_and_title_still_pass() -> None:
    """A mock with its own title and data passes; only the data block and the title may differ."""
    data = spec()
    data["title"] = "Other app"
    html = with_data(data).replace("<title>Example mock</title>", "<title>Other app</title>")
    assert cm.problems(html, TEMPLATE) == []


def test_a_changed_engine_fails() -> None:
    """Editing the page engine, not the data, is refused."""
    assert "engine differs" in cm.problems(TEMPLATE.replace("j-go{", "j-stop{", 1), TEMPLATE)[0]


def test_a_hand_made_page_fails() -> None:
    """A page without the data block is not from the template."""
    assert "no data block" in cm.problems("<html><body>my mock</body></html>", TEMPLATE)[0]


def test_steps_need_fields_and_one_tap() -> None:
    """Every step names its journey, label, tip and new screen, with exactly one tap target."""
    data = spec()
    del data["steps"][0]["tip"]
    data["steps"][1]["new"] = "<p>no tap</p>"
    found = cm.problems(with_data(data), TEMPLATE)
    assert "step 1 has no 'tip'" in found
    assert any("step 2" in p and "found 0" in p for p in found)


def test_overview_is_required_short_and_has_a_legend() -> None:
    """The first screen is one picture: present, under 90 words, with a legend."""
    data = spec()
    data["overview"] = "<p>" + "word " * 100 + '</p><div class="legend">new exists</div>'
    assert any("words" in p for p in cm.problems(with_data(data), TEMPLATE))
    data["overview"] = '<p>short</p><div class="legend"></div>'
    assert any("legend" in p for p in cm.problems(with_data(data), TEMPLATE))
    data["overview"] = '<p>short</p><div class="legend">new, already exists</div>'
    assert cm.problems(with_data(data), TEMPLATE) == []
    del data["overview"]
    assert "data has no 'overview'" in cm.problems(with_data(data), TEMPLATE)
