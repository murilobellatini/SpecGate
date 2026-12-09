---
type: PRD
title: PRD v0.31.0 Run every gate without GitHub Actions
description: A copier option turns the workflows off; hooks and dev.sh run the gates, queue and release on this machine.
issue: 58
spec: SPEC-v0.31.0.md
version: 0.31.0
---
# PRD v0.31.0: Run every gate without GitHub Actions

**Issue:** #58. **SPEC:** [SPEC-v0.31.0](SPEC-v0.31.0.md).

**Problem:** Actions minutes are paid (about 2000 a month) and only matter when a team shares a repo. A solo owner pays for checks that already ran on their machine.
**Goal:** a `github_actions` option, on by default. Off: no workflow files are copied, the pre-push hook runs the pull request checks, the merge queue merges without waiting for checks, and tags and releases are made locally. `gh` stays in use.
