#!/usr/bin/env python3
"""Block a sub-agent that can edit files unless it runs in its own git worktree. Claude Code PreToolUse hook on the Agent tool.

Usage: wired in `.claude/settings.json`; Claude Code sends the tool call as JSON on standard input.
   Exit 0 lets the call run; exit 2 blocks it and the message on standard error goes back to the agent.
A sub-agent that only reads (Explore, Plan, docs and web helpers) needs no folder. Any other one must be started with
`isolation: "worktree"` (skill `worktree`, rule: CONSTITUTION.md, Sub-agents first) and its brief must hold a `Files:` line, so two agents
that touch the same file are seen and share one worktree. Unreadable input never blocks.
"""

from __future__ import annotations

import json
import re
import sys

READ_ONLY = frozenset({"Explore", "Plan", "claude-code-guide", "web-fetch", "statusline-setup"})
NO_WORKTREE = (
    "Blocked: this sub-agent can edit files, so it needs its own worktree. Start it with isolation: \"worktree\" "
    "(skill `worktree`). A read-only agent (Explore, Plan, web-fetch, claude-code-guide) needs none."
)
NO_FILES = (
    "Blocked: the brief has no `Files:` line. List the files this agent will touch. Agents whose files overlap must not run in "
    "parallel: give them the same worktree, one after the other (skill `worktree`)."
)


def verdict(tool_input: dict[str, object]) -> str:
    """Return the block message for one Agent call, or an empty string when it may run."""
    if tool_input.get("subagent_type") in READ_ONLY:
        return ""
    if tool_input.get("isolation") != "worktree":
        return NO_WORKTREE
    return "" if re.search(r"(?im)^\W*files\s*:", str(tool_input.get("prompt", ""))) else NO_FILES


def main() -> int:
    """Read the tool call from standard input and answer with the exit code."""
    try:
        call = json.load(sys.stdin)
        problem = verdict(call.get("tool_input") or {})
    except (ValueError, AttributeError):
        return 0
    if problem:
        print(problem, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main())
