---
name: mock
type: Skill
description: "Show the result before any code: sample output, screenshots or a clickable HTML mock of the user journey, iterated in rounds. Use for every new UI, report, mail or hard feature, before building."
---
# mock: pictures first, code second

Challenge the idea with a mock. It is cheap to change and fast to decide. Nothing is built before the owner says go.

**Without the kit:** use the `template.html` next to this file, open it with `#test` yourself, show the mock in chat and skip the checks and SPEC. There is no `build-spec` skill: build directly after the go.

## Steps
0. **Overview first.** The first screen of a clickable mock is one picture of the idea, not the app: title, one line, three boxes consumer → new thing → result, 2 or 3 moments of use, a legend (green new, grey exists). At most 90 words. Copy the `overview` example in the template and change only its words. `check_mock.py` enforces it.
1. **Guess, do not interrogate.** Draft a first mock from the request. One round is about a minute of thinking. Write one line first: who uses it and why.
2. **Show it on real screens.** For a UI, take real screenshots of the current app and overlay only the new items in HTML. For a CLI, mock the grouped help screen first (skill `cli-design`). For an agent, show real sample output or a sample report. Use 3 or 4 frames side by side, each with a one-line caption.
3. **Complex flow?** (several steps, interaction, animation) Build a clickable mock from the template, always: copy `.claude/skills/mock/template.html` to `docs/mocks/<topic>/<name>.html` and change only the data block (`j-data`, start with `overview`) and the `<title>`. Never rewrite the page engine. Each step has `journey`, `label`, `tip`, `new` (the screen with one `data-tap` target) and, to compare, `today` and `todayTip`. The page has an intro (why, approach, journeys), a step map, Today against New, and an end step (Yes, Partly, Not yet, a comment, share). Screens are real screenshots as images in the data, or small HTML.
4. **Check it yourself.** Open `<mock>.html#test` in a browser: the title says `TEST OK` or lists what overflows. Then look at a rendered image of each step: fix overlap, cut-off and wrapped text before sending. `scripts/dev.sh check` fails a mock whose engine is not the template's (`check_mock.py`).
4b. **Design review, before the owner.** Gate first: the mock looks like the real app, and each existing user journey is marked covered, changed, untouched or conflict. Then a strong model reviews it in the style of Steve Jobs (fewest words, one obvious action; a style reference, not an endorsement) and checks the design rules below. Up to 3 rounds, the owner may set the number. Its advice is never approval.
5. **Iterate.** Each reply is one new round in a new file (`mock2`, `mock3`). Say in three bullets what changed. Keep what the owner liked.
6. **Decide.** On "go" or "you decide", pick one and hand over to the `build-spec` skill, with the approved mock path in the brief.

## Design rules
- Readable at a glance: no button label on two lines.
- Group related controls; one place for switches and numbers per row.
- Least text: a screen is understood by sight. A fix that only adds words is not a fix.
- Reuse and extend: one component for one kind of thing, configured. No second interface.
- Mind relative paths so images load from the mock folder.

## Output
Put it in the SPEC, section Mock; only big files (PNG, the clickable HTML) go to `docs/mocks/<topic>/`. Every HTML there follows the template. Never build or deploy before the go.

## See also
One job per skill: `spec` (where the mock lives), `cli-design` (a CLI help screen), `decide` (a choice).
