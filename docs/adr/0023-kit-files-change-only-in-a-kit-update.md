---
type: ADR
title: 0023 Kit files change only in a kit update
description: A commit may edit a kit file only inside a kit update, or with a stated reason.
---
# 0023 Kit files change only in a kit update

**Status:** Accepted | **Date:** 2026-12-08

## Context
FitGo's update from 0.25.0 to 0.26.0 clashed in three kit files, because a feature PR had changed them too. Nobody saw the edit, and the kit never learned why.

## Decision
The kit ships `.sdd/kit-files.txt`, the list of files it owns, written by `make_kit_manifest.py` and checked for staleness in CI. `check_kit_files.py` runs in pre-push and CI. A `chore(kit)` commit may hold only kit files. Any other commit that touches a kit file needs a `Kit-edit: <reason>` line, and the message points to `board report` so the kit hears about it. Rejected: blocking every edit, because a repo may need a local change, and a silent warning, because nobody reads it.

## Consequences
- Kit updates land alone and clash less.
- Every local edit of the kit has a reason that can be reported upstream.
