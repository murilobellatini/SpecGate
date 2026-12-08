---
name: cli-design
type: Skill
description: "Write a command line tool that humans can digest: one entry point, commands grouped by job, a help screen you can scan, plain output. Use when adding or reshaping a CLI, a dev.sh, a Makefile or any set of commands."
---
# cli-design

A CLI is read before it is used. Make the help screen a map. Reference: `scripts/dev.sh` (run it with no arguments).

## Shape
- **One entry point.** `tool <group> <verb> [args]`, or `tool <verb>` for the few common ones. Never ten scripts a newcomer must find.
- **Group by job, not by file.** Four to seven groups: Setup, Quality, Specs and docs, Board, and so on. Each group has a plain title.
- **One row per command.** Command and arguments on the left, one line of what it does on the right. At most 80 characters. Start with a verb.
- **Same verbs everywhere.** `check`, `test`, `new`, `move`, `sync`, `clean`. A verb means the same in every group.
- **The common path first.** The command used daily is the first row of its group.

## Help screen
1. Title line: the tool and the one thing it does.
2. Groups with rows, in the order a person works.
3. Last line: where the details are (`docs/cli.md`).
4. No arguments shows the help, and exit code 2 on a wrong command.

## Behaviour
- **Quiet on success.** One line per step: `ok`, `warn`, `failed`. Colour is a bonus; it must read without it.
- **Say what to do next.** An error names the cause and the exact command that fixes it.
- **Safe by default.** `--dry-run` for anything that deletes or sends. Ask before the irreversible.
- **Same flags everywhere.** `--help`, `--dry-run`, `--fix`, `--root`.
- **Exit codes.** 0 fine, 1 a check failed, 2 wrong use.

## Do
1. Mock the help screen first (skill `mock`): paste it as sample output and let the owner react.
2. Write the dispatcher with one `row` per command, so the help is built from the same list that runs.
3. Add a test that every command appears in the help (`check_consistency.py` does this for `dev.sh`).
4. Document in `docs/cli.md`, grouped like the help.

## Do not
Hide commands the help does not list, mix two groupings, or print walls of text on success.

## See also
One job per skill: `mock` (mock the help first), `tidy-up` (folders), `write-short` (help text).
