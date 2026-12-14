"""Tests of the branch and SemVer rules, offline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "checks"))
import check_semver as cs  # noqa: E402


def test_feat_needs_minor() -> None:
    """A feat that only bumps the patch fails; a minor bump passes."""
    assert cs.problems("feat/x", "feat: add x", "1.2.3", "1.2.4")
    assert not cs.problems("feat/x", "feat: add x", "1.2.3", "1.3.0")


def test_fix_needs_patch_and_no_more() -> None:
    """A fix with no bump fails; a fix that bumps minor needs a breaking mark or fails."""
    assert cs.problems("fix/x", "fix: y", "1.2.3", "1.2.3")
    assert not cs.problems("fix/x", "fix: y", "1.2.3", "1.2.4")
    assert cs.problems("fix/x", "fix: y", "1.2.3", "1.3.0")


def test_breaking_needs_major() -> None:
    """A '!' in the title needs a major bump."""
    assert cs.problems("feat/x", "feat!: drop y", "1.2.3", "1.3.0")
    assert not cs.problems("feat/x", "feat!: drop y", "1.2.3", "2.0.0")


def test_docs_may_leave_version_alone_and_bad_branch_fails() -> None:
    """Docs need no bump; a branch name outside the pattern fails."""
    assert not cs.problems("docs/x", "docs: y", "1.2.3", "1.2.3")
    assert cs.problems("Feature/X", "", "1.2.3", "1.2.3")


def test_first_version_passes() -> None:
    """No base VERSION yet: only the branch name is checked."""
    assert not cs.problems("feat/x", "feat: add x", "", "0.1.0")


def test_release_tags_skip_other_tags(monkeypatch) -> None:
    """A tag that is not a version, such as a backup, does not break the release notes."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
    import releases

    monkeypatch.setattr(releases, "git", lambda *args: "v0.10.0\nbackup-before-kitedit\nv0.9.0")
    assert releases.release_tags() == ["v0.9.0", "v0.10.0"]
