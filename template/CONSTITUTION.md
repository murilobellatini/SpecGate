---
type: Policy
title: Coding Constitution
description: Principles for every human and AI contribution, with the check that enforces each one.
---
# Coding Constitution

These rules apply to every human and AI contribution. Each rule lives here once, with its check; a rule without a check is only a wish.

## Code

- **Quality:** independently testable features, explicit and tested business logic, simple over abstract, strict types, methods under 70 lines.
- **Readable code:** at most 2 levels of nesting, early returns, one job per function, no repeated logic; extract a named method.
- **Estimate and actual:** a card has an `Estimate:` line before In Development and an `Actual:` line before Acceptance, so estimates improve (`scripts/dev.sh board effort`).
- **Flow drawn:** every change to `src/` logic ships with an updated Mermaid sequence diagram in its SPEC, in one colour code: green new, yellow changed, grey unchanged, red removed. Doc-only changes need none (`check_sequence.py`).
- **Typed data, not loose shapes:** data classes instead of `dict[str, Any]` and tuple returns, `Literal` types or enums for fixed words (status, severity, action), and `tuple` or `frozenset` for constants that never change. The code reads like its domain. Python: enforced by `check_shapes.py`, old uses on a baseline that only shrinks. Other languages: onboarding opens an issue to add the same check.
- **No copies, no dead code:** shared code lives in one place, unused code is deleted, a file stays under 300 lines. Any language; old findings sit on a baseline that only shrinks.
- **Docstrings everywhere:** every function, method and class says in plain words what it does.
- **Zero-cost tests:** everything runs locally with fakes, never a paid API.
- **Security, proportionate:** validate server side at every boundary, least privilege, human approval for risk.
- **Read headers first:** every markdown file starts with [OKF ↗](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md) front matter (`type`, `title`, `description`). When you scan the repo, run `scripts/dev.sh headers` or read only the first lines of a file, and open the whole file only when the header says it matters.
- **One version:** every visible version mention (README, banners, docs) equals `VERSION`. Bump it, then run `scripts/dev.sh version --fix`.
- **Outside links carry ↗:** a link that leaves the project ends its text with the arrow.
- **No hidden work:** every change has an issue in In Development, batched only when the issues are similar. Building starts only in In Development, even when the spec review is skipped. Every move of a card leaves a comment in the owner's style with clickable links from high to low (PRD, SPEC, PR, files). A skipped step is flagged, never silent.
- **Security reports stay private:** never in an issue, PR or comment. Private advisory only.
- **No secrets:** never in code, git or output. `.env` is git-ignored.
- **Low token use:** small one-job files, no dead code, NEW KIT WORDS.

## Design

- **Least text:** a screen is understood by sight. A fix that only adds words is not a fix.
- **Reuse and extend:** one component for one kind of thing, configured. No second interface.

## Docs

- **Evidence:** numbers, not adjectives.
- **Short writing:** everything written follows the skill `write-short`.
- **Decide from the record:** before advising or opening an issue, read the related ADRs, PRDs and SPECs (`scripts/dev.sh context`) and cite them.
- **Decisions as ADRs:** every decision is an ADR in `docs/adr/`; the skill `decide` writes it.
- **Links checked:** `scripts/checks/check_links.py`.
- **Banners current:** `scripts/dev.sh banners --check`, in CI and pre-push.
- **Spec first:** one PRD and one SPEC per issue, same issue and version, reviewed in a draft PR first. Every criterion names its test.

## Work flow

- **Backlog first:** every ask becomes an issue on the board with its own PRD. `Priority` ranks the work; `Waiting on` says why a card is stuck.
- **Columns:** Backlog, Specification, Spec Review, In Development, Acceptance, Done.
- **Ready to build:** a card enters In Development only with its PRD, its SPEC and its `Files` (the files and folders it touches, from the SPEC's `Files:` line). Delegating a card without `Files` starts with estimating them.
- **Gates:** the owner decides at gate 0 (idea goes to Specification), gate 1 (spec approved, the only build trigger) and gate 2 (accepted, Done). How is set once in `.sdd/config.env` (`SDD_GATE_MODE`): `chat` (default): the agent asks one plain question in chat and on a yes records the owner's own words with `scripts/checks/approvals.py approve` and moves the card; an approval is tied to the spec files, so an edited spec needs a new yes, and no quote means no move. `manual`: only the owner moves those cards. `off`: no check. Before gate 1, agents write only specs, in a draft PR.
- **Agent moves:** Backlog to Specification after gate 0; Specification to Spec Review when the draft is ready; In Development to Acceptance when the PR is ready (`scripts/board/sync_board.py`); after the owner's yes, Done.
- **Sub-agents first:** delegate implementation, research and long reads to sub-agents, one worktree per card (skill `worktree`, enforced: the Agent hook blocks an editing sub-agent without `isolation: "worktree"`), with the model from `pick-model`. Plan before you spin off: `scripts/dev.sh agents` reads the In Development cards and groups cards that share files into one agent (any AI tool can run it); on Claude Code a hook blocks any agent outside the plan. Agents run in parallel only when their files differ; work that touches the same file goes to the agent already there (`SendMessage`), in its worktree. A hook enforces it. Each gets a self-contained brief: goal, a `Files:` line, rules, and "answer in 5 lines max". Pull back only the result. Do small one-command tasks yourself.
- **Small PRs:** one concern per PR, in its own worktree.
- **Pre-push only:** tests and checks run only in the pre-push hook. Never run `scripts/dev.sh test` or `check` by hand before pushing; commit often, push once, fix and push again only if it fails.
- **Pull request:** every branch gets a PR. The pre-push hook opens a draft after the first push (`board pr`); mark it ready and CI (`ci`) runs. The ruleset blocks merges without a PR and a green `ci`.
- **Merge queue:** the queue squash-merges one PR at a time, never red; a conflict is labelled `needs-fix`. Gates on (`chat`, `manual`): a ready PR moves its card to Acceptance and waits for the owner's yes; Done merges it. Gates `off`: a green ready PR merges by itself.
- **Close only via Acceptance:** an agent never closes, drops or merges an issue outright: the card moves to Acceptance, and gate 2 moves it to Done. Every close has a reason comment. The agent ticks `Check before closing` items with proof; open ones end `(owner)` with a link.
- **Report upstream:** when the kit breaks or could be better, offer once to report it (skill `kit-feedback`). Nothing is sent without the consumer's yes to the exact text.
- **Pushback:** Acceptance back to In Development.
- **Clean up:** after the merge, delete the branch and worktree. `board clean` removes every finished branch, local and remote (one `gh` call), and any branch with no PR whose changes are already in main, except one in use, with an open PR or in a worktree; CI runs it on main, so the branch list shows only work in progress.
- **Always document:** every `feat` and `fix` gets a PRD and a SPEC, and every `feat` records its design choice in an ADR (or `ADR: none, <why>`). Skipping an approval never skips these documents: they are how the design stays visible. `No PRD` is for chore, docs, ci, test, refactor, style and build only.
- **Add to the batch:** when the owner says to add something to the batch, the agent opens a new issue or updates the current one (renaming it so the title still fits), and says which.

## Enforcement map

| Rule | Check |
|---|---|
| Methods under 70 lines, docstrings, nesting | `scripts/checks/check_code.py`, CI and pre-push (Python) |
| Version mentions match `VERSION` | `check_versions.py` |
| A clickable mock keeps the template's page engine, only its data changes | `check_mock.py` |
| Every markdown file has OKF front matter; outside links end with ↗ | `check_okf.py`, `check_external.py` |
| Work always has an issue in In Development; skipped steps flagged; every move has a comment with links (PRD, SPEC, PR, files) | `gates.py track` (column and comment trail), `board move`, Skipped pill and label |
| Security reports and secrets never in issues or comments | `check_writing.py` security rule, `SECURITY.md`, issue config link |
| No secrets in code or git | gitleaks in pre-commit and CI, `.gitignore` for `.env` |
| Spec first | `scripts/checks/check_spec_pair.py`, CI |
| Backlog first | project board columns, PR template asks the issue number |
| Gates 0 and 1 | `scripts/checks/gates.py go`, `approvals.py verify`, CI, pre-push |
| Open items owned | `scripts/checks/gates.py open`, CI |
| Gate 2, close only via Acceptance | `scripts/checks/gates.py close`, `sync_board.py` |
| Owner approval (modes chat, manual, off) | `scripts/checks/approvals.py`, `tests/sdd/test_approvals.py` |
| Banners current | `scripts/generators/make_banners.py --check`, CI and pre-push |
| Kit updates land on a branch; a clash opens a Critical issue; no marker is pushed | `update_kit.py`, pre-push marker check |
| A logic change has a sequence diagram | `check_sequence.py` |
| Estimate before building, actual before Acceptance | `effort.py`, `transition.py` |
| The kit agrees with itself: help, paths, skill counts, checks named | `check_consistency.py` |
| Typed data: no `dict[str, Any]`, no tuple returns, constants as tuples (Python) | `check_shapes.py` and `.sdd/shapes-baseline.txt` |
| No copied code, no dead code or files, no huge files (any language) | `check_dry.py` and its baselines |
| Decisions as ADRs, numbered, with a status and in the index | `check_adr.py`, skill `decide` |
| New issues cite related ADRs, PRDs and SPECs | `new_issue.py` with `context.py` |
| Clean up after merge | `scripts/hooks/post-merge`; GitHub deletes remote branches |
| Versioned releases | `VERSION`, `CHANGELOG.md`; CI tags and releases, `scripts/ci/releases.py check` |
| Writing style (owner) | `scripts/checks/check_writing.py`, CI, pre-push, release workflow, `writing-style.yml` |
| No duplicate issues | `scripts/board/new_issue.py` (searches open and closed issues; reopen, extend or explain) |
| Readable history | `scripts/checks/check_commit_msg.py` in the commit-msg hook and in CI |
| Branching and SemVer | `scripts/hooks/pre-push`, `scripts/checks/check_semver.py`, `tests/sdd/test_semver.py`, CI (branch names, no direct push to main, bump matches type) |

## Branching, commits, versions

Trunk-based: `main` is always releasable. Every change reaches `main` through a green-CI pull request, squashed into one commit.

- **Branches:** `feat/`, `fix/`, `docs/`, `ci/`, `chore/`, `refactor/`, `test/` or `perf/`, then a lowercase dashed topic.
- **Commits and PR titles:** `type(scope): plain words`, at most 60 characters, no full stop. Types: feat, fix, docs, ci, chore, refactor, test, perf.
- **Versions (SemVer, checked by `scripts/checks/check_semver.py` in pre-push and CI):** `feat` is minor, `fix` is patch, breaking is major and proposed first. CI tags each `CHANGELOG` version; never tag by hand.
