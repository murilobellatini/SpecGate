---
type: Guide
title: Contributing
description: How to change the template and test it.
---
# Contributing to specgate

One change per pull request, tested locally with one script. The rules are short.

- The template lives in `template/`; `copier.yml` holds the questions. Placeholders use `[[ name ]]` and `[% if %]`, so GitHub Actions' `${{ }}` and bash `[[ ]]` stay untouched.
- A file with `.jinja` at the end is rendered; every other file is copied as it is.
- Test locally: `pip install copier pytest ruff mypy`, then `bash tests/test_template.sh`.
- Keep the kit free of project names. Settings go in `.sdd/config.env`.
- One change per pull request, a Conventional Commit title (`feat(gates): ...`). Add a line to `CHANGELOG.md`.
