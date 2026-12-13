---
type: ADR
title: 0029 Company repos keep data on their host
description: Onboarding asks if a repo is a company one and, by default, keeps every call on the repo's own host.
---
# 0029 Company repos keep data on their host

**Status:** Accepted | **Date:** 2026-12-13

## Context
Onboarding copied the public kit board, kit feedback went to the public SpecGate repo, and `gh` calls without a host went to github.com. A user at work could break a company rule without knowing it.

## Decision
Before onboarding creates or sends anything, it reads the host of `origin`, asks whether the repo is a company or confidential one, shows what goes where, and needs a clear yes. A self-hosted server or `*.ghe.com` is always company. The answer is saved as `SDD_DATA_MODE` and `SDD_GH_HOST`; every script then sends `gh` calls to that host. Company mode, and no answer yet, copy no public board and send no kit feedback. With no terminal, `--data` and `--yes` are required. Rejected: detecting company rules from the API, because a plan or a policy cannot be read reliably and a wrong guess is worse than a question.

## Consequences
- A company repo sends nothing to github.com except downloads of the kit, and the user is told so.
- Repos that never answered cannot send kit feedback until they set `SDD_DATA_MODE=open`.
- An AI agent cannot onboard without the owner's yes passed as flags.
