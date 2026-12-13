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

## Steps
1. **Fix your side first** if you can (a baseline, a config key). Do not edit kit files in your repo to make a check pass.
2. **Collect** the command you ran, the message, and what you expected. No secrets, tokens, private names or paths.
3. **Report.** `scripts/dev.sh board report "Short title" --body "What happened. Command. Message. Expected."` It adds the kit version and language, searches SpecGate for the same issue first, and refuses anything that looks like a secret.
3b. **Company repo?** The report goes to the public SpecGate repo, so it runs only with `SDD_DATA_MODE=open` in `.sdd/config.env`. Otherwise give the owner the text and let them decide.
3b. **Company repo?** The report goes to the public SpecGate repo, so it runs only with `SDD_DATA_MODE=open` in `.sdd/config.env`. Otherwise give the owner the text and let them decide.
4. **Security?** Never an issue: use the private advisory the command prints.
5. **Tell the owner** the issue link, and carry on with a workaround.

Write the text with skill `write-short`: one short paragraph, facts first.

## See also
One job per skill: `issue` (cards in this repo), `write-short` (the words), `hooks` (a hook that fails), `decide` (a choice for the owner).
