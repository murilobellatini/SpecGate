---
name: kit-feedback
type: Skill
description: "Tell SpecGate when the kit breaks or could be better: update trouble, a wrong check, a missing rule, an idea. Use when a kit script or check fails in a way that is not your repo's fault, or an update needs help."
---
# kit-feedback: report to SpecGate

The kit is shared. A problem you hit is one others will hit. Report it once, upstream, so it is fixed for everyone.

## When
- `scripts/dev.sh update` fails, or clashes you cannot resolve.
- A kit check refuses something that is right, or passes something wrong.
- A rule, skill or doc is missing, unclear or wrong.

Your own repo's bug or card: skill `issue`. A kit rule you disagree with: still report it, say why.

## Offer it
When you see something in the kit worth improving, ask once per session: "Want me to draft a report for SpecGate? You see it before it goes." A no ends it.

## Steps
1. **Fix your side first** if you can (a baseline, a config key). Do not edit kit files in your repo to make a check pass.
2. **Write** what happened, what was expected and the use case. Leave out names of people, companies and products.
3. **Preview.** `scripts/dev.sh board report "Short title" --body "..." --use-case "..."` removes private info and sends nothing.
4. **Ask.** Show the consumer the exact text, read it for names the tool missed, and ask "Send it?".
5. **Send** only after their yes in this session: the same command with `--approve <code>`. Never add it on your own.
6. **No GitHub sign-in:** same steps; the yes sends it to the web form. Offer `--contact` only if they want a reply. **Company repo:** give the owner the text and let them decide.
7. **Security?** Never an issue: use the private advisory the command prints.
8. **Tell the consumer** the issue link, and carry on with a workaround.

Write the text with skill `write-short`: one short paragraph, facts first.

## See also
One job per skill: `issue` (cards in this repo), `write-short` (the words), `hooks` (a hook that fails), `decide` (a choice for the owner).
