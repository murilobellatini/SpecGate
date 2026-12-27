---
type: Guide
title: How it works
description: The flow from ask to done, with a sequence diagram.
---
![how](assets/banners/how.svg)

Every ask becomes a card that moves through six columns. You say yes at three gates, and every yes is recorded. It is [not a lock](gate-modes.md).

The loop shows who acts at each step, you or the AI, and where the three gates sit.

![delivery loop](assets/diagrams/delivery-loop.svg)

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
2. **Specify.** The agent drafts a PRD and a SPEC. Each acceptance criterion names its test. You review the draft PR.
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

[Back to the README](../README.md)

Sub-agents: [plan by files, one worktree each](agents.md).
