---
type: Guide
title: Honest limits and FAQ
description: What SpecGate proves and what it does not.
---
![faq](assets/banners/faq.svg)

Short answers on what SpecGate proves and what it does not.

<details>
<summary><b>Can the agent fake my approval?</b></summary>

In `chat` mode the approval is a recorded quote, not a lock. GitHub cannot prove who typed it. The comment is visible, tied to the spec hash, and refused if the quote is empty or one word. For a hard lock use `manual` mode with a separate agent login, or require a review on `main`.

</details>

<details>
<summary><b>Does it work for other languages?</b></summary>

Yes. Choose `other` and set your own lint, type and test commands in `.sdd/config.env`. The docstring and nesting checks apply to Python only.

</details>

<details>
<summary><b>Will it break my AGENTS.md or CONSTITUTION.md?</b></summary>

Copier asks what to do for each file that exists. Install on a branch, keep your rules, merge the gates section in, and review the diff.

</details>

<details>
<summary><b>What does it cost to run?</b></summary>

One CI job per pull request. Tests never call a paid API. The board and merge queue use the GitHub API only.

</details>

<details>
<summary><b>GitHub says "API rate limit exceeded", or "unknown owner type". What now?</b></summary>

Both can mean the same thing: gh words a limit as "unknown owner type" at times. GitHub allows 5,000 GraphQL points an hour per user, shared by every tool and agent you run. Board commands (`board move`, `board sync`, `onboard`) read the whole board, so a busy hour can use it up. Wait for the reset and try again. `scripts/dev.sh board limits` shows what is left and when it resets. Fewer parallel agents and fewer `board sync` runs keep you under it.

</details>

<details>
<summary><b>The board setup failed. What now?</b></summary>

`onboard.py` sets the six columns through GitHub's GraphQL API. If that changes, create the columns by hand (Backlog, Specification, Spec Review, In Development, Acceptance, Done) and run the script again for fields and labels.

</details>

[Back to the README](../README.md)
