---
name: tidy-up
type: Skill
description: "Tidy a repo so it reads well at a glance for architects, humans and AI: group code and docs into clear layers, small files, short indexes, no behaviour change. Use from time to time, or when folders feel flat, files are long, or a newcomer cannot find things."
---
# tidy-up

Goal: a professional first impression. Someone opens the repo and understands its shape in a minute, and an AI finds the right file from names and one-line headers. Pair it with `visual-docs` (docs, banners, diagrams).

## What good looks like
- **Layers, not a pile.** Top folders say what a thing is for: entry points, core logic, adapters (GitHub, disk, network), checks, setup, docs. Dependencies point one way, from entry points down to the core.
- **Small files.** One job each, about 300 lines at most, functions under 70 lines. Split a long file by job, not by size.
- **Names that tell.** No `utils`, `misc`, `helpers`, `new`, `old`.
- **An index per folder.** A short `README.md` with one line per file, so a reader scans instead of opening.
- **One map on top.** The root README shows the folder tree in ten lines and links the indexes.
- **Docs:** skill `visual-docs` owns how docs look and how big they are. This skill owns code and folders.

## How, in order
1. **Look first.** `tree -L 2`, `scripts/dev.sh headers`, the longest files (`wc -l`). Write the current and the target shape in five lines each.
2. **Plan the moves.** A table: file, now, next. Group by job. Move only what makes scanning easier; no renames for taste.
3. **Move, never rewrite.** `git mv`, fix imports, run the tests. Then split long files by job. No behaviour change: if a test must change, stop and ask.
4. **Write the indexes.** One line per file in each folder README, and the tree in the root README.
5. **Check.** `scripts/dev.sh check`, `test`, `docs`, `headers`. Search docs, workflows and hooks for old paths.
6. **Ship small.** One PR per layer or folder, titled `refactor(<area>): group <what>`. Say what moved and why.

## Do not
- Mix a tidy-up with a feature or a fix.
- Move generated files by hand (banners, the traceability matrix): change the generator.
- Leave an empty folder, a dead file or a stale link.

## Repeat
Run it every few releases, or when the docs and code baselines keep growing.

## See also
One job per skill: `visual-docs` (docs size and look), `cli-design` (command lines), `build-spec` (a refactor PR).
