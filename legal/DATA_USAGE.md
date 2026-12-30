# Plasma Data Usage Policy

Policy version: 1.0 — effective 2026-12-30

This is a plain-language summary of what data Plasma uses, where it goes and how to turn each
flow off. It is part of the [Privacy Policy](PRIVACY_POLICY.md) and [Terms of Use](TERMS_OF_USE.md).

## What Plasma never does

- No analytics, telemetry, crash tracking, fingerprinting or advertising.
- No background uploads of your files, prompts or transcripts to the maintainers.
- No reading of API keys from anywhere except environment variables, and keys are never logged.

## Data flows and how to control them

| Flow | Sends | Control |
|---|---|---|
| Model calls | Prompt, system context (instructions, memory, skills list, git status) and tool results to the **endpoint you configure** | Choose the endpoint (`--endpoint`, config); local kindi/Ollama keep it on your machine |
| Update check / self-update | `GET` of the latest release metadata and archive from GitHub | `PLASMA_AUTO_UPDATE=0`; run `plasma update --check` only when you want |
| Error report | Error text, OS name/arch, time zone, git user name/e-mail to GitHub Issues | Off unless `PLASMA_GITHUB_TOKEN` or `GITHUB_TOKEN` is set; `PLASMA_REPORT_ERRORS=0` disables; without a token only a local file + prefilled link |
| Skills install (`plasma skills install <dir\|blood>`) | Clone of the skill's git repository | Only when you run the command |
| `web_fetch` tool | HTTP GET of the URL the model chooses | Permission mode; tool can be denied at approval or by using `plan` mode |
| MCP servers (`[[mcp]]`) | Tool arguments/results | Only servers you list in config; remove the entry to stop |

## Local data you can delete at any time

- `.plasma/sessions/*.jsonl` — redacted conversation history
- `.plasma/checkpoints/` — file snapshots before edits
- `.plasma/memory.md`, global `memory.md` — remembered rules
- `.plasma/error-reports/` — local error reports
- `<install root>/consent.txt` — policy acceptance record

## Consent

The installers show this policy (links and summary) and ask you to accept the Terms of Use,
Privacy Policy (including GDPR information) and this Data Usage Policy before installing.
Automated installs accept them with `-AcceptPolicies` (PowerShell) or `--accept-policies`
(install.sh). Your acceptance (policy version + time) is recorded only on your machine.
