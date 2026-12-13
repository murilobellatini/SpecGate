---
type: Guide
title: Install
description: Install, onboarding choices and updates.
---
![install](assets/banners/install.svg)

One command copies the template, creates the board and installs the hooks. It checks your tools first and installs what is missing.

![install](assets/diagrams/install.svg)

```bash
curl -fsSL https://raw.githubusercontent.com/murilobellatini/SpecGate/main/install.sh | bash
```

The installer needs `git`, `python3` and `gh`. It signs you in with the project scope, installs Copier (pipx, uv or pip), copies the template and sets up your packages. It never uses `sudo`. Add `--dry-run` to see every step, or read [install.sh ↗](https://github.com/murilobellatini/SpecGate/blob/main/install.sh) first.

Then add the repo secret `BOARD_TOKEN` (repo and project scopes) so CI can read and move the board.

## What leaves your machine

Before it signs in or copies anything, the installer reads the host of `origin`, asks if the repo is a company or confidential one (Enter means yes), shows what goes where and waits for `yes`. With no terminal, as with an AI agent, it stops until the owner's answer comes as `--data company --yes` or `--data open --yes`. It is saved as `SDD_DATA_MODE` and `SDD_GH_HOST` in `.sdd/config.env`.

| Goes to | What | Company mode |
|---|---|---|
| Your git host (github.com, `NAME.ghe.com` or your own server) | board, issues, labels, pull requests, checks | yes, the only place |
| The public SpecGate repo | kit feedback, only when you run `board report` | no, refused |
| github.com downloads | the installer, the kit and its updates; nothing of yours is sent | yes, or a mirror with `SPECGATE_SRC` |

A repo on `NAME.ghe.com` or your own server is always company, and every `gh` call goes there. Empty `SDD_DATA_MODE` counts as company.

On github.com, company data may live only in your company's organisation: one public lookup (`api.github.com/users/OWNER`) checks it. A personal account stops with steps to move the repo to your company GitHub.

Ask your company first about what SpecGate does not control: your AI tool (it sends your code to its provider), GitHub Actions with the `BOARD_TOKEN` secret, and outside links (↗).

## Existing repo

Onboarding sets old findings aside in one step: docs go on a baseline that only shrinks, releases and commits older than the install are not judged, and a PR that says `No PRD: <why>` skips the spec pair.

## Onboarding asks you to choose

| Question | Options | Default |
|---|---|---|
| Who moves the cards at the gates | `chat`, `manual`, `off` | `chat` |
| Git hooks | `pre-commit`, `commit-msg`, `pre-push`, `post-merge` | all four |
| Traceability matrix | fail a push when a criterion names no test | on |
| Language | `python`, `typescript`, `other` | `python` |

Every answer lives in `.sdd/config.env`. Change it any time, no re-install.

## The board you get

Onboarding builds the board on your git host, never copies one: the same fields, views and workflows as the kit's template board, defined in code.

Views are built by API on github.com, Enterprise Cloud and Server 3.20+ (there, delete `View 1` by hand); before 3.20 four steps are printed. Tested live on github.com only; Enterprise Cloud and Server only with a fake `gh`.

<details>
<summary><b>Install by hand</b></summary>

```bash
gh auth refresh -s project
pipx install copier
git switch -c chore/specgate
copier copy --trust gh:murilobellatini/SpecGate .
python3 scripts/setup/onboard.py
```

</details>

<details>
<summary><b>Answer the questions without a prompt</b></summary>

```bash
copier copy --trust gh:murilobellatini/SpecGate . \
  -d project_name="My App" -d repo=my-app -d owner=your-login -d owner_name=You \
  -d language=typescript -d test_cmd="npm test" -d gate_mode=chat \
  -d traceability=true -d hooks=pre-push -d hooks=commit-msg
```

`language` only picks default lint, type and test commands. Change them in `.sdd/config.env`.

</details>

<details>
<summary><b>Update later</b></summary>

```bash
scripts/dev.sh update
```

It works on a branch. Copier merges the new version and keeps your edits. If an edit clashes, a Critical issue is created on the board for your agent, with no AI involved. Files you own are never rewritten: `VERSION`, `CHANGELOG.md`, `specs/PRD.md`, `specs/SPEC.md`. Review the diff and commit it on a branch.

</details>

[Back to the README](../README.md)
