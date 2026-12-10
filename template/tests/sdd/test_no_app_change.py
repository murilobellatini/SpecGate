"""Tests of the no-app-change waiver: files decide, the PR says why, the release needs no PRD or SPEC."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "scripts"
for sub in ("checks", "ci", "lib"):
    sys.path.insert(0, str(root / sub))
import check_spec_pair as sp  # noqa: E402
import releases  # noqa: E402

BODY = "Closes #9\n\nNo PRD: config only.\n\nSkipped: spec pair, no app change"


def test_feat_with_no_app_file_may_waive_the_pair(tmp_path: Path) -> None:
    """A feat PR that changes only docs and config, with `No PRD:` and `Skipped:`, passes."""
    assert sp.problems(BODY, ["docs/a.md", ".sdd/config.env"], tmp_path, "1.0.0", True, "feat: x") == []


def test_the_waiver_needs_the_skipped_line(tmp_path: Path) -> None:
    """Without `Skipped:` the card would not be flagged, so the waiver is refused."""
    found = sp.problems("Closes #9\n\nNo PRD: config only.", ["docs/a.md"], tmp_path, "1.0.0", True, "fix: x")
    assert "Skipped" in found[0]


def test_an_app_file_blocks_the_waiver(tmp_path: Path) -> None:
    """The files decide: a changed file under src/ means the pair is required, whatever the PR says."""
    found = sp.problems(BODY, ["src/app.py", "docs/a.md"], tmp_path, "1.0.0", True, "feat: x")
    assert "src/app.py" in found[0]


def test_kit_owned_tests_are_not_app_files() -> None:
    """tests/sdd belongs to the kit, so changing it is not an app change."""
    assert sp.app_files(["tests/sdd/test_x.py", "docs/a.md"]) == []
    assert sp.app_files(["src/app.py", "tests/test_app.py"]) == ["src/app.py", "tests/test_app.py"]


def test_changelog_line_waives_the_release_files(tmp_path: Path) -> None:
    """A version whose CHANGELOG says `No app change:` needs no PRD or SPEC; another version still does."""
    log = "## 1.1.0\n\nx\n\nNo app change: settings only.\n\n## 1.0.0\n\nx\n"
    assert releases.waived_versions(log) == {"1.1.0"}
    (tmp_path / "specs" / "releases").mkdir(parents=True)
    bad = releases.file_problems(tmp_path, ["1.1.0", "1.0.0"], releases.waived_versions(log))
    assert bad == ["releases: v1.0.0 has no PRD-v1.0.0.md", "releases: v1.0.0 has no SPEC-v1.0.0.md"]
