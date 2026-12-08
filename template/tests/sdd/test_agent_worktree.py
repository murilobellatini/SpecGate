"""Tests of the sub-agent worktree guard, offline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "agent"))
import require_worktree as rw  # noqa: E402


def test_editing_agent_needs_a_worktree() -> None:
    """An agent that can edit is blocked without isolation, and runs with it."""
    assert rw.verdict({"subagent_type": "general-purpose", "prompt": "build it"})
    assert rw.verdict({"prompt": "build it"})
    assert not rw.verdict({"subagent_type": "general-purpose", "isolation": "worktree", "prompt": "Goal: x\nFiles: a.py"})


def test_read_only_agent_needs_none() -> None:
    """Search and docs agents never write, so they run in the main folder."""
    assert not rw.verdict({"subagent_type": "Explore", "prompt": "find x"})
    assert not rw.verdict({"subagent_type": "web-fetch", "prompt": "read x"})


def test_brief_must_list_its_files() -> None:
    """A worktree agent without a Files line is blocked, so overlapping work is seen before it starts."""
    assert "Files:" in rw.verdict({"isolation": "worktree", "prompt": "Goal: build it"})
    assert not rw.verdict({"isolation": "worktree", "prompt": "Goal: x\n- Files: scripts/a.py, docs/b.md"})
