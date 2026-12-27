---
type: Guide
title: User reports
description: How consumers report problems, and how the owner sets up the web form.
---
# User reports

Problems and ideas are public issues labelled `user-report`, shown on the [public board ↗](https://github.com/users/murilobellatini/projects/9). Ask your AI tool to "report this to SpecGate": you see the text first.

## Web form (owner, once)

For people with no GitHub account. Their AI tool sends it after their yes, or they fill in [the form ↗](https://forms.gle/T7dRCC5Sw7o1KefVA).

1. Make a Google Form with two questions: `Problem or idea` and `Use case`. Keep "Collect email addresses" off. An optional `Name or email (optional)` question stays private.
2. Link it to a private Sheet and add a column `Publish`.
3. In the Sheet, open Extensions, Apps Script, and paste [form.gs](user-reports/form.gs).
4. Add the script property `GITHUB_TOKEN`: a token for this repo only, with Issues write.
5. Add the trigger `publish`, from spreadsheet, on edit.
6. Put the form link, post address and field ids at the top of `template/scripts/board/report_kit.py`.

Read each row for names, then type `TRUE` under `Publish`.

[Back to the README](../README.md)
