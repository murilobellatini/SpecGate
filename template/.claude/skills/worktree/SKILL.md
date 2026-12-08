---
name: worktree
type: Skill
description: "Work in parallel without collisions: one git worktree per agent or card, the merge queue lands the PRs in order. Use when a sub-agent or another agent works on the same repo, or a card needs its own folder."
---
# worktree: one folder per card

A worktree is a second checkout of the repo on its own branch. Two agents never share a folder, so they never overwrite each other. Rule: `CONSTITUTION.md` (Sub-agents first, Small PRs).

## Parallel only when the files differ
Worktrees help only when agents touch different files. Before you start two, run the plan (step 0). A file in both lists, or a shared one (`CHANGELOG.md`, `VERSION`, an index, a lock file, a generated file), means a conflict: **do not start a second agent. Send the task to the agent already working there** (`SendMessage` to its id), so both changes live in one worktree and it merges them itself.

## When
- A sub-agent builds a card while you work on another.
- Another agent already runs on the repo (`git worktree list`, `tmux ls`).
- A long task must not disturb your working folder.

Working alone on one card: stay in the main folder, no worktree.

**Enforced.** A Claude Code hook (`.claude/settings.json`, `scripts/agent/require_worktree.py`) blocks a sub-agent that can edit unless it starts with `isolation: "worktree"` and its brief has a `Files:` line, and blocks one whose files overlap a running agent (`scripts/agent/agent_overlap.py`), naming the agent to message. Read-only agents (Explore, Plan, web-fetch) run in the main folder.

## Steps
0. **Plan.** Before any agent starts, run `scripts/dev.sh agents`. It reads the `Files` of the In Development cards; a card with none gets them from its SPEC or you estimate them first. Cards that share files come back as one agent; start exactly those agents (on Claude Code the hook blocks any other).
1. **Create.** `git worktree add ../<repo>-<card> -b <type>/<topic> origin/main`. One worktree, one branch, one card.
2. **Hand over.** Give the sub-agent the path and a brief (goal, a `Files:` line, rules, "answer in 5 lines max"). It commits with `Refs #n` and pushes; the pre-push hook opens the draft PR.
3. **Land.** A green PR goes to the merge queue (skill `close`). Never force push, never merge by hand.
4. **Clean up.** `git worktree remove ../<repo>-<card>`, then `scripts/dev.sh board clean`. GitHub deletes the remote branch.

## Watch
- Hooks run in each worktree: it needs the same tools as the main folder.
- A conflict names its files: fix them on the branch (merge `main` in), push, and the queue retries.
- Never leave a worktree behind: `git worktree prune` lists stale ones.

## See also
One job per skill: `board` (which card next), `close` (landing), `bundle-release` (many cards at once), `pick-model` (the model per sub-agent).
