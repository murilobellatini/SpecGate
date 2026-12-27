"""Tests of the lower-friction workflow: branch from the bump, kit-update files, one-command start, kit-owned folders."""

import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[2] / "scripts"
for sub in ("board", "checks", "lib"):
    sys.path.insert(0, str(root / sub))
import check_code  # noqa: E402
import check_kit_files as kf  # noqa: E402
import check_semver as cs  # noqa: E402
import open_pr  # noqa: E402
import start_card  # noqa: E402


def test_branch_prefix_follows_the_bump() -> None:
    """A minor bump asks for feat, a patch for fix, no bump keeps docs-like types."""
    assert cs.suggest("fix/dark-mode", "0.1.0", "0.2.0") == "feat/dark-mode"
    assert cs.suggest("feat/typo", "0.1.0", "0.1.1") == "fix/typo"
    assert cs.suggest("docs/readme", "0.1.0", "0.1.0") == "docs/readme"
    assert cs.suggest("feat/x", "0.1.0", "0.1.0") == "chore/x"
    assert cs.suggest("feat/x", "", "0.1.0") == "chore/x"


def test_a_kit_update_commit_may_carry_its_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """chore(kit) may hold manifest files plus .copier-answers.yml and .sdd/config.env, nothing else."""
    monkeypatch.setattr(kf, "git", lambda *a: "chore(kit): update to v1\n")
    monkeypatch.setattr(kf, "touched", lambda sha: [".sdd/config.env", ".copier-answers.yml", "scripts/dev.sh"])
    assert kf.commit_problem("abc12345", {"scripts/dev.sh"}) == ""
    monkeypatch.setattr(kf, "touched", lambda sha: ["src/app.py", "scripts/dev.sh"])
    assert "src/app.py" in kf.commit_problem("abc12345", {"scripts/dev.sh"})


def test_code_checks_skip_kit_owned_folders() -> None:
    """tests/sdd belongs to the kit, so the project's code checks leave it alone."""
    assert check_code.skipped(Path("tests/sdd/test_x.py"))
    assert not check_code.skipped(Path("tests/test_app.py"))
    assert not check_code.skipped(Path("src/sdd_tools.py"))


def test_start_runs_issue_estimate_move_in_order(monkeypatch: pytest.MonkeyPatch) -> None:
    """One command creates the issue, writes the estimate, then moves the card, with the new number."""
    calls: list[tuple[str, ...]] = []

    def fake(script: str, *args: str) -> tuple[int, str]:
        calls.append((script, *args))
        return 0, "https://github.com/o/r/issues/77" if script == "new_issue.py" else "ok"

    monkeypatch.setattr(start_card, "run", fake)
    code = start_card.main(["Title", "--body", "B", "--estimate", "build 1k tokens, 1 min", "--prd", "p.md", "--spec", "s.md"])
    assert code == 0
    assert [c[0] for c in calls] == ["new_issue.py", "effort.py", "transition.py"]
    assert calls[1][1:3] == ("estimate", "77") and calls[2][1:3] == ("77", "In Development")


def test_start_stops_at_the_first_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    """A style problem in the issue stops everything: no estimate, no move."""
    calls: list[str] = []
    monkeypatch.setattr(start_card, "run", lambda script, *a: (calls.append(script), (1, "writing: bad"))[1])
    assert start_card.main(["T", "--body", "B", "--estimate", "e", "--prd", "p", "--spec", "s"]) == 1
    assert calls == ["new_issue.py"]


def test_start_needs_its_arguments() -> None:
    """Without an estimate or the spec paths, it prints the usage and does nothing."""
    assert start_card.main(["T", "--body", "B"]) == 2


@pytest.mark.parametrize(
    ("subjects", "title"),
    [
        (["chore: bump", "fix: a", "feat: b"], "feat: b"),
        (["docs: c", "fix(x): a"], "fix(x): a"),
        (["test: newest", "docs: older"], "test: newest"),
    ],
)
def test_pr_title_takes_the_highest_ranking_commit(monkeypatch: pytest.MonkeyPatch, subjects: list[str], title: str) -> None:
    """v0.41.1: feat outranks fix, fix outranks the rest, whatever came last."""
    made: list[str] = []

    def fake(*args: str) -> str:
        if args[:2] == ("git", "rev-parse"):
            return "feat/x"
        if args[:3] == ("gh", "pr", "list"):
            return "0"
        if args[:2] == ("git", "log"):
            return "\n".join(subjects[:1] if "-1" in args else subjects)
        made.append(args[args.index("--title") + 1])
        return ""

    monkeypatch.setattr(open_pr, "run", fake)
    assert open_pr.main() == 0
    assert made == [title]
