---
type: Guide
title: Gate modes
description: "Who moves the cards: chat, manual or off."
---
![modes](assets/banners/modes.svg)

You choose who moves the cards at the three gates. Set `gate_mode` at onboarding and change it any time in `.sdd/config.env`.

| Mode | Who moves the cards | The check |
|---|---|---|
| `chat` (default) | The agent, after you say yes in chat. It records your own words and a hash of the spec. | The hook and CI look for a matching approval comment. An edited spec needs a new yes. |
| `manual` | Only you. The agent is told to wait. | The card must be in In Development. Optionally, the last mover must not be a listed agent login. |
| `off` | Nobody is checked. | None. |

**Merging.** With `chat` or `manual`, a ready PR moves its card to Acceptance and waits. Your yes moves it to Done, and the queue merges the PR. With `off`, a green ready PR merges by itself.

By default your agent asks before it builds or ships, and every yes is recorded. It is not a lock: a `Skipped:` line passes the check, and nobody checks who wrote the approval comment.

## Hard lock (optional)

A hard lock needs a separate agent account, so GitHub can tell you from your agent.

1. Create a bot account, give it write access (not admin), and sign the agent in as the bot.
2. Add a ruleset on `main`: require a pull request with 1 approval, dismiss stale approvals on new commits.
3. Leave the bypass list empty.

The bot's pull requests then merge only after your review. It locks what reaches `main`, not what the agent does on its branch. Private repos may need a paid GitHub plan for rulesets (not verified).

See the [FAQ](faq.md).

[Back to the README](../README.md)
