---
type: Guide
title: One command
description: The grouped dev.sh command line.
---
![cli](assets/banners/cli.svg)

`scripts/dev.sh` is the one entry point. Output is grouped, timestamped and coloured on a terminal, with a one-line summary per run.

```text
$ scripts/dev.sh
My App Delivery Tracker  spec-driven development, one command

Start
  setup                      install the project packages
  onboard [--ruleset]        create the board, columns, fields, labels, hooks
  hooks                      install the git hooks you chose

Quality
  check [lint|types|trace]   lint, types, code rules, banners, traceability
  test [args]                run the SDD script tests and your project tests

Specs and docs
  trace [--check]            write docs/traceability.md
  banners [--check]          write the README banners and brand hero, or fail when one is stale

Board
  board sync | queue | models | new

Gates
  gate go | approve | verify | close | open
```

[Back to the README](../README.md)
