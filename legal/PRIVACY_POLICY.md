# Plasma Privacy Policy (including GDPR information)

Policy version: 1.0 — effective 2026-12-30

This policy explains what data Plasma processes, where it goes, and the rights you have,
including under the EU/UK General Data Protection Regulation (GDPR).

## 1. Summary

- Plasma is a local command-line program. The maintainers operate **no servers** and collect
  **no telemetry, analytics or usage statistics**.
- Data leaves your machine only when it is needed for a feature you configured or invoked:
  calls to your model provider, GitHub for updates/releases/skills, optional error reports, and
  addresses you ask the agent to fetch.
- Conversations and settings are stored locally in your workspace and user profile, redacted
  for common secrets and personal data.

## 2. What is stored locally

| Location | Content |
|---|---|
| `<workspace>/.plasma/sessions/*.jsonl` | Conversation transcript (prompts, replies, tool calls and results, token usage) with secrets and PII redacted before writing |
| `<workspace>/.plasma/checkpoints/` | Snapshots of files taken before `write_file`/`edit_file` so they can be restored; sensitive paths (`.env*`, keys, credentials) are recorded but not copied |
| `<workspace>/.plasma/memory.md` | Rules you asked the agent to remember (redacted) |
| `<workspace>/.plasma/error-reports/` | Local error reports written only when a failure is reported |
| `<workspace>/.plasma/config.toml`, global config | Endpoint, model, permission mode and MCP server settings — no API keys (keys are read from environment variables) |
| Global config dir (`%APPDATA%\plasma` on Windows, `~/.config/plasma` elsewhere) | `config.toml` and global `memory.md` |
| Install root `consent.txt` | Policy version and time you accepted these policies |

Redaction replaces common API keys and tokens, `Bearer`/`Basic` values, PEM private keys,
password/secret/token assignments, e-mail addresses, phone numbers, SSNs and Luhn-valid card
numbers with `[REDACTED:…]` markers before anything is written to a session, memory or report.
Redaction is pattern-based and cannot guarantee that every sensitive value is caught — do not
paste secrets into a chat and keep them out of files you let the agent read.

## 3. When data leaves your machine

| Recipient | Data | When |
|---|---|---|
| Your configured model provider (Anthropic, OpenAI-compatible endpoint, OpenRouter, local kindi/Ollama or custom) | The prompt, system prompt (base instructions, `PLASMA.md`/`AGENTS.md`, memory, skill list, git status), conversation history and tool results needed for the model turn | Every model request — required for the feature to work. The provider's own privacy policy applies |
| GitHub (`api.github.com`, `github.com`) | Version check / release download; repository clone for `plasma skills install blood` | `plasma update`, automatic update of installed copies, or a skills install you run |
| GitHub Issues (`api.github.com/repos/<repo>/issues`) | Error message, Plasma version, OS name/architecture, time zone, git user name and e-mail (if configured in git) | Only when reporting is enabled by setting `PLASMA_GITHUB_TOKEN` or `GITHUB_TOKEN`, and not disabled with `PLASMA_REPORT_ERRORS=0`. Without a token nothing is sent — the report is saved locally and a prefilled link is printed |
| URLs requested with the `web_fetch` tool | The URL and request headers | Only when the agent calls the tool |
| MCP servers you configure | Tool arguments and results | Only for servers you list under `[[mcp]]` |

Controls: `PLASMA_REPORT_ERRORS=0` disables error reports; `PLASMA_GITHUB_TOKEN`/`GITHUB_TOKEN`
unset means nothing is filed; `PLASMA_AUTO_UPDATE=0` disables the automatic update check; you
choose the provider endpoint (local kindi/Ollama keep model traffic on your machine).

## 4. GDPR information

- **Controller.** The person or organization that installs and operates Plasma on their
  equipment decides on the processing. The maintainers of the Plasma project do not receive
  your local data.
- **Processors / recipients.** Your model provider processes prompts and tool output on your
  instruction; if personal data leaves the EU/EEA under your provider's terms, that transfer is
  governed by your agreement with them (their DPA / standard contractual clauses). GitHub
  (GitHub, Inc.) receives requests listed in section 3 only when those features are used.
- **Legal bases.** Processing is based on your consent (accepting these policies at install,
  enabling a report token), performance of the feature you requested (model calls, updates)
  and, for security of the software, legitimate interest.
- **Data minimisation & retention.** Local data stays until you delete it: remove
  `.plasma/sessions`, `.plasma/checkpoints`, `.plasma/memory.md`, `.plasma/error-reports` or
  the whole `.plasma` folder; delete the global config dir to remove global settings/memory;
  the install root's `consent.txt` records your acceptance until you delete it. Error reports
  sent to GitHub Issues remain under GitHub's retention.
- **Your rights (Art. 15–22 GDPR).** You have the right of access, rectification, erasure,
  restriction, data portability and objection, and the right to withdraw consent at any time
  (delete the local consent record and stop using the feature). Because the data is on your
  machine, you exercise these rights directly by reading, editing or deleting the files in
  section 2. To request erasure of an issue you filed, delete or edit it on GitHub or open an
  issue at https://github.com/dareljohnson/plasma/issues.
- **Complaint.** You may lodge a complaint with your local data protection authority.

## 5. Security

API keys are read from environment variables and are not written to config, sessions or
reports. Installers verify release downloads with SHA-256 fail-closed. No method of storage is
fully secure; protect your local files and provider credentials accordingly.

## 6. Contact

Privacy questions: open an issue at https://github.com/dareljohnson/plasma/issues.
