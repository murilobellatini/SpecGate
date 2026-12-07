# Changelog

## 0.5.0

New modern mark (hexagon, check, circuit nodes) built into the hero banner; no separate icon on the README. Onboarding now copies a template board with two views, a Backlog table and a Kanban Board, and falls back to creating one from scratch. CI checks that banners and visuals are current.

## 0.4.0

One-line installer (`install.sh`): checks tools, signs in, installs Copier, copies the template, onboards, installs packages; `--dry-run` shows every step. New `check_semver.py` enforces branch names and SemVer bumps (feat minor, fix patch, `!` major) in pre-push and CI. README lists every rule with its check.

## 0.3.0

New gate-arch logo, social card and three diagrams (lifecycle, install, traceability) plus a sequence diagram in the README. Onboarding now asks which git hooks to install and whether to enforce the traceability matrix (`scripts/checks/trace_report.py`). `scripts/dev.sh` is now one grouped command for setup, checks, board and gates. External links in the README carry an arrow. CI badge shows the short name "CI".

## 0.2.0

Professional README with banners, a flow diagram, badges and collapsible sections. CI now checks the pull request title, that `VERSION` matches this file and that banners are current. Tags publish a GitHub release automatically. Settings can come from `SDD_*` environment variables when `.sdd/config.env` is missing.

## 0.1.0

First release. Copied from a working project, scrubbed into a Copier template: board setup, agent rules, constitution, 13 skills, gates with chat approvals (`approvals.py`) and three gate modes (`chat`, `manual`, `off`), hooks, CI, merge queue, release workflow and generated banners. Python and TypeScript defaults.
