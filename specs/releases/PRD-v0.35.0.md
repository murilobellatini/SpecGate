---
type: PRD
title: PRD v0.35.0 Safe onboarding for company repos
description: Onboarding asks where code and data may go, shows it, and gets a yes before it creates or sends anything.
issue: 75
spec: SPEC-v0.35.0.md
version: 0.35.0
---
# PRD v0.35.0: Safe onboarding for company repos

**Issue:** #75. **SPEC:** [SPEC-v0.35.0](SPEC-v0.35.0.md). **ADR:** [0029](../../docs/adr/0029-company-repos-keep-data-on-their-host.md).

**Who benefits:** a first-time user who adds SpecGate to a repo at work.
**Problem:** onboarding copied the public kit board, kit feedback went to the public SpecGate repo, and every `gh` call without a host went to github.com, even when the repo lives on a company server. Nobody was asked first.
**Goal:** 0 calls to github.com from onboarding of a repo on a company server, and 0 boards created or data sent before a clear yes.
**Non-goals:** checking a company's policy for them, scanning the code, changing repo visibility or settings.

## Tasks
- [x] Detect the host from the `origin` remote: github.com, `*.ghe.com` (Enterprise Cloud) or a self-hosted server
- [x] Ask "company or confidential?" (safe default yes), show what goes where, get a clear yes; no terminal needs `--data` and `--yes`
- [x] Company mode: no public board copy, no kit feedback, every `gh` call goes to the repo's host
- [x] `install.sh` asks the same before it signs in or copies
- [x] Docs say what leaves the machine and what needs company approval
