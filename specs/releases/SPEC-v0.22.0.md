---
type: SPEC
title: SPEC v0.22.0 Worktree skill and sub-agents first
description: Acceptance criteria for v0.22.0.
issue: 34
version: 0.22.0
prd: PRD-v0.22.0.md
---
# SPEC v0.22.0

**Issue:** #34. **PRD:** [PRD-v0.22.0](PRD-v0.22.0.md).

No diagram: a rule and a skill, no code flow changes.

- **AC1** The constitution has the Sub-agents first rule and AGENTS.md points to it (*Test: `test_sub_agents_rule_and_worktree_skill`*)
- **AC3** With gates on, a merged PR moves its card to Done and closes the issue; a post-merge hook syncs the board after a pull (*Test: `test_merge_moves_the_card_to_done_when_gated`*)
- **AC2** The worktree skill ships, is on the skills page and has a See also line (*Test: `test_sub_agents_rule_and_worktree_skill`*)
