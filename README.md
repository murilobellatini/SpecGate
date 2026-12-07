<div align="center">

![specgate](docs/assets/banners/hero.svg)

[![CI](https://img.shields.io/github/actions/workflow/status/murilobellatini/specgate/test.yml?label=CI&logo=githubactions&logoColor=white)](https://github.com/murilobellatini/specgate/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/murilobellatini/specgate?sort=semver&logo=github)](https://github.com/murilobellatini/specgate/releases)
[![License](https://img.shields.io/github/license/murilobellatini/specgate)](LICENSE)
[![Copier](https://img.shields.io/badge/template-Copier-blue)](https://copier.readthedocs.io)
[![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Copilot%20%C2%B7%20Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini-informational)](template/AGENTS.md.jinja)

**Spec-driven development for any GitHub repo.**
A project board, agent rules, gates and releases, installed in one command.
The agent does the work. You say yes.

[Install](#install) · [How it works](#how-it-works) · [Gate modes](#you-choose-who-moves-the-cards) · [FAQ](#honest-limits-and-faq)

</div>

---

## Why specgate

AI coding agents are fast and sure of themselves. Without a process they build the wrong thing quickly, skip the spec, and close their own tickets. specgate puts a small, strict process around them, and checks it with code, not with promises.

- **No spec, no code.** Every ask becomes an issue and a PRD plus SPEC pair, reviewed in a draft PR first.
- **Three gates, decided by you.** Idea, spec, done. A build without a recorded yes fails in the git hook and in CI.
- **Every rule has a check.** A rule that nothing enforces is only a wish, so the constitution lists the check next to each rule.
- **Works with your tool.** One `AGENTS.md` that Claude Code, Copilot, Cursor, Codex and Gemini all read.
- **Updatable.** Built on [Copier ↗](https://copier.readthedocs.io): `copier update` brings new versions and keeps your edits.

It started as the working method of a real project, and was then scrubbed into a template that is tested on every change.

## How it works

![how](docs/assets/banners/how.svg)

![lifecycle](docs/assets/diagrams/lifecycle.svg)

```mermaid
sequenceDiagram
    actor You
    participant Agent
    participant GitHub as GitHub board
    participant CI as Hooks and CI
    You->>Agent: "Add dark mode"
    Agent->>GitHub: open issue, draft PRD + SPEC
    Agent->>You: Approve spec #12 to build?
    You-->>Agent: "yes, build it"
    Agent->>GitHub: approval comment (your words + spec hash), card to In Development
    Agent->>CI: tests first, code, pull request
    CI-->>GitHub: green, merge queue squashes
    GitHub-->>You: card in Acceptance, proof attached
    You-->>Agent: "accepted"
    Agent->>GitHub: card to Done, tag and release
```

1. **Ask.** Say what you want. The agent opens an issue on the board.
2. **Specify.** The agent drafts a PRD and a SPEC with acceptance criteria that each name their test. You review the draft PR.
3. **Approve.** You answer one plain question in chat. The agent records your words and moves the card.
4. **Build.** Tests first, small PRs, green CI, merge queue. Versions, changelog and tags come from `VERSION`.
5. **Accept.** The card waits in Acceptance until you say it is done.

<details>
<summary><b>What the agent may never do</b></summary>

- Build a card you did not approve.
- Approve for you, or write your quote itself.
- Push to `main`, or close or merge an issue outright.
- Move a card into In Development or Done by any other way than the gate.

Each of these is a check in the pre-push hook and in CI, not only a line in a prompt.

</details>

## Install

![install](docs/assets/banners/install.svg)

![install](docs/assets/diagrams/install.svg)

Inside the repo you want to make spec-driven:

```bash
curl -fsSL https://raw.githubusercontent.com/murilobellatini/specgate/main/install.sh | bash
```

The installer checks `git`, `python3` and `gh`, signs you in with the project scope, installs Copier for you (pipx, uv or pip), copies the template, creates the board, installs the hooks and your project packages. It never uses `sudo`. Add `--dry-run` to see every step first, or read [install.sh ↗](https://github.com/murilobellatini/specgate/blob/main/install.sh) before you run it.

Then add the repo secret `BOARD_TOKEN` (a token with repo and project scopes) so CI can read and move the board, and tell your AI tool:

> Read AGENTS.md and open my first issue.

<details>
<summary><b>Install by hand</b></summary>

```bash
gh auth refresh -s project
pipx install copier
git switch -c chore/specgate
copier copy --trust gh:murilobellatini/specgate .
python3 scripts/setup/onboard.py
```

</details>

### The board you get

Onboarding copies a template board into your account: a **Backlog** table view and a **Board** Kanban view, the six columns, and fields for priority, package, PRD, waiting on and the models. Kanban suits AI agents because work flows card by card and the owner sees the next gate at a glance.

### Onboarding asks you to choose

| Question | Options | Default |
|---|---|---|
| Who moves the cards at the gates | `chat`, `manual`, `off` | `chat` |
| Git hooks | `pre-commit` (lint, secret scan), `commit-msg` (readable titles), `pre-push` (tests, gates), `post-merge` (board sync) | all four |
| Traceability matrix | fail a push when an acceptance criterion names no test | on |
| Language | `python`, `typescript`, `other` (picks lint, type and test commands) | `python` |

Every answer lives in `.sdd/config.env`. Change it any time, no re-install.

<details>
<summary><b>Answer the questions without a prompt</b></summary>

```bash
copier copy --trust gh:murilobellatini/specgate . \
  -d project_name="My App" -d repo=my-app -d owner=your-login -d owner_name=You \
  -d language=typescript -d test_cmd="npm test" -d gate_mode=chat \
  -d traceability=true -d hooks=pre-push -d hooks=commit-msg
```

`language` is `python`, `typescript` or `other`. It only picks default lint, type and test commands, which you can change any time in `.sdd/config.env`.

</details>

<details>
<summary><b>Update later</b></summary>

```bash
copier update --trust
```

Copier merges the new template version into your repo and keeps your edits. Files you own are never rewritten: `VERSION`, `CHANGELOG.md`, `specs/PRD.md`, `specs/SPEC.md`. Review the diff and commit it on a branch.

</details>

## You choose who moves the cards

![modes](docs/assets/banners/modes.svg)

Set once at onboarding as `gate_mode`, change it any time in `.sdd/config.env`.

| Mode | Who moves the cards at the gates | The check |
|---|---|---|
| `chat` (default) | The agent, after you say yes in chat. It records your own words and a hash of the spec. | A build needs a matching approval comment. An edited spec needs a new yes. |
| `manual` | Only you. The agent is told to wait. | The card must be in In Development. Optionally, the last mover must not be a listed agent login. |
| `off` | Nobody is checked. | None. |

## Enforced by code, not by habit

| Rule | Check | Where it runs |
|---|---|---|
| Branch names: `feat/`, `fix/`, `docs/`, `ci/`, `chore/`, `refactor/`, `test/`, `perf/` + a lowercase topic | `check_semver.py` | pre-push, CI |
| SemVer: `feat` bumps minor, `fix` and `perf` bump patch, `!` bumps major, a bigger bump needs a `!` | `check_semver.py` | pre-push, CI |
| Commit and PR titles: `type(scope): plain words`, at most 60 characters, lowercase start, no full stop | `check_commit_msg.py` | commit-msg hook, CI |
| No direct push to `main`, squash merges only, `ci` must pass | pre-push hook, branch ruleset | local, GitHub |
| Version, changelog and tag agree | `releases.py` | pre-push, CI |
| Every criterion names an existing test | `trace_report.py` | pre-push, CI |
| No secrets committed | gitleaks | pre-commit, CI |
| Your writing style: lead paragraph, short, no sub-bullets, no em dashes | `check_writing.py` | PR text, release notes, issues and comments |
| No duplicate issues: search open and closed, then reopen, extend or explain | `new_issue.py` (`board new`) | every new issue |

## Traceability you can read

![traceability](docs/assets/diagrams/traceability.svg)

`scripts/dev.sh trace` writes `docs/traceability.md`: every acceptance criterion, its test and its release. Example output:

| Release | Criterion | Test | Status |
|---|---|---|---|
| v0.1.0 | AC1 | `test_approvals::test_quote_must_be_owner_words` | pass |
| v0.2.0 | AC1 | `test_approvals::test_manual_mode_flags_an_agent_mover` | pass |
| v0.2.0 | AC2 | `manual` | manual |

A criterion that names no test, or a test that does not exist, fails the push and CI.

## One command for everything

```text
$ scripts/dev.sh
My App Delivery Tracker  spec-driven development, one command

Start
  setup                      install the project packages
  onboard [--ruleset]        create the board, columns, fields, labels, hooks
  hooks                      install the git hooks you chose

Quality
  check [lint|types|trace]   lint, types, code rules, banners, traceability
  test [args]                run the SDD script tests and your project tests

Specs and docs
  trace [--check]            write docs/traceability.md; --check fails on a criterion with no test
  banners [--check]          write the README banners, or fail when one is stale

Board
  board sync | queue | models

Gates
  gate go | approve | verify | close | open
```

Output is grouped, timestamped and coloured on a terminal, with a one-line summary per run.

## What is inside

![inside](docs/assets/banners/inside.svg)

| Piece | Where |
|---|---|
| Agent rules and constitution, a check next to every rule | `AGENTS.md`, `CONSTITUTION.md` |
| 13 skills: issue, board, spec, mock, decide, deliver, close, hooks, visual-docs, write-short, pick-model, bundle-release, issue-update | `.claude/skills/` |
| Gates and chat approvals | `scripts/checks/gates.py`, `approvals.py` |
| Board sync and merge queue | `scripts/board/` |
| Git hooks: pre-push, commit-msg, pre-commit | `scripts/hooks/` |
| CI, merge queue, release and tags | `.github/workflows/` |
| PRD and SPEC templates, one pair per release | `specs/` |
| Generated README banners, checked for staleness | `scripts/generators/make_banners.py` |
| Settings every script reads | `.sdd/config.env` |

<details>
<summary><b>Compared with other spec-driven tools</b></summary>

As far as we know, the other tools focus on writing the spec. specgate focuses on the process around it, and works next to them.

| | Spec authoring | GitHub Projects board | Gates enforced in hooks and CI | Human approval recorded | Releases and tags | Updatable template |
|---|---|---|---|---|---|---|
| [Spec Kit ↗](https://github.com/github/spec-kit) | yes | no | partly | no | no | no |
| [OpenSpec ↗](https://github.com/Fission-AI/OpenSpec) | yes | no | no | no | no | no |
| **specgate** | yes (PRD and SPEC) | yes | yes | yes | yes | yes (Copier) |

This table is our reading of their public docs. Open an issue if it is out of date.

</details>

## Honest limits and FAQ

![trust](docs/assets/banners/trust.svg)

<details>
<summary><b>Can the agent fake my approval?</b></summary>

In `chat` mode the approval is a recorded quote, not a lock: GitHub cannot prove who typed it, so the agent could in theory write one. The comment is visible, tied to the spec hash, and refused if the quote is empty or one word. For a hard lock, use `manual` mode with a separate agent login, or add a required review on `main`.

</details>

<details>
<summary><b>Does it work for languages other than Python and TypeScript?</b></summary>

Yes. Choose `other` and set your own lint, type and test commands in `.sdd/config.env`. The docstring and nesting checks apply to Python only.

</details>

<details>
<summary><b>Will it break my existing AGENTS.md or CONSTITUTION.md?</b></summary>

Copier asks what to do for each file that already exists. Install on a branch, keep your own rules, merge the gates section in, and review the diff before you commit.

</details>

<details>
<summary><b>What does it cost to run?</b></summary>

One CI job per pull request, which GitHub bills at a minute or more. Tests never call a paid API. The board and merge queue use the GitHub API only.

</details>

<details>
<summary><b>The board setup failed. What now?</b></summary>

`onboard.py` sets the six columns through GitHub's GraphQL API. If GitHub changes that API, create the columns by hand (Backlog, Specification, Spec Review, In Development, Acceptance, Done) and run the script again for the fields and labels.

</details>

## Contribute

The template tests itself: CI generates a sample project for each language and gate mode and runs its checks. Read [CONTRIBUTING.md](CONTRIBUTING.md), open an issue, or send a pull request with a Conventional Commit title.

## License

[Apache-2.0](LICENSE).
