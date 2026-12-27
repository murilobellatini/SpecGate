---
name: release-overview
type: Skill
description: One short table of the coming release with a status emoji, issue and mock links. Use when the owner says "release overview" or asks what is in the next release or where it stands.
---
# release-overview: one table

Answer with the table only, plus one line for what comes later and one line if something waits on the owner.

## Facts first, never from memory
- Board status (`gh project item-list`).
- Commits since the last tag (`git log $(git describe --tags --abbrev=0)..origin/main`).
- The live version, read from where the app runs (health page or release), and `VERSION`.

## Table
Title: `Release <version>: <state in plain words>`.

| | What changes for you | Issue | Mock |
|---|---|---|---|

- First column is the status emoji only.
- One plain line per change, as the user notices it.
- Real links; `-` when there is no mock.

## States
| Emoji | Means |
|---|---|
| 📝 | planned |
| 🎨 | mock |
| 🔨 | building |
| 🧪 | built, not live |
| ✅ | live |
| ✋ | waiting on you |
| ⛔ | blocked |

Under the table, one line naming only the emojis used.

## See also
One job per skill: `board` (the cards), `close` (release it).
