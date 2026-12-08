<div align="center">

![SpecGate](docs/assets/banners/hero.svg?v=0.15.0)

[![CI](https://img.shields.io/github/actions/workflow/status/murilobellatini/SpecGate/test.yml?label=CI&logo=githubactions&logoColor=white)](https://github.com/murilobellatini/SpecGate/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/murilobellatini/SpecGate?sort=semver&logo=github&cacheSeconds=300)](https://github.com/murilobellatini/SpecGate/releases)
[![License](https://img.shields.io/github/license/murilobellatini/SpecGate)](LICENSE)
[![Copier](https://img.shields.io/badge/template-Copier-blue)](https://copier.readthedocs.io)
[![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Copilot%20%C2%B7%20Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini-informational)](template/AGENTS.md.jinja)

**Spec-driven development for any GitHub repo.**
A project board, agent rules, gates and releases, installed in one command.
The agent does the work. You say yes.

[Install](#install) · [How it works](docs/how-it-works.md) · [Gate modes](docs/gate-modes.md) · [FAQ](docs/faq.md)

</div>

---

## What sets it apart

![What each tool covers: SpecGate covers spec writing, board, gates, approval, releases and updates](docs/assets/diagrams/compare.svg)

Other tools help you write the spec. SpecGate keeps the agent inside it, and proves it with code. [The details](docs/compare.md)

## Why SpecGate

AI coding agents are fast and sure of themselves. Without a process they build the wrong thing quickly, skip the spec, and close their own tickets. SpecGate puts a small, strict process around them, and checks it with code, not with promises.

- **No spec, no code.** Every ask becomes an issue and a PRD plus SPEC pair, reviewed in a draft PR first.
- **Three gates, decided by you.** Idea, spec, done. A build without a recorded yes fails in the git hook and in CI.
- **Every rule has a check.** A rule that nothing enforces is only a wish, so the constitution lists the check next to each rule.
- **Works with your tool.** One `AGENTS.md` that Claude Code, Copilot, Cursor, Codex and Gemini all read.
- **Updatable.** Built on [Copier ↗](https://copier.readthedocs.io): `copier update` brings new versions and keeps your edits.

It started as the working method of a real project, and was then scrubbed into a template that is tested on every change.

## How it works

![lifecycle](docs/assets/diagrams/lifecycle.svg)

Ask, specify, approve, build, accept. You say yes at three gates and code checks each one. [See the full flow](docs/how-it-works.md)

## Install

Inside the repo you want to make spec-driven:

```bash
curl -fsSL https://raw.githubusercontent.com/murilobellatini/SpecGate/main/install.sh | bash
```

It installs what is missing, copies the template, creates the board and installs the hooks. It never uses `sudo`. Then tell your AI tool:

> Read AGENTS.md and open my first issue.

## Read more

| Page | What you get |
|---|---|
| [Install](docs/install.md) | By hand, without prompts, updates, what onboarding asks |
| [How it works](docs/how-it-works.md) | The flow, a sequence diagram, what the agent may never do |
| [Gate modes](docs/gate-modes.md) | `chat`, `manual` or `off`: who moves the cards |
| [Enforced by code](docs/enforced-by-code.md) | Every rule and the check behind it |
| [Traceability](docs/traceability.md) | Criterion, test and release in one matrix |
| [One command](docs/cli.md) | The grouped CLI |
| [What is inside](docs/inside.md) | Files you get |
| [Kit and your repo](docs/kit-and-your-repo.md) | What SpecGate ships, what you own, what you can restyle |
| [Other tools](docs/compare.md) | How it differs from Spec Kit and OpenSpec |
| [FAQ](docs/faq.md) | Honest limits |

## Contribute

The template tests itself: CI generates a sample project for each language and gate mode and runs its checks. Read [CONTRIBUTING.md](CONTRIBUTING.md), open an issue, or send a pull request with a Conventional Commit title.

## License

[Apache-2.0](LICENSE).
