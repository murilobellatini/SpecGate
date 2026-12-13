---
type: ADR
title: 0030 The board is built, never copied
description: Onboarding builds the board by API on the repo's host, and guides company data off personal github.com accounts.
---
# 0030 The board is built, never copied

**Status:** Accepted | **Date:** 2026-12-13

## Context
Onboarding copied a template board ([0025](0025-template-board-is-a-setting.md)), and v0.35.0 ([0029](0029-company-repos-keep-data-on-their-host.md)) only fenced company data in: a company repo on a personal github.com account went ahead. Most users of this are on GitHub Enterprise Cloud or Server.

## Decision
Onboarding always builds the board on the repo's host: create, columns, fields, then the views Backlog and Board by the REST views API, and View 1 deleted where GraphQL allows it. Where the API is missing (Server before 3.20) it prints four manual steps. `--template-board` and `SDD_TEMPLATE_BOARD` are removed. Company data on github.com goes on only in an organisation the user confirms; a personal account stops with numbered steps to the company GitHub, found by one public lookup. Rejected: copying for open repos only (two paths, an outside board to read), a company template board (every company must keep one), an escape flag, and moving the repo for the user.

## Consequences
- Every repo gets the same board from the same code, with nothing read from outside its host.
- The column order inside views is not set; on Server 3.20+ View 1 stays until deleted by hand; before 3.20 views are added by hand.
- A personal github.com repo cannot hold company data with SpecGate.
