---
type: Changelog
title: Changelog
description: One entry per release; the newest entry is the release notes.
---
# Changelog

## 0.43.0

Copied and unused code can no longer grow, in any language.

- New `check_dry.py`: copied blocks, rewritten helpers, unused files and names, long files.
- Old findings sit on a baseline that only shrinks.
- Tests run from a pre-push hook can no longer write into your repo.

## 0.41.1

Fixes for the kit update, the hooks and the skills. The README now says what the gates really do. On 0.41.0 or older, set `_src_path` to the GitHub URL and commit before updating.

- A kit update across the skill renames now passes the kit files check.
- `scripts/dev.sh update` no longer stops on a dirty tree for `gh:` or local sources.
- Gates: your agent asks first and every yes is recorded. A [hard lock](docs/gate-modes.md) is optional.
- Pushing only tags skips the branch checks.
- A draft PR takes its title from `feat`, then `fix`, then other commits.
- `board` and `build-spec` name current skills and branches, and drop a network claim.
- Plugin `spec` and `mock` say to build directly after your go.
- Your own skill named `deliver` no longer fails the kit tests.

## 0.41.0

Try five SpecGate skills in Claude Code before adding the gates. A new skill checks whether the code does what the spec says.

- Plugin: `spec`, `mock`, `decide`, `bold-review` and `ai-manifest`, with no board or hooks.
- New skill `verify`: met, not met or cannot tell, per acceptance criterion. Advice only.
- `spec` asks at most 3 questions, only when the answer changes a criterion.
- `specs/SPEC.md` says how the product works today, and `close` keeps it current.
- `autopilot` reports tokens spent against estimate. It sets no cap.
- A test now checks every kit skill's name, description and "See also".
- Fixed: a broken update path now fails our template test.

## 0.40.0

Hand over more work, get a second opinion, and see your release at a glance.

- New skill `autopilot`: give a goal and leave, it stops at your test environment.
- One page shows all [delivery modes](template/docs/modes.md).
- Renamed: `deliver` is now `build-spec`, `agile-delivery` is `ship-small`, `bundle-release` is `batch-build`.
- New skill `release-overview`: one table of the coming release.
- New skill `bold-review`: a bold-founder review of a plan before you spend.
- New skill `ai-manifest`: an app's AI rules in plain words.
- Docs now say consumer and consumer repo, with a short glossary.

## 0.39.0

Every clickable mock now opens with one picture of the idea.

- First screen: consumer, new thing, result, with a green and grey legend.
- The old intro folds under "Details".
- `scripts/dev.sh check` fails a mock with no overview, over 90 words or no legend. Older mocks fail until you regenerate them from the template.

## 0.38.0

People with no GitHub account can now send a report with one yes.

- Your AI tool sends it to the web form. Nothing to paste.
- A name or email is optional and stays private.
- The owner reads each one before it goes public.

## 0.37.0

Reporting a problem to SpecGate now takes one yes, and private info is removed first.

- `board report` shows the text and sends nothing until you approve that exact text.
- Emails, links, paths, keys and your repo's names are removed.
- Your AI tool offers a report when it sees something to improve.
- Reports are labelled for a public board. A web form script covers people with no account.

## 0.36.0

Six backlog fixes: safer pushes and releases, plus clearer design, speed and brand rules.

- A push from a worktree no longer lets the tests touch your real repo.
- A tag that is not a version no longer breaks the release notes.
- New design rules: least text, and reuse before adding a second interface.
- Mocks get a design review before you see them.
- Agile delivery says how to finish fast without skipping tests.
- Banners show your own logo and tint the background with your colours. `Files:` lines keep a leading dot.

## 0.35.1

Company data now ends up on the company GitHub, and every board is built by code on your own host.

- Company data on a personal github.com account stops with numbered steps to move it to your company GitHub, filled in.
- The board is never copied: it is built by API, with the same fields, colours, views and workflows as the template board.
- Enterprise Server before 3.20 gets four manual steps for the views. `--template-board` and `SDD_TEMPLATE_BOARD` are gone.

## 0.35.0

Onboarding asks where your code and data may go before it creates or sends anything, so a repo at work stays within company rules.

- The installer and `onboard.py` read the host of `origin`, ask "company or confidential?" (Enter means yes), show what goes where and wait for `yes`.
- Company mode, the default: every `gh` call goes to the repo's host, no public board copy, no kit feedback to the public SpecGate repo.
- With no terminal, an AI agent must pass the owner's answer: `--data company --yes`.
- Links in comments and release notes use the repo's host. Docs list what leaves your machine.

## 0.34.0

A release that changes no app file no longer needs a PRD and a SPEC. The files decide, not the agent.

- A feat or fix PR may say `No PRD: <why>` with a `Skipped:` line when no file under the code folders changed.
- A CHANGELOG entry with `No app change: <why>` needs no PRD or SPEC, and the release notes skip that link.
- A changed app file blocks the waiver, whatever the PR says.

## 0.33.0

Clickable mocks always look the same: one template, only the data changes.

- New `mock/template.html`, the page of the FitGo two-tabs mock: intro, step map, Today against New, and an end step with Yes, Partly, Not yet.
- The `mock` skill copies it and edits only the data block.
- `check_mock.py` fails a mock in `docs/mocks` whose page is not the template's; `dev.sh check` runs it.
- Open any mock with `#test` to walk it in a browser.

## 0.32.0

Fewer failed pushes for small releases. Every gate stays on; the work around them gets shorter.

- `dev.sh board start` opens the issue, writes the estimate and moves the card in one command.
- `dev.sh branch` renames the branch so its prefix fits the VERSION bump.
- A kit update commit may carry `.copier-answers.yml` and `.sdd/config.env`.
- Lint and the code checks leave the kit's own `scripts` and `tests/sdd` alone.
- With Actions off, the workflows are not copied (0.31.0).

## 0.31.2

The kit's self-tests pass in a consumer repo.

- The two tests that read the kit's own `AGENTS.md` and `CONSTITUTION.md` wording run in the kit source only.

## 0.31.1

The release step no longer stops on a tag from before the kit.

- A tag with no PRD file gets its tag name as the title.
- Tags below `SDD_RELEASES_FROM` get no release.
- A tag that fails is reported and the next tags still go out.

## 0.31.0

You can run SpecGate without GitHub Actions, so a solo repo spends no paid minutes.

- New copier option `github_actions` (default yes). Say no and no workflow files are copied.
- The pre-push hook then runs the pull request checks CI would run.
- The merge queue merges without waiting for checks.
- Merging on main tags and publishes the release here; `dev.sh release` does it by hand.

## 0.30.0

Your app's icon and colours now set the look of the README hero, banners and diagrams.

- Onboarding asks if the app has an icon and a palette, and saves the answers in `.sdd/config.env`.
- New onboarding flags: `--icon`, `--brand-from`, `--brand-to`, `--app-name`, `--tagline`.
- Colours come from your palette, else the icon (SVG or PNG, no new packages), else the kit pair.
- New `make_brand_hero.py` writes `brand-hero.svg`; `dev.sh banners` and `check` run it.
- Copier's palette questions default to empty, so an explicit palette is a real choice.

## 0.29.0

Onboarding was run live on a private scratch repo, and the template board became a setting.

- Onboarding saves the real board number in `.sdd/config.env`; before, scripts read board 1.
- `SDD_TEMPLATE_BOARD` or `onboard.py --template-board OWNER/NUMBER` picks the board to copy, public or private. Board visibility stays the owner's choice.

## 0.28.0

Two new skills come from the owner's own work, and two checks come from what FitGo met. Pushes get faster and kit edits leave a reason.

- New `agile-delivery` skill ships small releases to INT and PROD, only when asked.
- New `reverse-engineer` skill rebuilds PRD, SPEC and traceability for code that has tests.
- The pre-push skips the tests for code that already passed, and failed tests run first.
- A commit that edits a kit file needs a `Kit-edit:` reason, or must be a kit update.
- The kit ships a list of its own files, checked for staleness in CI.

## 0.27.2

The branch cleanup now also removes a branch that has no pull request once its work is in main.

- A branch whose files match main is deleted, locally and on GitHub.
- A branch in use, with an open PR or in a worktree is kept.
- The pre-push and post-merge hooks and CI apply the rule.

## 0.27.1

The new visuals now come with a sentence that says what they show.

- The README, how-it-works and inside pages have a lead-in before each visual.
- The `visual-docs` skill asks for one on every diagram.

## 0.27.0

Two new visuals explain SpecGate at a glance: how it is built, and how a change moves from ask to release.

- The architecture shows your AI tools, the SpecGate rules and checks, and your repo.
- The delivery loop shows six steps, each marked YOU or AI, with the three gates.
- A band shows what green looks like: criterion, test, release.
- Both have no background and read on light and dark pages.
- One generator draws them, and CI fails when they are stale.

## 0.26.0

A card now lists the files it touches before work starts, and sub-agents are planned from those lists. Any AI tool can use this; only the automatic blocking needs Claude Code.

- New board field `Files`, required for In Development. It comes from the SPEC's `Files:` line.
- `dev.sh agents` reads the In Development cards and groups cards that share files into one agent.
- A card with no files is estimated first, before any agent starts.
- `dev.sh update` adds the field to an older board.
- Claude Code only: a hook blocks an agent outside the plan. Other tools follow the written rule.

## 0.25.1

Sub-agents are now planned before they start. Tasks that share files become one agent, and the rest run in parallel.

- New `dev.sh agents "task: files"` groups the tasks and prints one line per agent.
- The constitution and the `worktree` skill ask for the plan first.
- The hook blocks an agent that starts with no plan or outside it.

## 0.25.0

Two sub-agents no longer work on the same files. The task goes to the agent already there.

- A hook blocks a new agent whose `Files:` overlap a running one, and names the agent to message.
- That agent builds both changes in its worktree and merges them itself.
- The SPEC lists the files it touches.

## 0.24.0

The kit now checks its own post-merge steps when you onboard or update, and tells you on the board when one is broken. Sub-agents that edit files must use their own worktree.

- New `dev.sh postmerge` checks the hook, the board sync and the branch cleanup.
- A failure opens one Critical issue in the repo's own board, or comments on the open one.
- It only reads: a post-merge hook the repo had before runs unchanged.
- A Claude Code hook blocks a sub-agent that can edit unless it runs in its own worktree. Work on the same file shares one worktree.

## 0.23.0

A repo can now update the kit by itself, even an older one, and tell SpecGate when something is wrong. GitHub release notes read like a real changelog.

- `dev.sh update` uses the GitHub source and adds new config keys.
- Old releases and commits are set aside, so an older repo passes.
- New `board report` and a `kit-feedback` skill open an issue on SpecGate.
- Sync puts every new issue in Backlog.
- Release notes need a lead and bullets, and link the full changelog.
- Estimate, Actual and Ratio are filled by code and required to move on.

## 0.22.0

A merge now moves its card to Done and closes the issue, by code. Work goes to sub-agents first.

- Constitution rule: delegate to sub-agents with a short brief.
- New `worktree` skill: one folder per card.
- A post-merge hook syncs the board after a pull.

## 0.21.0

Links in comments and PRs now point to a commit, so they still open after the branch is deleted. Skills have one job each.

- New `cli-design` skill for grouped, readable command lines.
- Every skill ends with a See also line naming its neighbours.
- SpecGate's `.claude/skills` links to the shared skills.

## 0.20.1

The OKF check refuses front matter that is not valid YAML, and `check_okf.py --fix` quotes it. This fixes the error GitHub showed on skills.

- An unquoted colon in a description is refused.
- `--fix` wraps the value in quotes.

## 0.20.0

The sequence-diagram check follows each repo's logic folders, so SpecGate's own flows are drawn in its specs.

- `SDD_LOGIC_DIRS` names the folders the check watches.
- New `tidy-up` skill groups code, folders and docs so a repo reads at a glance.

## 0.19.1

The board sync runs again. A local name hid the cached project id, and a test now keeps it working.

## 0.19.0

PRD, SPEC and ADR are always written: a skipped approval never skips them, and feat and fix PRs are refused without them. Fewer GitHub calls through one cached board read, finished branches are deleted, and an existing repo is adopted in one step.

## 0.18.0

Every release needs a PR. CI fails a main commit that did not come by a PR, and the pre-push hook opens the draft PR itself, so no Actions setting is needed. A card moves on only with its board fields filled.

## 0.17.0

A PR now waits for your yes. With gates on, a ready PR moves its card to Acceptance, Done merges it, and with gates off a green PR merges by itself. The draft PR now says `Closes #n`.

## 0.16.0

Every branch gets a pull request: a workflow opens a draft at the first push. Release notes list the issues and PRs as links. The README gains a Built on GitHub table.

## 0.15.1

Baselines for old code are written at onboarding, so a fresh repo's CI passes and a consumer repo keeps its old findings on a list that only shrinks.

## 0.15.0

Tried live on FitGo, and fixed what broke. Old code is adopted with baselines that only shrink, an earlier git hook keeps running after the SpecGate checks, and any changelog style works. Files a repo already has are never overwritten.

The name is now SpecGate, checked by code. The FAQ explains GitHub rate limits, `board limits` shows what is left, and the comparison with other tools is on the first screen.

## 0.14.0

Every card gets an Estimate before it is built and an Actual before Acceptance, with a ratio per card (`board effort`). A change to `src/` logic needs a sequence diagram in its SPEC, in one colour code.

`check_consistency.py` keeps help text, paths and counts true. New NUMBER fields on the board.

## 0.13.0

Every card move comment ends with clickable links from high to low: PRD, SPEC, PR, files. `board move` refuses a move without the links its column needs, so you can open and test what changed.

The comparison with other tools is now a picture.

## 0.12.0

Typed data is now a constitution rule: data classes, `Literal` types and tuple constants. For Python, `check_shapes.py` enforces it with a baseline that only shrinks. Other languages get an issue at onboarding.

`dev.sh update` brings a new kit version in on a branch. If your edits clash, a Critical issue is created by code, and your agent picks it up first.

## 0.11.0

Decisions are enforced. `check_adr.py` checks ADRs, and `board new` refuses an issue that ignores a related ADR, PRD or SPEC. Agents run `dev.sh context` before they advise.

The Skipped field now shows in every board view. SpecGate has its own ADRs, PRD and SPEC, which stay here.

## 0.10.0

Every move of a card now leaves a comment on the issue: `board move <n> "Column" --note "..."` does both, and the pre-push check fails when a column has no comment.

Building starts only in In Development, even when the spec review is skipped. A skip no longer rescues another column; it sets the Skipped pill.

## 0.9.0

Skipped steps now show as a `Skipped` pill on the card, a label and a comment, and `board skipped` counts them. Every version mention must equal `VERSION`.

Every markdown file starts with OKF front matter, and outside links end with the arrow. Banner colours are yours to set, and a new page shows what the kit ships and what you own.

## 0.8.0

Every pushed commit must name an issue (`Refs #n`) whose card is in a working column, or the push stops. A `Skipped:` line passes with a flag.

SpecGate now has a `SECURITY.md` and private vulnerability reports turned on.

## 0.7.0

Docs are small pages in the hero look, and diagrams read on light and dark. Docs size, your writing style and a private-security rule are enforced.

No hidden work: every change needs an issue in In Development. A skipped step must be declared and gets the `skipped-step` label.

## 0.6.1

Scripts now find `.sdd/config.env` in the folder you run them from, so `board new` and the writing check work in any repo layout.

## 0.6.0

Your writing style is now enforced by code (`check_writing.py`) on PR text, release notes, issues and comments. New issues go through `board new`, which searches every issue first and asks you to reopen, extend or explain, so the backlog has no duplicates. Onboarding adds the `needs-rewrite` label.

## 0.5.0

New modern mark (hexagon, check, circuit nodes) built into the hero banner; no separate icon on the README. Onboarding now copies a template board with two views, a Backlog table and a Kanban Board, and falls back to creating one from scratch. CI checks that banners and visuals are current.

## 0.4.0

One-line installer (`install.sh`): checks tools, signs in, installs Copier, copies the template, onboards, installs packages; `--dry-run` shows every step. New `check_semver.py` enforces branch names and SemVer bumps (feat minor, fix patch, `!` major) in pre-push and CI. README lists every rule with its check.

## 0.3.0

New logo, social card and three diagrams, plus a sequence diagram in the README. Onboarding asks which git hooks to install and whether to enforce the traceability matrix. `scripts/dev.sh` is now one grouped command.

## 0.2.0

Professional README with banners, a flow diagram, badges and collapsible sections. CI checks the PR title, that `VERSION` matches this file, and that banners are current. Tags publish a GitHub release by themselves.

## 0.1.0

First release. Copied from a working project, scrubbed into a Copier template: board setup, agent rules, constitution, 13 skills, gates with chat approvals (`approvals.py`) and three gate modes (`chat`, `manual`, `off`), hooks, CI, merge queue, release workflow and generated banners. Python and TypeScript defaults.
