---
type: Decision note
title: Concept v0.35.1 Guide company repos, build the board
description: Options for onboarding to guide company data to the company GitHub, and to build the board from scratch instead of copying it.
issue: 77
---
# Concept: guide company repos, build the board

v0.35.0 ([#75](https://github.com/murilobellatini/SpecGate/issues/75), [ADR 0029](../../docs/adr/0029-company-repos-keep-data-on-their-host.md)) only restricts what SpecGate does for a company repo, and the board is still a copy of a template ([ADR 0025](../../docs/adr/0025-template-board-is-a-setting.md)). This concept, for issue [#77](https://github.com/murilobellatini/SpecGate/issues/77), makes onboarding point company data to the company GitHub, and always builds the board itself. No code yet.

## Key facts

- **Tested** (2026-12-13, private throwaway board `ZZ-test` #8 on github.com, deleted after): the full board is built by API with no copy. Six Status columns, 9 fields, a `Board` view (board layout, columns by Status, filter `-status:Done`) and a `Backlog` view (table, grouped by Status, sorted by Priority), and the default `View 1` deleted. Read back by GraphQL: all as asked.
- **Tested:** the REST view call needs the login in the path (`/users/LOGIN/projectsV2/N/views`); the numeric user id gave 404. The column order inside a view did not follow the order sent, with REST or with `updateProjectV2View`: it follows field order.
- **Docs only:** the REST views endpoint exists on github.com ([↗](https://docs.github.com/en/rest/projects/views)), Enterprise Cloud ([↗](https://docs.github.com/en/enterprise-cloud@latest/rest/projects/views)) and Enterprise Server 3.20 and newer ([↗](https://docs.github.com/en/enterprise-server@3.20/rest/projects/views)); the 3.19 page does not exist. The GraphQL view mutations (`createProjectV2View`, `updateProjectV2View`, `deleteProjectV2View`) are on github.com ([↗](https://docs.github.com/en/graphql/reference/projects)) but not in the Enterprise Server docs up to 3.22 ([↗](https://docs.github.com/en/enterprise-server@3.22/graphql/reference/projects)). Project create, fields and copy exist on every version.
- **Docs only:** `*.ghe.com` is Enterprise Cloud with data residency ([↗](https://docs.github.com/en/enterprise-cloud@latest/admin/data-residency/about-github-enterprise-cloud-with-data-residency)). A company on plain Enterprise Cloud uses github.com itself, so github.com is not wrong by itself; a personal account is.

## Part 1: guide to the company GitHub

**Option A, guide then stop (recommended).** When the user says company data and the repo sits on github.com under a personal account, onboarding stops before any call and prints three steps: create the repo in your company organisation or server, `git remote set-url origin <company url>` ([↗](https://docs.github.com/en/get-started/git-basics/managing-remote-repositories)), `gh auth login --hostname <host>` ([↗](https://cli.github.com/manual/gh_auth_login)), then run again. An organisation owner gets one question: "Is ORG your company's GitHub? [y/N]". Effort small, risk low. Stop rule: users who must keep a personal repo complain; then add `--data company --here`.

**Option B, warn and go on.** Same text, then continue in company mode. Effort tiny, but company data still lands on a personal account.

**Option C, move it for them.** Onboarding creates the company repo and switches the remote. Most help, but it writes to a company server on a guess; rejected.

## Part 2: build the board, never copy

**Option 1, always build (recommended).** `gh project create`, then columns and fields as today, then the two views by REST, then delete `View 1`. Same code for open and company repos; no public board is read. On a server older than 3.20 there is no view API: print the two-step fallback (add view `Board`, layout Board; rename `View 1` to `Backlog`). Effort medium (one new small file, `onboard.py` loses the copy path), risk low.

**Option 2, keep copy for open, build for company.** Today's split. Two code paths, and the public board stays a moving dependency.

**Option 3, copy only a company template.** Keep `--template-board` for a board the company owns. Simple on old servers, but every company must make and maintain one.

## Recommendation

A and 1. Company data ends up on the company GitHub, not only fenced in, and every repo gets the same board from the same code, tested, with no outside board to read. `--template-board` and `SDD_TEMPLATE_BOARD` go (ADR 0025 superseded), unless you want them kept as an opt-in.

**What we give up:** the column order inside views (the API does not honour it; one drag in the UI), view widths and any polish on the public board that code cannot set; full views on servers before 3.20 (manual fallback); personal github.com repos for company data, unless an escape flag is added.

## Test plan

- Unit, with fakes: personal owner plus company answer stops with the three steps and no `gh` call; org owner asks once; a no keeps the stop.
- Unit, with fakes: the board builder sends create, columns, fields, two views, delete `View 1`, in that order, to the repo's host; on 404 from the views endpoint it prints the fallback and still passes.
- Live, once, by hand: onboard a scratch repo on github.com with a `ZZ-test` board, read the board back, delete it by number (as done for this note).
- Not testable here: Enterprise Cloud and Server. Ask one company user to run `onboard.py` on 3.20 or newer and on an older server, and send the printed log.

## Open questions

1. Is a personal github.com repo ever fine for company data (Option A stops it), or do we need an escape flag?
2. Drop `--template-board` fully, or keep it as an opt-in for companies with their own template?
3. Which is the oldest Enterprise Server we promise views on: 3.20, or do older ones with the manual fallback count as supported?
