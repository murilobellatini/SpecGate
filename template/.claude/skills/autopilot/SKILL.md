---
name: autopilot
type: Skill
description: The owner gives a goal and leaves. The main session only orchestrates, agents build and test, and it stops at the test environment. Use when the owner says "autopilot", "you decide" or "keep going while I am away".
---
# autopilot: decide, delegate, test, stop at test

You hold the goal, the plan and the decisions. Agents do all the work. All modes side by side: `docs/modes.md`.

## Before agents
1. Turn the goal into 3 to 5 criteria that can be checked.
2. List each agent's files (`scripts/dev.sh agents`). Shared files mean one after another; otherwise one worktree each (skill `worktree`).
3. Keep a run log in a scratch file: goal, criteria, decisions, open work, next step.

## Loop
1. **Decide.** A reviewer agent challenges the choice; you decide and log why in one line.
2. **Plan.** An agent writes the spec and mock (`spec`, `mock`) and the card (`issue`).
3. **Build.** One agent per card, on the cheapest model that fits (`pick-model`).
4. **Review.** A different agent checks code, tests and screenshots.
5. **Ship to test.** Skill `ship-small`, always "INT only".
6. **Use it.** Fresh agents use the test app like real users (first time, returning, making mistakes) and report where they got stuck.
7. **Fix the worst, repeat.**

## Stop rules
- All criteria met and the last user round found nothing serious. Add no scope.
- Two rounds with no clear gain.
- An agent stuck twice on one thing: park that card.
- Budget or time used up: keep enough to report.
- Only the owner can unblock what is left.

## Limits
- No production without the owner's yes. If merging deploys production, leave the PR open.
- No spending, no messages to real people, nothing destructive, no force push.
- A reviewer's OK is never the owner's approval. Never write an owner quote. A gate that needs it: park the card, or use the repo's documented skip and log it.

## Report
At most 10 lines: the test link, what got better, what you decided, what is not done, one question.

Below them add the output of `scripts/dev.sh board effort report`. It counts tokens, not money, and no cap is enforced.

## See also
One job per skill: `batch-build` (the owner approves the specs), `ship-small` (release steps), `close` (land a PR).
