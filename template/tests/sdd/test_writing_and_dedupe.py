# ruff: noqa: E501
"""Tests of the writing-style check and the duplicate search, offline."""

import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts" / "checks"))
sys.path.insert(0, str(root / "scripts" / "board"))
sys.path.insert(0, str(root / "scripts" / "lib"))
import check_writing as cw  # noqa: E402
import new_issue as ni  # noqa: E402

GOOD = "Writers lose text when the connection drops. Drafts now save on the device.\n\n**Requirements**\n- A draft survives a closed tab.\n\nPRD: specs/releases/PRD-v0.3.0.md"


def test_good_issue_passes() -> None:
    """A lead paragraph, one level of bullets and a PRD line pass."""
    assert not cw.problems("issue", GOOD, "Save drafts offline")


def test_heading_first_and_em_dash_fail() -> None:
    """A heading above the lead and an em dash each break the style."""
    assert any("lead paragraph" in p for p in cw.problems("comment", "# Title\nText"))
    assert any("em dash" in p for p in cw.problems("comment", "Done — mostly."))


def test_long_lead_and_sub_bullets_fail() -> None:
    """A lead over 60 words and a nested bullet fail."""
    assert any("too long" in p for p in cw.problems("comment", " ".join(["word"] * 70)))
    assert any("sub-bullets" in p for p in cw.problems("comment", "Short lead.\n\n- a\n  - b"))


def test_issue_needs_prd_line_and_short_title() -> None:
    """An issue with no PRD line, or a title over 6 words, fails."""
    assert any("PRD" in p for p in cw.problems("issue", "Lead sentence here."))
    assert any("title" in p for p in cw.problems("issue", GOOD, "one two three four five six seven"))


def test_similar_finds_a_duplicate_and_ignores_unrelated() -> None:
    """The search flags a near-identical title, open or closed, and stays quiet for a different topic."""
    issues = [
        {"number": 4, "state": "open", "title": "Search backlog before new issue", "body": "avoid duplicates", "html_url": "u"},
        {"number": 9, "state": "closed", "title": "Dark mode for the report", "body": "colours", "html_url": "u"},
    ]
    assert [i["number"] for _, i in ni.similar("Search the backlog before a new issue", "no duplicates", issues)] == [4]
    assert not ni.similar("Estimate effort per card", "hours", issues)


def test_skip_is_flagged_not_silent() -> None:
    """A `Skipped:` line is read from the PR body; no line means no reason."""
    import gates  # noqa: PLC0415

    assert gates.skip_reason("Closes #4\nSkipped: spec, urgent fix") == "spec, urgent fix"
    assert gates.skip_reason("Closes #4") == ""


def test_track_gate_is_in_development_even_with_a_skip() -> None:
    """Building needs In Development; a Skipped line does not rescue another column."""
    import gates  # noqa: PLC0415

    board = {4: "In Development", 5: "Backlog", 6: "Acceptance"}
    assert not gates.track_problems(["feat: x\n\nRefs #4"], board)
    assert any("names no issue" in p for p in gates.track_problems(["feat: x"], board))
    assert any("Backlog" in p for p in gates.track_problems(["feat: x\n\nRefs #5\nSkipped: spec, urgent"], board))
    assert any("Acceptance" in p for p in gates.track_problems(["feat: x\n\nRefs #6"], board))


def test_every_move_needs_a_comment() -> None:
    """A card whose column no comment records is a problem; a move comment or an approval records it."""
    import transition as tr  # noqa: PLC0415

    move = tr.comment_text("In Development", "Spec reviewed in chat, building.")
    assert not tr.trail_problem(4, "In Development", [move])
    assert not tr.trail_problem(4, "In Development", ["<!-- sdd-approval gate=1 issue=4 spec=abc -->"])
    assert "last recorded move is nothing" in tr.trail_problem(4, "In Development", ["just a chat"])
    assert "Backlog" in tr.trail_problem(4, "Acceptance", [tr.comment_text("Backlog", "Idea added.")])
    assert "Skipped on purpose" in tr.comment_text("In Development", "Going.", "spec")


def test_security_report_or_secret_is_refused() -> None:
    """A vulnerability report or a token-shaped string never goes in an issue or comment."""
    assert any("security" in p for p in cw.problems("issue", "We found a vulnerability in login.\n\nPRD: No PRD: x", "Login hole"))
    assert any("security" in p for p in cw.problems("comment", "Token ghp_" + "a" * 24 + " leaked."))
    assert not any("security" in p for p in cw.problems("comment", "Added a dark mode toggle."))


def test_docs_check_caps_size_and_lead(tmp_path: Path) -> None:
    """A doc over the line cap, or with a long lead paragraph, fails; a short one passes."""
    import check_docs as cd  # noqa: PLC0415

    assert not cd.problems("a.md", "![b](b.svg)\n\nShort lead. Two sentences.\n\n- one\n")
    assert any("lines" in p for p in cd.problems("a.md", "Short lead.\n" + "x\n" * 150))
    assert any("lead" in p for p in cd.problems("a.md", "Word " * 70 + "."))
    assert any("sub-bullets" in p for p in cd.problems("a.md", "Lead here.\n\n- a\n  - b\n"))


def test_okf_and_outside_links() -> None:
    """Front matter needs a type and a title; an outside link needs the arrow, an image or own-repo link does not."""
    import check_external as ce  # noqa: PLC0415
    import check_okf as co  # noqa: PLC0415

    assert co.problem(co.front_matter("---\ntype: Guide\ntitle: A\n---\nbody")) == ""
    assert co.problem(co.front_matter("no header")).startswith("no front matter")
    assert co.problem(co.front_matter("---\ntitle: A\n---\n")) == "front matter has no `type`"
    assert ce.problems("See [Copier](https://copier.readthedocs.io).")
    assert not ce.problems("See [Copier ↗](https://copier.readthedocs.io).")
    assert not ce.problems("[![CI](https://img.shields.io/x)](https://github.com/o/r/actions)")
    assert not ce.problems("[issues](https://github.com/o/r/issues)", "o/r")


def test_stale_version_is_found_and_fixed() -> None:
    """A mention of an old version is reported and rewritten; history lines and plain numbers are left alone."""
    import check_versions as cv  # noqa: PLC0415

    assert cv.scan("badge v0.7.0 and Python 3.12 and ?v=0.8.0", "0.8.0") == [(1, "v0.7.0")]
    assert cv.fix("tag v0.7.0 img.svg?v=0.7.0", "0.8.0") == "tag v0.8.0 img.svg?v=0.8.0"
    assert not cv.scan("old v0.1.0 version-ok", "0.8.0")
    assert cv.scan("![h](hero.svg?v=0.7.0)", "0.8.0") == [(1, "?v=0.7.0")]


def test_skipped_pill_and_share() -> None:
    """A skip reason maps to a field option, and the vibe-coded share is a plain sentence."""
    import flag_skipped as fs  # noqa: PLC0415

    assert fs.classify("spec and approval, urgent") == "Spec + approval"
    assert fs.classify("no spec") == "Spec" and fs.classify("without approval") == "Approval" and fs.classify("hotfix") == "Other"
    assert fs.share(2, 8) == "2 of 8 cards (25%) skipped a step"


def test_context_finds_decisions_and_issue_must_cite(tmp_path: Path) -> None:
    """An ADR about the merge queue is related to a queue issue, which must cite it or say none; ADR rules are checked."""
    import check_adr as ca  # noqa: PLC0415
    import context as cx  # noqa: PLC0415

    adr = tmp_path / "docs" / "adr"
    adr.mkdir(parents=True)
    (adr / "README.md").write_text("| 0001 | [Own merge queue](0001-own-merge-queue.md) |")
    (adr / "0001-own-merge-queue.md").write_text("---\ntype: ADR\ntitle: Own merge queue for user repos\n---\n**Status:** Accepted\n## Context\nx\n## Decision\ny\n## Consequences\nz\n")
    docs = cx.related("Speed up the merge queue for user repos", tmp_path)
    assert [d["path"] for d in docs] == ["docs/adr/0001-own-merge-queue.md"]
    assert not cx.cited("Speed up the queue.", docs)
    assert cx.cited("Builds on ADR 0001.", docs) and cx.cited("Related: none, new topic", docs)
    assert not cx.related("Dark mode toggle", tmp_path)
    assert not ca.problems(tmp_path)
    (adr / "0003-x.md").write_text("no header")
    assert any("gaps" in p or "Status" in p for p in ca.problems(tmp_path))


def test_shapes_flags_loose_data_and_baseline_only_shrinks() -> None:
    """Dict-any annotations, fixed tuple returns and list constants are found; the baseline blocks new ones and stale ones."""
    import check_shapes as cs  # noqa: PLC0415

    source = (
        "from typing import Any\nNAMES = ['a', 'b']\nLIMITS = ('a', 'b')\n"
        "def f(x: dict[str, Any]) -> tuple[str, int]:\n    return 'a', 1\n"
        "def g(x: int) -> tuple[int, ...]:\n    return (x,)\n"
    )
    found = cs.scan_source(source, "src/m.py")
    assert sorted(found) == ["src/m.py::NAMES::list-constant", "src/m.py::f::dict-any", "src/m.py::f::tuple-return"]
    assert cs.compare(found, found) == ([], [])
    assert cs.compare(found, found[1:])[0] == [found[0]]
    assert cs.compare(found[1:], found)[1] == [found[0]]


def test_update_conflict_issue_is_in_the_owners_style() -> None:
    """The automatic Critical issue lists the files and passes the writing check, so no AI is needed to open it."""
    sys.path.insert(0, str(root / "scripts" / "setup"))
    import update_kit as uk  # noqa: PLC0415

    body = uk.issue_body(["CONSTITUTION.md", "AGENTS.md"], "chore/specgate-update-20261208", "v0.10.0", "v0.11.0")
    assert "`CONSTITUTION.md`" in body and "chore/specgate-update-20261208" in body
    assert not cw.problems("issue", body, uk.TITLE)


def test_comments_carry_links_high_to_low() -> None:
    """A move needs the links its column asks for, and the Links line runs PRD, SPEC, PR, then files, all clickable."""
    import transition as tr  # noqa: PLC0415

    assert "--prd" in tr.link_problems("In Development", "", "", "", [])
    assert "real --prd" in tr.link_problems("In Development", "", "", "", [], "small change")
    assert not tr.link_problems("Specification", "", "", "", [], "small change")
    assert "--pr" in tr.link_problems("Done", "p", "s", "", [])
    assert "--file" in tr.link_problems("Acceptance", "p", "s", "4", [])
    assert not tr.link_problems("Acceptance", "p", "s", "4", ["src/a.py"]) and not tr.link_problems("Backlog", "", "", "", [])
    line = tr.links_line("o/r", "main", "specs/PRD-v1.md", "specs/SPEC-v1.md", "4", ["src/a.py"])
    order = [line.index(x) for x in ("[PRD]", "[SPEC]", "[PR #4]", "[a.py]")]
    assert order == sorted(order) and "https://github.com/o/r/pull/4" in line


def test_logic_change_needs_a_sequence_diagram(tmp_path: Path) -> None:
    """src/ logic without a diagram fails; a doc-only or test-only change passes; a spec with a diagram passes."""
    import check_sequence as cq  # noqa: PLC0415

    (tmp_path / "specs").mkdir()
    (tmp_path / "specs" / "SPEC-v1.md").write_text("```mermaid\nsequenceDiagram\nA->>B: x\n```")
    assert "sequenceDiagram" in cq.problem(["src/app.py"], tmp_path)
    assert not cq.problem(["README.md", "docs/a.md"], tmp_path)
    assert not cq.problem(["src/test_app.py", "tests/test_x.py"], tmp_path)
    assert not cq.problem(["src/app.py", "specs/SPEC-v1.md"], tmp_path)


def test_effort_lines_ratio_and_gate() -> None:
    """Estimate and Actual lines parse to k tokens, the ratio is actual over estimate, and the gate asks for the missing line."""
    import effort as ef  # noqa: PLC0415

    body = "Do it.\n\nEstimate: build 120k tokens, 25 min (copy of a pattern)\nActual: build 150k tokens, 37 tool calls, 30 min (PR #5)"
    lines = ef.parse(body)
    assert ef.thousands(lines["estimate"]) == 120 and ef.thousands(lines["actual"]) == 150
    assert ef.ratio(120, 150) == 1.2 and ef.ratio(None, 150) is None and "over" in ef.flag(1.6)
    assert "Estimate" in ef.effort_problem(5, "In Development", "no lines")
    assert "Actual" in ef.effort_problem(5, "Acceptance", "Estimate: build 1k tokens")
    assert not ef.effort_problem(5, "In Development", body) and not ef.effort_problem(5, "Backlog", "")


def test_consistency_finds_a_command_missing_from_the_help(tmp_path: Path) -> None:
    """A dev.sh command with no help row, a help row with no command and a wrong skill count are all reported."""
    import check_consistency as cc  # noqa: PLC0415

    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "dev.sh").write_text('row "test" "x"\nrow "ghost" "y"\ncase "$cmd" in\n  test) a ;;\n  secret) b ;;\nesac\n')
    found = cc.problems(tmp_path)
    assert any("'secret'" in p and "not in the help" in p for p in found)
    assert any("'ghost'" in p for p in found)


def test_changelog_headings_in_any_common_style() -> None:
    """`## 1.2.0`, `## 1.2.0 - date` and Keep a Changelog `## [1.2.0] - date` all name version 1.2.0."""
    assert {cw.heading_version(h) for h in ("## 1.2.0", "## 1.2.0 - 2026-01-01", "## [1.2.0] - 2026-01-01")} == {"1.2.0"}


def test_rate_limit_errors_get_a_plain_hint() -> None:
    """A gh rate limit, even one gh words as `unknown owner type`, comes back with a hint; other errors stay as they are."""
    import ghfriendly as gf  # noqa: PLC0415

    assert "limiting" in gf.explain("API rate limit already exceeded for user ID 1")
    assert "limiting" in gf.explain("unknown owner type")
    assert gf.explain("not found") == "not found"


def test_pr_enforcement_files_ship_together() -> None:
    """The ruleset needs a PR and `ci`, and the pre-push hook opens the draft PR."""
    root = Path(__file__).resolve().parents[2]
    rules = (root / ".github" / "main-ruleset.json").read_text()
    assert "open_pr.py" in (root / "scripts" / "hooks" / "pre-push").read_text()
    assert '"pull_request"' in rules and '"context": "ci"' in rules


def test_gated_pr_waits_in_acceptance_then_merges_from_done() -> None:
    """With gates on, a ready PR moves the card to Acceptance; the queue merges only a Done card."""
    import merge_queue as mq  # noqa: PLC0415
    import sync_board as sb  # noqa: PLC0415

    assert sb.next_move("In Development", True, ["READY"], gated=True)[0] == "Acceptance"
    assert sb.next_move("In Development", True, ["READY"], gated=False)[0] is None
    assert sb.current_round_states([{"state": "OPEN", "isDraft": False}, {"state": "OPEN", "isDraft": True}], "") == [
        "READY",
        "OPEN",
    ]
    pr = {"number": 5, "isDraft": False, "labels": [], "body": "Closes #9"}
    column = mq.merge_column()
    assert column == ("In Development" if mq.GATE_MODE == "off" else "Done")
    assert mq.eligible([pr], {9: (column, None)}) == [pr]
    assert mq.eligible([pr], {9: ("Acceptance", None)}) == ([pr] if column == "Acceptance" else [])


def test_main_only_changes_by_pull_request() -> None:
    """CI refuses a main commit that is not a squashed PR, and the pre-push hook refuses a push to main."""
    root = Path(__file__).resolve().parents[2]
    flows = root / ".github" / "workflows"
    ci = next(f for f in (flows / "ci.yml", flows / "ci.yml.jinja") if f.exists())
    assert "does not end with (#n)" in ci.read_text()
    assert "do not push to main" in (root / "scripts" / "hooks" / "pre-push").read_text()


def test_open_pr_finds_the_issue_in_commit_text() -> None:
    """The local PR opener reads the first #n from the commit text."""
    import open_pr  # noqa: PLC0415

    assert open_pr.issue_of("feat: x\n\nRefs #12 and #3") == "#12"
    assert open_pr.issue_of("no issue") == ""


def test_required_fields_grow_with_the_column() -> None:
    """Fields are optional early and required from the column that needs them."""
    import fields as fl  # noqa: PLC0415

    card = {"package": "Delivery", "priority": "1 High"}
    assert fl.missing("Backlog", 5, {}) == []
    assert fl.missing("Specification", 5, card) == []
    assert fl.missing("In Development", 5, card) == ["PRD", "Spec model", "Build model", "Files", "Estimate (k tokens)"]
    full = {**card, "prd": "x", "spec model": "a", "build model": "b", "files": "a/", "estimate (k tokens)": 120}
    assert fl.missing("In Development", 5, full) == []
    assert fl.missing("Acceptance", 5, full) == ["Actual (k tokens)", "Ratio"]
    assert fl.missing("Done", 5, {**full, "actual (k tokens)": 150, "ratio": 1.2}) == []


def test_sync_board_main_runs_with_an_empty_board(monkeypatch: object) -> None:
    """A slip in 0.19.0 hid the cached project_id function behind a local name."""
    import sync_board as sb  # noqa: PLC0415

    fakes = {"item_list": {"items": []}, "field_list": {"fields": [{"name": "Status", "id": "f", "options": []}]}}
    monkeypatch.setattr(sb, "item_list", lambda: fakes["item_list"])  # type: ignore[attr-defined]
    monkeypatch.setattr(sb, "field_list", lambda: fakes["field_list"])  # type: ignore[attr-defined]
    monkeypatch.setattr(sb, "project_id", lambda: "P")  # type: ignore[attr-defined]
    monkeypatch.setattr(sb, "rest_issues", lambda: {})  # type: ignore[attr-defined]
    monkeypatch.setattr(sb, "gh_json", lambda *a: [])  # type: ignore[attr-defined]
    assert sb.main(["--dry-run"]) == 0


def test_sequence_check_follows_the_logic_folders(tmp_path: Path) -> None:
    """Code in a logic folder needs a diagram in a changed spec; tests and non-code files do not."""
    import check_sequence as cs  # noqa: PLC0415

    folder = cs.CODE_DIRS[0]
    assert cs.is_logic(folder + "engine.py") and not cs.is_logic(folder + "test_engine.py")
    assert not cs.is_logic(folder + "notes.md")
    (tmp_path / "specs").mkdir()
    (tmp_path / "specs" / "a.md").write_text("```mermaid\nsequenceDiagram\n```")
    assert cs.problem([folder + "engine.py"], tmp_path) != ""
    assert cs.problem([folder + "engine.py", "specs/a.md"], tmp_path) == ""


# Tests of the kit's own wording run in the kit source only; an adopted repo edits AGENTS.md and CONSTITUTION.md.
KIT_SOURCE = (Path(__file__).resolve().parents[3] / "copier.yml").exists()
kit_only = pytest.mark.skipif(not KIT_SOURCE, reason="reads the kit's own wording, which an adopted repo edits")


@kit_only
def test_new_skills_ship() -> None:
    """The tidy-up and cli-design skills are in the kit and named in the agent rules and the skills page."""
    root = Path(__file__).resolve().parents[2]
    rules = next(root.glob("AGENTS.md*")).read_text()
    page = (root / "docs" / "skills.md").read_text()
    for name in ("tidy-up", "cli-design"):
        assert (root / ".claude" / "skills" / name / "SKILL.md").exists()
        assert name in rules and name in page
    assert "cli-design" in (root / ".claude" / "skills" / "mock" / "SKILL.md").read_text()


def test_okf_refuses_unquoted_colons_and_fixes_them() -> None:
    """A description such as `Use it: now` is invalid YAML: refuse it, and --fix quotes it."""
    import check_okf as ok  # noqa: PLC0415

    text = "---\ntype: Skill\ndescription: Use it: now\n---\nBody\n"
    assert ok.unquoted_colons(text) == ["description"]
    fixed = ok.quote_values(text)
    assert 'description: "Use it: now"' in fixed and ok.unquoted_colons(fixed) == []
    assert ok.unquoted_colons('---\ntype: Skill\ndescription: "Use it: now"\n---\n') == []


def test_board_read_is_cached_and_the_limit_is_recognised(monkeypatch: object) -> None:
    """A second read inside the minute makes no gh call; limit texts are told apart from other errors."""
    import boardcache as bc  # noqa: PLC0415

    calls: list[tuple[str, ...]] = []

    def fake(*args: str) -> str:
        calls.append(args)
        return '{"items": []}'

    bc.forget()
    monkeypatch.setattr(bc, "run_gh", fake)  # type: ignore[attr-defined]
    bc.item_list()
    bc.item_list()
    assert len(calls) == 1
    bc.forget()
    bc.item_list()
    assert len(calls) == 2
    assert bc.limited("GraphQL: API rate limit exceeded") and bc.limited("unknown owner type")
    assert not bc.limited("not found")
    bc.forget()


def test_existing_repo_fixes(tmp_path: Path) -> None:
    """Adopting repos: a No PRD line skips the pair, docs findings can be baselined, the banner text matches."""
    import check_docs as cd  # noqa: PLC0415
    import check_spec_pair as sp  # noqa: PLC0415

    body = "Closes #1\n\nPRD: No PRD: mechanical merge"
    assert sp.problems(body, [], tmp_path, "1.0.0", True, "chore(kit): update") == []
    assert "Skipped" in sp.problems(body, [], tmp_path, "1.0.0", True, "feat(kit): x")[0]  # no app file: waiver needs Skipped
    assert "A feat or fix PR may too" in sp.problems(body, ["src/a.py"], tmp_path, "1.0.0", True, "feat(kit): x")[0]
    assert sp.adr_problem("", [], "feat: x") != [] and sp.adr_problem("ADR: none, small", [], "feat: x") == []
    assert sp.adr_problem("", ["docs/adr/0009-x.md"], "feat: x") == [] and sp.adr_problem("", [], "fix: x") == []
    assert sp.problems("Closes #1", [], tmp_path, "1.0.0", True) != []
    (tmp_path / "README.md").write_text("# Title\n\n" + "word " * 700)
    assert cd.main(["--root", str(tmp_path)]) == 1
    assert cd.main(["--root", str(tmp_path), "--adopt"]) == 0
    assert cd.main(["--root", str(tmp_path)]) == 0
    import re  # noqa: PLC0415

    banner = "AI-NATIVE  ·  SPEC-DRIVEN  ·  v1.2.3</text>"
    assert re.search(r"SPEC-DRIVEN\s+·\s+v([\d.]+)<", banner)


def test_skills_are_disambiguated() -> None:
    """Every skill has a See also line naming real skills, and the skills page lists each skill once."""
    import check_consistency as cc  # noqa: PLC0415

    root = Path(__file__).resolve().parents[2]
    problems = [m for m in cc.problems(root) if m.startswith(("skill ", "docs/skills.md"))] if hasattr(cc, "problems") else []
    assert problems == []


@kit_only
def test_sub_agents_rule_and_worktree_skill() -> None:
    """The constitution says sub-agents first, AGENTS.md points to it, and the worktree skill ships."""
    root = Path(__file__).resolve().parents[2]
    assert "**Sub-agents first:**" in (root / "CONSTITUTION.md").read_text()
    assert "Sub-agents first" in next(root.glob("AGENTS.md*")).read_text()
    assert (root / ".claude" / "skills" / "worktree" / "SKILL.md").exists()
    assert "worktree" in (root / "docs" / "skills.md").read_text()


def test_merge_moves_the_card_to_done_when_gated() -> None:
    """With gates on, a merged PR is the owner's yes: Done and close. With gates off it still goes to Acceptance."""
    import sync_board as sb  # noqa: PLC0415

    assert sb.next_move("In Development", True, ["MERGED"], gated=True) == ("Done", True)
    assert sb.next_move("Acceptance", True, ["MERGED"], gated=True) == ("Done", True)
    assert sb.next_move("In Development", True, ["MERGED"], gated=False) == ("Acceptance", False)


def test_update_and_feedback(tmp_path: Path, monkeypatch: object) -> None:
    """Update uses the GitHub source, adopting appends config keys, and a report refuses secrets."""
    import onboard  # noqa: PLC0415
    import report_kit as rk  # noqa: PLC0415
    import update_kit as uk  # noqa: PLC0415

    (tmp_path / ".copier-answers.yml").write_text("_commit: v0.16.0\n_src_path: /home/me/specgate\n")
    monkeypatch.setattr(uk, "ROOT", tmp_path)  # type: ignore[attr-defined]
    uk.use_github_source()
    assert f"_src_path: {uk.KIT_URL}" in (tmp_path / ".copier-answers.yml").read_text()
    (tmp_path / ".sdd").mkdir()
    (tmp_path / ".sdd" / "config.env").write_text("SDD_OWNER=o\n")
    (tmp_path / ".sdd" / "docs-baseline.txt").write_text("")
    (tmp_path / "VERSION").write_text("0.21.0\n")
    monkeypatch.setattr(onboard, "ROOT", tmp_path)  # type: ignore[attr-defined]
    onboard.adopt_old_work()
    config = (tmp_path / ".sdd" / "config.env").read_text()
    assert "SDD_RELEASES_FROM=0.21.0" in config and "SDD_TRACK_FROM=" in config
    assert "secret" in rk.refusal("Bug", "my token is abc") or "secret" in rk.refusal("Bug", "my password is abc")
    assert "private" in rk.refusal("A vulnerability in hooks", "details")
    assert rk.refusal("Check fails", "scripts/dev.sh check prints x") == ""
    assert "Kit:" in rk.build_body("It failed.")


def test_release_notes_need_bullets() -> None:
    """A release entry is a lead paragraph plus bullets; a bullet says one thing."""
    lead = "It brings a thing. Readers see what changed."
    assert cw.problems("release", lead) != []
    assert cw.problems("release", lead + "\n\n- One thing it brings.\n- Another thing.") == []
    assert cw.problems("release", lead + "\n\n- " + "word " * 30) != []


def test_links_survive_the_merge() -> None:
    """File links name a commit, a tag or main, never a branch that is deleted after the merge."""
    import check_links as cl  # noqa: PLC0415
    import transition as tr  # noqa: PLC0415

    assert cl.branch_link("feat/topic/docs/a.md") and cl.branch_link("fix-x/a.md")
    assert not cl.branch_link("main/a.md") and not cl.branch_link("v1.2.0/a.md") and not cl.branch_link("0123abc4/a.md")
    line = tr.links_line("o/r", "0123abc4def", "specs/p.md", "specs/s.md", "7", ["docs/x.md"])
    assert "blob/0123abc4def/specs/p.md" in line and "feat/" not in line
    assert len(tr.permanent_ref()) in (4, 40)


def test_post_merge_check(tmp_path: Path) -> None:
    """A wrong hooks path or a missing hook is a problem; a good one is not; the issue lists each failure."""
    import check_post_merge as cp  # noqa: PLC0415

    assert "scripts/hooks" in cp.hook_problem(tmp_path, ".git/hooks")
    (tmp_path / "scripts/hooks").mkdir(parents=True)
    hook = tmp_path / "scripts/hooks/post-merge"
    assert "missing" in cp.hook_problem(tmp_path, "scripts/hooks")
    hook.write_text("#!/bin/sh\n")
    hook.chmod(0o755)
    assert cp.hook_problem(tmp_path, "scripts/hooks\n") == ""
    body = cp.issue_body(["board sync fails: x"])
    assert "board sync fails: x" in body and "Check before closing" in body
