---
type: Guide
title: User reports
description: How users report problems, and how the owner sets up the web form.
---
# User reports

Problems and ideas are public issues labelled `user-report`, shown on the [public board ↗](https://github.com/users/murilobellatini/projects/9). Ask your AI tool to "report this to SpecGate": you see the text first.

## Web form (owner, once)

For people with no GitHub account.

1. Make a Google Form with two questions: `Problem or idea` and `Use case`. Keep "Collect email addresses" off and ask for no name.
2. Link it to a private Sheet and add a column `Publish` with checkboxes.
3. In the Sheet, open Extensions, Apps Script, and paste [form.gs](user-reports/form.gs).
4. Add the script property `GITHUB_TOKEN`: a token for this repo only, with Issues write.
5. Add the trigger `publish`, from spreadsheet, on edit.
6. Put the form link in `FORM_URL` in `template/scripts/board/report_kit.py`.

Read each row for names before you tick `Publish`.

[Back to the README](../README.md)
