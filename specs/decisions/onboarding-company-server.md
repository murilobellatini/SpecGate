---
type: Decision note
title: Concept v0.35.1 Guide company repos, build the board
description: Onboarding guides company data to the company GitHub, and builds the board from scratch instead of copying it.
issue: 77
---
# Concept: guide company repos, build the board

v0.35.0 ([#75](https://github.com/murilobellatini/SpecGate/issues/75), [ADR 0029](../../docs/adr/0029-company-repos-keep-data-on-their-host.md)) only restricts what SpecGate does for a company repo, and the board is still a copy of a template ([ADR 0025](../../docs/adr/0025-template-board-is-a-setting.md)). This concept, for issue [#77](https://github.com/murilobellatini/SpecGate/issues/77), points company data to the company GitHub and always builds the board itself. Decided by the owner on 2026-12-13: options A and 1, no escape flag, `--template-board` and `SDD_TEMPLATE_BOARD` dropped fully, views by API on Enterprise Server 3.20 and newer, a manual fallback below.

## Key facts

- **Tested** (2026-12-13, private throwaway board `ZZ-test` #8 under the owner's **user** account on github.com, deleted after): the full board is built by API with no copy. Six Status columns, 9 fields, a `Board` view (board layout, columns by Status, filter `-status:Done`) and a `Backlog` view (table, grouped by Status, sorted by Priority), and the default `View 1` deleted. Read back by GraphQL: all as asked.
- **Tested:** the REST view call needs the login in the path (`/users/LOGIN/projectsV2/N/views`); the numeric user id gave 404. The column order inside a view did not follow the order sent: it follows field order.
- **Tested** (2026-12-13, private throwaway board under a test organisation on github.com, deleted after): the kit's own code (`onboard.py` columns and fields, then `board_views.py`) built the board on `/orgs/ORG/projectsV2/N/views`: six columns, 11 fields, `Backlog` grouped by Status and sorted by Priority, `Board` with columns by Status, `View 1` deleted. A second run changed nothing.
- **Tested with a fake `gh` only:** Enterprise Cloud (`*.ghe.com`), Server 3.20+ and Server before 3.20 (`test_data_check.py::test_enterprise_hosts_run_on_their_own_host`, `test_board_views.py`). **Not tested on a real Server or Enterprise Cloud**: we have none.
- **Docs only:** the REST views endpoint exists on github.com ([↗](https://docs.github.com/en/rest/projects/views)), Enterprise Cloud ([↗](https://docs.github.com/en/enterprise-cloud@latest/rest/projects/views)) and Enterprise Server 3.20 and newer ([↗](https://docs.github.com/en/enterprise-server@3.20/rest/projects/views)); the 3.19 page does not exist. The GraphQL view mutations are on github.com ([↗](https://docs.github.com/en/graphql/reference/projects)) but not in the Server docs up to 3.22 ([↗](https://docs.github.com/en/enterprise-server@3.22/graphql/reference/projects)). Project create and fields exist on every version.
- **Docs only:** `*.ghe.com` is Enterprise Cloud with data residency ([↗](https://docs.github.com/en/enterprise-cloud@latest/admin/data-residency/about-github-enterprise-cloud-with-data-residency)). A company on plain Enterprise Cloud uses github.com itself, so github.com is not wrong by itself; a personal account is.

## Part 1: guide to the company GitHub (option A, decided)

`install.sh` stops right after the "Company or confidential repo?" answer, before copier and `gh auth login`, when the repo is on github.com and its owner is a personal account. To know that it makes **one public, unauthenticated lookup**: `https://api.github.com/users/OWNER` (it sends only the owner name, to the host the remote already names). An organisation owner gets one question: "Is ORG your company's GitHub? [y/N]"; no means the same stop. It then asks "Did you push this repo to github.com already? [y/N]" and for the company address (Enter if unknown). `onboard.py` run by hand does the same check, so the stop holds either way.

The stop message, values filled in (example: owner `jdoe`, repo `billing`, company `git.corp.example`):

```text
Company data belongs on your company GitHub, not on github.com/jdoe. Nothing was created or sent.
  1. Create an empty repo billing on git.corp.example
  2. git remote set-url origin https://git.corp.example/YOUR-ORG/billing.git
  3. gh auth login --hostname git.corp.example
  4. git push -u origin --all
  5. gh repo delete jdoe/billing     (you pushed it already: delete the personal copy)
  6. Run the installer again
```

Step 5 shows only when the answer was yes. No escape flag (decided). Rejected: B, warn and go on (company data stays on a personal account); C, move it for them (writes to a company server on a guess).

## Part 2: build the board, never copy (option 1, decided)

The board equals the template board, defined in the kit's code (`board_spec.py`), and a test fails when the definition drifts from a recorded snapshot of the template. **Tested** 2026-12-13 on a third throwaway board under the test organisation: `board_spec.py --diff` found 0 differences in fields, options, colours, descriptions, views, filters, sorts, column field, visible fields and their order, and workflows; the only extras are the kit's `Files` field and view numbers (#2, #3 instead of #1, #2). The API cannot set view numbers or turn a workflow on (it can only delete one); REST refuses Created and Updated as visible fields, so GraphQL adds them, which Enterprise Server cannot (a note says to add them by hand).

`gh project create`, then columns and fields as today, then the two views by REST, then delete `View 1`. One code path for every repo; no public board is read. The REST path uses `orgs/ORG` or `users/LOGIN` by the owner's type. When the views call fails (Server before 3.20; that it answers 404 there is **not tested**), onboarding prints four steps and goes on (each step names the filter, sort and fields):

1. Open the board: `https://HOST/orgs/ORG/projects/N`
2. Rename `View 1` to `Backlog`
3. Add a view `Board`, layout Board
4. In `Board`, set Column by: Status

`onboard.py --fields` (after a kit update) no longer picks a template; it reads the board and adds missing fields (**not tested** on an old repo with a copied board). Rejected: 2, copy for open and build for company (two paths, outside dependency); 3, copy a company template (every company must keep one).

## What we give up

- Column order inside views: the API does not keep it (tested); one drag in the UI fixes it (**not tested** that the drag sticks).
- View widths and other polish that the copied public board had.
- Full views on Server before 3.20: the four manual steps.
- Personal github.com repos for company data: no escape flag.
- `--template-board` and `SDD_TEMPLATE_BOARD`: gone; a set value is ignored with one note. ADR 0025 is superseded by ADR 0030.
- Risk (estimate, **not tested**): low. The views call is new and the only part that may differ per host.

## Test plan

- Unit, with fakes: a personal owner plus a company answer stops with the filled numbered list and no `gh` call; step 5 only after "pushed: yes"; an organisation owner is asked once; "no" stops too.
- `tests/test_install.sh`, with a fake `curl` and `gh`: the stop comes before copier and `gh auth login`.
- Unit, with fakes: the board builder sends create, columns, fields, two views, delete `View 1`, in that order, to the repo's host, on `users/` or `orgs/`; a failed views call prints the four steps and onboarding goes on.
- Live, once, by hand: the `ZZ-test` board on a test organisation, read back, delete by number. Done 2026-12-13, passed.
- Not testable here: Enterprise Cloud and Server. Ask one company user for the printed log on 3.20 or newer and on an older server.

## Open questions

- None left from the owner. Still open: a run on a real Enterprise Server (3.20+ and older) and Enterprise Cloud by a user who has one.
