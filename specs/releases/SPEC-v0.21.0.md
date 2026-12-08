---
type: SPEC
title: SPEC v0.21.0 CLI design skill
description: Acceptance criteria for v0.21.0.
issue: 32
version: 0.21.0
prd: PRD-v0.21.0.md
---
# SPEC v0.21.0

**Issue:** #32. **PRD:** [PRD-v0.21.0](PRD-v0.21.0.md).

No diagram: skills are plain markdown, no code flow changes.

- **AC1** The `cli-design` skill ships and is named in AGENTS.md and the skills page (*Test: `test_new_skills_ship`*)
- **AC2** The `mock` skill points to `cli-design` for a CLI (*Test: `test_new_skills_ship`*)
- **AC4** File links name a commit, a tag or main, never a branch (*Test: `test_links_survive_the_merge`*)
- **AC5** Every skill ends with a See also line naming skills that exist, and the skills page lists each one once, under one concern (*Test: `test_skills_are_disambiguated`*)
- **AC3** SpecGate's own `.claude/skills` is one link to `template/.claude/skills` (*Test: manual*)
