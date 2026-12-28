---
type: Guide
title: Enforced by code
description: Every rule and the check behind it.
---
![enforced](assets/banners/enforced.svg)

A rule nothing enforces is a wish. Each rule has a check. Your yes is [not a lock](gate-modes.md).

| Rule | Check | Where it runs |
|---|---|---|
| Branch names: `feat/`, `fix/`, `docs/`, `ci/`, `chore/`, `refactor/`, `test/`, `perf/` | `check_semver.py` | pre-push, CI |
| SemVer: `feat` bumps minor, `fix` and `perf` bump patch, `!` bumps major | `check_semver.py` | pre-push, CI |
| Commit and PR titles: `type(scope): plain words`, 60 characters at most | `check_commit_msg.py` | commit-msg hook, CI |
| A card moves only with its fields filled | `fields.py` | `board move` |
| PRD, SPEC and `feat` ADR exist, even if approval is skipped | `check_spec_pair.py`, `releases.py` | pre-push, CI |
| Green code skips tests; kit edits need a reason | `green_cache.py`, `check_kit_files.py` | pre-push, CI |
| Finished and obsolete branches go | `board clean` | pre-push, CI |
| Every release has a PR, merged after your yes | pre-push, CI, ruleset, `merge_queue.py` | pre-push, CI, GitHub |
| No direct push to `main`, squash only, `ci` must pass | pre-push hook, branch ruleset | local, GitHub |
| Version, changelog and tag agree | `releases.py` | pre-push, CI |
| Every criterion names a test | `trace_report.py` | pre-push, CI |
| No secrets committed | gitleaks | pre-commit, CI |
| Your writing style: lead, short, no sub-bullets | `check_writing.py` | PR text, release notes, issues, comments |
| Every commit names an issue whose card is In Development | `gates.py track` | pre-push |
| Every card move leaves a linked comment; secrets stay out of issues | `transition.py`, `gates.py track`, `check_writing.py` | pre-push |
| Every version mention matches `VERSION` | `check_versions.py` (`version --fix`) | pre-push, CI |
| Kit updates come on a branch; a clash opens a Critical issue | `update_kit.py`, pre-push | `dev.sh update` |
| Onboard and update check post-merge; a failure opens an issue | `check_post_merge.py` | `dev.sh postmerge` |
| Cards list files; agents planned by them | `require_worktree.py` | Claude Code hook |
| Python: data classes, no `dict[str, Any]`, tuple constants | `check_shapes.py` and its baseline | pre-push, CI |
| No copies, no dead code, no huge files (any language) | `check_dry.py` and its baselines | pre-push, CI |
| Logic changes ship a sequence diagram | `check_sequence.py` | pre-push, CI |
| An Estimate before building, an Actual before Acceptance, a ratio per card | `effort.py`, `board move` | every move |
| Help, paths, skill counts and checks agree with the code | `check_consistency.py` | pre-push, CI |
| ADRs are numbered, have a status and are indexed | `check_adr.py` | pre-push, CI |
| New issues cite the related ADRs, PRDs and SPECs, or say none | `new_issue.py`, `context.py` | every new issue |
| The name is written SpecGate in prose | `scripts/check_brand.py` (SpecGate repo only) | pre-push, CI |
| Every markdown file starts with [OKF ↗](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md) front matter | `check_okf.py` | pre-push, CI |
| A mock keeps the template's page | `check_mock.py` | pre-push, CI |
| Every link that leaves the project ends with ↗ | `check_external.py` | pre-push, CI |
| A skipped step shows as a `Skipped` pill, a label and a comment; `board skipped` counts them | `flag_skipped.py` | pre-push, CI |
| Docs stay small and in your style: line caps and a lead paragraph | `check_docs.py` | pre-push, CI |
| No duplicate issues: search open and closed, then reopen, extend or explain | `new_issue.py` (`board new`) | every new issue |

[Back to the README](../README.md)
