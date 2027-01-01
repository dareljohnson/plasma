# Error reports

When the CLI fails it prepares a GitHub issue (title + description with the error, PC info, local
timezone, username and git email; secrets/PII in the error text are masked with `[REDACTED:*]`).

- Without a token nothing leaves the machine: the report is saved under
  `.plasma/error-reports/` and a prefilled `github.com/dareljohnson/plasma/issues/new` link is
  printed for you to file.
- With `GITHUB_TOKEN` (the GitHub token configured on the machine, e.g. Windows user
  environment) or `PLASMA_GITHUB_TOKEN` set (a token that may open issues on the repo) Plasma
  creates the issue automatically. `PLASMA_GITHUB_REPO` overrides the target repo and `PLASMA_GITHUB_API` the
  API base. `PLASMA_REPORT_ERRORS=0` turns reporting off.

## Feedback

`/feedback <message>` in the TUI goes through the same path and posts to the Plasma repo as a
GitHub issue labelled `feedback`:

- with `GITHUB_TOKEN` / `PLASMA_GITHUB_TOKEN` set the issue is created (`feedback sent: <url>`);
- without a token the report is saved under `.plasma/feedback/` and the prefilled issue page is
  opened in the browser — press “Submit new issue” there (`feedback saved to <path> (nothing was
  sent); file it at <url>`).

The issue title is `Feedback: <first line of the message>`; the body carries the redacted message
plus the Plasma version, model, OS and workspace. When a crash log exists (`<log dir>/crash-*.log`,
see [Performance log and crash log](logs.md)) the newest one is attached in a `## Crash log`
section — with no message, `/feedback` sends the crash log alone (`Feedback: crash log`). See
[Interactive TUI](tui.md).
