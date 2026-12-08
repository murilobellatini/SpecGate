---
type: PRD
title: specgate product requirements
description: Why specgate exists, who it is for and what done looks like.
---
# specgate product requirements

specgate makes any GitHub repo spec-driven in one command: a board, agent rules, gates and releases, all checked by code.

**Problem:** AI agents build fast and skip the spec, the approval and the paper trail.
**Users:** an owner who directs AI agents on one or more repos.
**Goal:** the owner says yes at three gates, and nothing ships without the trail.

**Done when:**
- One command installs the kit into a repo and creates its board.
- Every rule has a check that fails the hook and CI.
- Skipped steps are visible and countable.
- `copier update` brings new versions and keeps edits.

**Out of scope:** writing the spec for you (Spec Kit and OpenSpec do that), hosting, paid services.
