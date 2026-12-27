---
type: Index
title: Skills
---
![skills](assets/banners/skills.svg)

![flow](assets/diagrams/skills-flow.svg)

# Skills

Plain-markdown work-process skills any AI coding tool can follow. Each is one folder with a `SKILL.md`, sparse and under 60 lines. The usual flow is spec, mock, decide, build-spec, with hooks as the gate and visual-docs for diagrams.

One job per skill. Each ends with a **See also** line that names its neighbours, so nothing is said twice.

**Intake** (Start and keep a card)

| Skill | When to use it | Folder |
|---|---|---|
| kit-feedback | The kit breaks or could be better: report it to SpecGate, once, upstream | [.claude/skills/kit-feedback](../.claude/skills/kit-feedback/SKILL.md) |
| issue | Every new ask: issue on the board with Priority, Package, Waiting on if stuck | [.claude/skills/issue](../.claude/skills/issue/SKILL.md) |
| issue-update | Scope, mock, spec or PR changed: update the body and comment what to review | [.claude/skills/issue-update](../.claude/skills/issue-update/SKILL.md) |

**Plan** (Decide what to build)

| Skill | When to use it | Folder |
|---|---|---|
| pick-model | Before specifying or building an issue: the cheapest model that does it well, and a double check; sets the card fields `Spec model`, `Build model` with `scripts/board/set_models.py` | [.claude/skills/pick-model](../.claude/skills/pick-model/SKILL.md) |
| reverse-engineer | Code has tests but no specs: rebuild PRD, SPEC and traceability, marked reconstructed, no code changes | [.claude/skills/reverse-engineer](../.claude/skills/reverse-engineer/SKILL.md) |
| spec | Before building: PRD, mock, acceptance criteria, test strategy | [.claude/skills/spec](../.claude/skills/spec/SKILL.md) |
| mock | Show the result (output, screenshots, clickable HTML) before any code | [.claude/skills/mock](../.claude/skills/mock/SKILL.md) |
| decide | The owner faces a choice: options, recommendation, trade-offs; then an ADR in `docs/adr/` | [.claude/skills/decide](../.claude/skills/decide/SKILL.md) |
| bold-review | Before spending money: a bold-founder review of a plan, pitch or money case | [.claude/skills/bold-review](../.claude/skills/bold-review/SKILL.md) |
| ai-manifest | An app uses AI: write its guardrails, policy and tools, and show them in plain words | [.claude/skills/ai-manifest](../.claude/skills/ai-manifest/SKILL.md) |

**Build and ship** (Make it and land it)

| Skill | When to use it | Folder |
|---|---|---|
| build-spec | After approval: small releases, tests, tags, status updates | [.claude/skills/build-spec](../.claude/skills/build-spec/SKILL.md) |
| ship-small | The owner says "ship-small": small releases, each tested and sent on to production without asking again | [.claude/skills/ship-small](../.claude/skills/ship-small/SKILL.md) |
| batch-build | Many cards at once: one compatible release, strict merge order, night retries | [.claude/skills/batch-build](../.claude/skills/batch-build/SKILL.md) |
| autopilot | The owner gives a goal and leaves: agents build and test, stops at the test environment. All [modes](modes.md) | [.claude/skills/autopilot](../.claude/skills/autopilot/SKILL.md) |
| release-overview | "release overview": one short table of the coming release | [.claude/skills/release-overview](../.claude/skills/release-overview/SKILL.md) |
| hooks | Install or debug the pre-push test gate | [.claude/skills/hooks](../.claude/skills/hooks/SKILL.md) |
| worktree | One folder per card for parallel agents; the merge queue lands the PRs | [.claude/skills/worktree](../.claude/skills/worktree/SKILL.md) |
| board | Run the work board: build what the owner approved into In Development, open PRs, merge green ones, keep cards current | [.claude/skills/board](../.claude/skills/board/SKILL.md) |
| close | Land a PR: merge on green, close the issue with links, move the card, clean up | [.claude/skills/close](../.claude/skills/close/SKILL.md) |

**Style** (How it reads and looks)

| Skill | When to use it | Folder |
|---|---|---|
| write-short | Any issue, PR, doc or reply: lead paragraph, bullets only if needed, as short as possible | [.claude/skills/write-short](../.claude/skills/write-short/SKILL.md) |
| visual-docs | Banners and diagrams for repo docs, in the app icon and palette look (asked at onboarding) | [.claude/skills/visual-docs](../.claude/skills/visual-docs/SKILL.md) |
| tidy-up | Group code, folders and docs so the repo reads at a glance | [.claude/skills/tidy-up](../.claude/skills/tidy-up/SKILL.md) |
| cli-design | Write a CLI with grouped commands that humans can scan | [.claude/skills/cli-design](../.claude/skills/cli-design/SKILL.md) |
