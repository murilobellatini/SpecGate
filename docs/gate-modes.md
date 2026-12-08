---
type: Guide
title: Gate modes
description: "Who moves the cards: chat, manual or off."
---
![modes](assets/banners/modes.svg)

You choose who moves the cards at the three gates. Set `gate_mode` at onboarding and change it any time in `.sdd/config.env`.

| Mode | Who moves the cards | The check |
|---|---|---|
| `chat` (default) | The agent, after you say yes in chat. It records your own words and a hash of the spec. | A build needs a matching approval comment. An edited spec needs a new yes. |
| `manual` | Only you. The agent is told to wait. | The card must be in In Development. Optionally, the last mover must not be a listed agent login. |
| `off` | Nobody is checked. | None. |

**Merging.** With `chat` or `manual`, a ready PR moves its card to Acceptance and waits. Your yes moves it to Done, and the queue merges the PR. With `off`, a green ready PR merges by itself.

In `chat` mode the approval is a recorded quote, not a lock. For a hard lock use `manual` with a separate agent login. See the [FAQ](faq.md).

[Back to the README](../README.md)
