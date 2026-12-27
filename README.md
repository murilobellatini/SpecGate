<div align="center">

![SpecGate](docs/assets/banners/hero.svg?v=0.42.0)

[![CI](https://img.shields.io/github/actions/workflow/status/murilobellatini/SpecGate/test.yml?label=CI&logo=githubactions&logoColor=white)](https://github.com/murilobellatini/SpecGate/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/murilobellatini/SpecGate?sort=semver&logo=github&cacheSeconds=300)](https://github.com/murilobellatini/SpecGate/releases)
[![License](https://img.shields.io/github/license/murilobellatini/SpecGate)](LICENSE)
[![Copier](https://img.shields.io/badge/template-Copier-blue)](https://copier.readthedocs.io)
[![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Copilot%20%C2%B7%20Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini-informational)](template/AGENTS.md.jinja)

**Spec-driven development for any GitHub repo.**
A project board, agent rules, gates and releases, installed in one command.
The agent does the work. You say yes.

[Try the skills](#try-the-skills) · [Add the gates](#add-the-gates) · [How it works](docs/how-it-works.md) · [Gate modes](docs/gate-modes.md) · [FAQ](docs/faq.md)

</div>

---

## What sets it apart

![What each tool covers: SpecGate covers spec writing, board, gates, approval, releases and updates](docs/assets/diagrams/compare.svg)

Others help write the spec. SpecGate keeps the agent inside it. [The details](docs/compare.md)

## Why SpecGate

Without a process, AI agents build the wrong thing and close their own tickets.

- **No spec, no code.** Every ask becomes an issue and a PRD plus SPEC pair, reviewed before any build.
- **Three gates, decided by you.** Idea, spec, done. By default your agent asks before it builds or ships, and every yes is recorded.
- **Nothing hidden.** Work starts only on a card in In Development. A skipped step is flagged, so you can step in.
- **Every rule has a check.** The constitution lists the check next to each rule.
- **Works with your tool.** One `AGENTS.md` for Claude Code, Copilot, Cursor, Codex and Gemini.
- **Updatable.** `copier update` brings new versions and keeps your edits. A clash opens a Critical issue.

## Built on GitHub

<details>
<summary><b>What it uses on GitHub</b></summary>

| GitHub | What SpecGate does with it |
|---|---|
| Issues | One per ask, with a comment on every move |
| Projects | The board, from Backlog to Done |
| Pull requests | A draft opens on first push; nothing merges without one |
| Actions | One `ci` job runs tests and gates, then tags and syncs the board |
| Rulesets | `main` accepts squash merges of green PRs only |
| Releases | Notes built from the changelog, with every issue and PR |
| Security | Private reports, never public issues |

</details>

[See every rule](docs/enforced-by-code.md)

## How it works

It gives your AI tools the rules and checks their work.

![Architecture](docs/assets/diagrams/architecture.svg)

Every change takes six steps. You decide at three gates; the AI does the rest. Tests prove each step. [See the full flow](docs/how-it-works.md)

![Delivery loop](docs/assets/diagrams/delivery-loop.svg)

## Try the skills

First see it work, offline: [the two-minute demo](docs/demo/README.md).

In Claude Code, five skills as a plugin: `spec`, `mock`, `decide`, `bold-review`, `ai-manifest`. No board and no gates.

```text
/plugin install specgate-skills --marketplace murilobellatini/SpecGate
```

## Add the gates

Copy this into your AI coding tool, inside the repo:

```text
Make this repo spec-driven with SpecGate: ask me if the repo is company or confidential, then run `curl -fsSL https://raw.githubusercontent.com/murilobellatini/SpecGate/main/install.sh | bash -s -- --data company --yes` (`--data open` if not), then read AGENTS.md and open my first issue.
```

To update later, copy this:

```text
Update SpecGate here: run `scripts/dev.sh update`, fix any conflicts it lists, and tell me what is new.
```

No AI? Run the `curl` command without flags; it asks first ([what leaves](docs/install.md#what-leaves-your-machine)). No `sudo`.

## Read more

| Page | What you get |
|---|---|
| [Install](docs/install.md) | By hand, updates, onboarding |
| [How it works](docs/how-it-works.md) | The flow and what the agent may never do |
| [Gate modes](docs/gate-modes.md) | `chat`, `manual` or `off`: who moves the cards |
| [Enforced by code](docs/enforced-by-code.md) | Every rule and the check behind it |
| [Traceability](docs/traceability.md) | Criterion, test, release |
| [One command](docs/cli.md) | The grouped CLI |
| [What is inside](docs/inside.md) | Files you get |
| [Kit and your repo](docs/kit-and-your-repo.md) | What it ships, what you own |
| [Brand look](docs/brand-look.md) | Icon and colours |
| [Other tools](docs/compare.md) | How it differs from Spec Kit and OpenSpec |
| [FAQ](docs/faq.md) | Honest limits |

## Contribute

CI builds a sample project for each language and gate mode. Read [CONTRIBUTING.md](CONTRIBUTING.md), [report a problem](docs/user-reports.md), or send a PR.

## License

[Apache-2.0](LICENSE).
