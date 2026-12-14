"""Tests of the sub-agent overlap guard, offline."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "agent"))
import agent_overlap as ao  # noqa: E402


PLAN = [{"scripts/a.py", "docs/x.md"}, {"docs/y.md"}]


def call(files: str, name: str = "a") -> dict[str, object]:
    """Return an Agent tool call whose brief lists these files."""
    return {"tool_input": {"name": name, "prompt": f"Goal: x\nFiles: {files}"}}


def test_files_line_and_overlap() -> None:
    """The Files line is read as paths; a folder overlaps the files inside it."""
    assert ao.files_of("Goal\nFiles: `a/b.py`, docs/c.md.") == {"a/b.py", "docs/c.md"}
    assert ao.overlaps({"scripts"}, {"scripts/a.py"}) == {"scripts"}
    assert not ao.overlaps({"docs/a.md"}, {"scripts/a.py"})


def test_overlapping_agent_is_sent_to_the_running_one(tmp_path: Path) -> None:
    """The second agent on the same file is blocked and told whom to message; a disjoint one runs; finishing frees the file."""
    state, now = tmp_path / "sdd-agents.json", time.time()
    assert ao.pre(call("scripts/a.py"), state, now, PLAN) == ""
    ao.post({"tool_response": 'agentId: "ag-1"'}, state, now)
    message = ao.pre(call("scripts/a.py, docs/x.md", "b"), state, now, PLAN)
    assert "ag-1" in message and "SendMessage" in message
    assert ao.pre(call("docs/y.md", "c"), state, now, PLAN) == ""
    ao.stop({"agent_id": "ag-1"}, state, now)
    assert ao.pre(call("scripts/a.py", "d"), state, now, PLAN) == ""


def test_old_entries_expire(tmp_path: Path) -> None:
    """An entry older than two hours never blocks."""
    state, now = tmp_path / "sdd-agents.json", time.time()
    ao.pre(call("scripts/a.py"), state, now - ao.TTL - 5, PLAN)
    assert ao.pre(call("scripts/a.py", "b"), state, now, PLAN) == ""


def test_plan_groups_tasks_that_share_files() -> None:
    """Tasks that share a path, even through a third task, become one agent; the others stay apart."""
    import plan_agents as pa  # noqa: PLC0415

    plan = pa.group([pa.parse("a: x/1.py"), pa.parse("b: y/2.py"), pa.parse("c: x, y/2.py")])
    assert len(plan) == 1 and set(plan[0][0]) == {"a", "b", "c"}
    apart = pa.group([pa.parse("a: x/1.py"), pa.parse("b: y/2.py")])
    assert len(apart) == 2


def test_agent_outside_the_plan_is_blocked(tmp_path: Path) -> None:
    """No plan, or files that are not one planned group, block the agent at the moment it starts."""
    state, now = tmp_path / "sdd-agents.json", time.time()
    assert "no agent plan" in ao.pre(call("scripts/a.py"), state, now, [])
    assert "not one group" in ao.pre(call("scripts/a.py, docs/y.md"), state, now, PLAN)
    assert "not one group" in ao.pre(call("other/z.py"), state, now, PLAN)
    assert ao.pre(call("scripts/a.py"), state, now, PLAN) == ""


def test_cards_are_planned_from_their_files(tmp_path: Path) -> None:
    """Cards with Files are grouped; a card with none takes the SPEC's Files line; one with neither must be estimated."""
    import plan_agents as pa  # noqa: PLC0415

    (tmp_path / "specs" / "releases").mkdir(parents=True)
    (tmp_path / "specs" / "releases" / "SPEC-v1.0.0.md").write_text("---\nissue: 7\n---\n**Files:** `docs/b.md`, `x`\n")
    cards = [
        {"number": 5, "title": "one", "files": "x/a.py, y"},
        {"number": 7, "title": "two", "files": ""},
        {"number": 9, "title": "three", "files": ""},
    ]
    tasks, empty, fill = pa.card_tasks(cards, tmp_path)
    assert empty == ["#9 three"] and fill == {7: "docs/b.md, x"}
    assert len(pa.group(tasks)) == 1  # #5 and #7 share the folder x


def test_files_line_keeps_leading_dot() -> None:
    """A dot folder such as .github keeps its dot; the full stop ending a sentence is dropped."""
    import agent_overlap

    assert agent_overlap.files_of("Files: `.github/`, .sdd/config.env, src/a.py.") == {".github", ".sdd/config.env", "src/a.py"}
