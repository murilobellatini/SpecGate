---
type: PRD
title: PRD v0.35.1 Guide company repos, build the board
description: Company data on a personal github.com account is guided to the company GitHub, and the board is always built, never copied.
issue: 77
spec: SPEC-v0.35.1.md
version: 0.35.1
---
# PRD v0.35.1: Guide company repos, build the board

**Issue:** [#77](https://github.com/murilobellatini/SpecGate/issues/77) (extends #75). **SPEC:** [SPEC-v0.35.1](SPEC-v0.35.1.md). **Concept:** [onboarding-company-server](../decisions/onboarding-company-server.md). **ADR:** 0030 (supersedes [0025](../../docs/adr/0025-template-board-is-a-setting.md)).

**Who benefits:** a first-time user who adds SpecGate to a repo with company data.
**Problem:** v0.35.0 only fences company data in. A company repo on a personal github.com account goes ahead, and the board is still a copy of a template board that someone else owns.
**Goal:** 0 company repos onboarded on a personal github.com account, and 0 boards copied: every board is built by code, the same on every host.
**Non-goals:** moving the repo for the user, creating repos on the company server, setting the column order inside views (the API does not keep it).

## Tasks
- [x] `install.sh`: after the company answer, before copier and `gh auth login`, one public lookup of the owner type; personal account, or an organisation the user says is not the company's, stops with a numbered list of commands, values filled in
- [x] Ask "pushed already?" and the company address; yes adds the step to delete the personal repo
- [x] `onboard.py` run by hand makes the same stop
- [x] Board always built: create, columns, fields, views `Backlog` and `Board` by REST (`users/` or `orgs/`), `View 1` deleted; a failed views call prints four manual steps and goes on
- [x] The built board equals the template board (fields, options, colours, views, workflows), defined in the kit's code, checked against a recorded snapshot
- [x] Remove `--template-board`, `SDD_TEMPLATE_BOARD` and the copy path; a set value is ignored with one note
- [x] ADR 0030, docs (`install.md`), CHANGELOG, VERSION 0.35.1
