---
type: SPEC
title: SPEC v0.35.1 Guide company repos, build the board
description: Acceptance criteria for v0.35.1.
issue: 77
version: 0.35.1
prd: PRD-v0.35.1.md
---
# SPEC v0.35.1

**Issue:** [#77](https://github.com/murilobellatini/SpecGate/issues/77). **PRD:** [PRD-v0.35.1](PRD-v0.35.1.md). **Concept:** [onboarding-company-server](../decisions/onboarding-company-server.md).
**Files:** `install.sh`, `tests/test_install.sh`, `template/scripts/setup/data_check.py`, `template/scripts/setup/onboard.py`, `template/scripts/setup/board_views.py`, `template/scripts/setup/board_spec.py`, `template/tests/sdd/test_board_spec.py`, `template/tests/sdd/data/`, `template/scripts/setup/show_field.py`, `template/.sdd/kit-files.txt`, `template/scripts/lib/sddconfig.py`, `template/.sdd/config.env.jinja`, `template/tests/sdd/test_data_check.py`, `template/tests/sdd/test_onboard.py`, `template/tests/sdd/test_board_views.py`, `docs/install.md`, `docs/adr/`, `docs/assets/banners/`, `README.md`, `specs/`, `CHANGELOG.md`, `VERSION`.

## Mock

A company repo on a personal github.com account (owner `jdoe`, repo `billing`), at a terminal:

```text
Where your code and data go
  Your repo lives on github.com.
  Company or confidential repo? [Y/n]
  github.com/jdoe is a personal account (one public lookup: api.github.com/users/jdoe).
  Did you push this repo to github.com already? [y/N] y
  Your company GitHub address (Enter if unknown): git.corp.example

Company data belongs on your company GitHub, not on github.com/jdoe. Nothing was created or sent.
  1. Create an empty repo billing on git.corp.example
  2. git remote set-url origin https://git.corp.example/YOUR-ORG/billing.git
  3. gh auth login --hostname git.corp.example
  4. git push -u origin --all
  5. gh repo delete jdoe/billing     (you pushed it already: delete the personal copy)
  6. Run the installer again
```

An organisation owner is asked `Is acme your company's GitHub? [y/N]`; no gives the same list. With no terminal the address is `<your company GitHub>` and step 5 reads `If you pushed it already: gh repo delete jdoe/billing`.

On a server with no views API, onboarding goes on and prints:

```text
note: this GitHub has no API for views, add them by hand (2 minutes):
  1. Open the board: https://git.corp.example/orgs/acme/projects/4
  2. Rename View 1 to Backlog; filter status:Backlog; sort by Priority, then Package; fields: Title, Status, Created, Updated, Package, Waiting on, Priority, Skipped
  3. Add a view Board, layout Board; filter -status:Backlog; sort by Priority; fields: Title, Assignees, Status, Linked pull requests, Sub-issues progress, Package, Waiting on, Priority, Skipped
  4. In Board, set Column by: Status
```

The built board equals the template board, defined in `board_spec.py`: the same 12 custom fields in the same order (types, options, colours, descriptions), `Backlog` (filter `status:Backlog`, sort Priority then Package) and `Board` (filter `-status:Backlog`, columns by Status, sort Priority) with the same visible fields, and only "Auto-add sub-issues to project" on. The kit adds one field, `Files`. The API cannot set view numbers or turn a workflow on; REST refuses Created and Updated as visible fields, so GraphQL adds them.

## Flow

Green is new, yellow is changed, red is removed.

```mermaid
sequenceDiagram
    actor Owner
    participant Inst as install.sh / data_check.py
    participant Pub as api.github.com
    participant On as onboard.py
    participant Views as board_views.py
    participant Host as git host
    Owner->>Inst: install, company answer
    rect rgb(210, 245, 220)
    Inst->>Pub: users/OWNER (public, only on github.com)
    alt personal, or org is not the company's
        Inst-->>Owner: numbered steps to the company GitHub, stop
    end
    end
    rect rgb(255, 243, 205)
    Inst->>On: onboard (after the yes)
    On->>Host: create board, columns, fields
    end
    rect rgb(210, 245, 220)
    On->>Views: build views
    Views->>Host: REST views Backlog and Board, delete View 1
    Views-->>Owner: four manual steps when the API is missing
    end
    rect rgb(250, 215, 215)
    On->>Host: project copy of a template board (removed)
    end
```

## Test strategy

Everything with fakes: a fake `curl` and `gh` in `tests/test_install.sh`, a fake `gh` per kind of host in pytest (Enterprise Cloud, Server 3.20+, Server before 3.20). No network, no cost. Live by hand, once: a `ZZ-test` board under a personal account and under a test organisation on github.com, both deleted after. Not tested on a real Enterprise Server or Enterprise Cloud.

## Acceptance criteria

- **AC1** Given github.com, a company answer and a personal owner, when install runs, then it stops before copier and any `gh` call except `--version`, with the numbered list and the owner and repo filled in (*Test: `tests/test_install.sh`*)
- **AC2** Given the same in `onboard.py`, then it stops before any `gh` call; "pushed: yes" adds the delete step, "no" leaves it out (*Test: `test_data_check.py::test_personal_owner_stops_with_steps`*)
- **AC3** Given an organisation owner, when the user says it is not the company's, then the same stop; yes goes on (*Test: `test_data_check.py::test_org_owner_is_asked_once`*)
- **AC4** Given a company host (ghe.com or own server) or open mode, then no lookup is made and every call goes to that host (*Test: `test_data_check.py::test_no_lookup_off_github_com`, `tests/test_install.sh`*)
- **AC5** Given a failed lookup (offline), then the user is asked as for an organisation; with no terminal it stops (*Test: `test_data_check.py::test_failed_lookup_asks`*)
- **AC6** Given a new board on github.com, Enterprise Cloud or Server 3.20+, then onboarding sends create, columns, fields, views `Backlog` and `Board`, delete `View 1`, in that order, on `users/LOGIN` or `orgs/ORG`, and never `project copy` (*Test: `test_board_views.py::test_views_built_in_order`, `test_data_check.py::test_enterprise_hosts_run_on_their_own_host`*)
- **AC7** Given Server before 3.20 (views call fails), then the four steps print with the board URL and onboarding goes on; on Server 3.20+ View 1 stays with a note (*Test: `test_board_views.py::test_failed_views_print_steps`, `test_board_views.py::test_server_320_keeps_view_1_with_a_note`*)
- **AC8** Given `SDD_TEMPLATE_BOARD` set or `--template-board` passed, then it is ignored with one note (*Test: `test_onboard.py::test_template_board_is_ignored`*)
- **AC9** Given a new board, then its fields, options with colours, views and workflows equal the recorded template board, except the kit's `Files` field; an existing field is never changed (*Test: `test_board_spec.py::test_definition_matches_template_snapshot`, `test_board_views.py::test_new_board_matches_workflows`, `test_onboard.py::test_fields_created_in_order_existing_kept`*)
