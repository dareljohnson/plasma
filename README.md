# Plasma

![Plasma](assets/plasma-wordmark.svg)

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![Release v0.2.28](https://img.shields.io/badge/release-v0.2.28-lightgrey.svg)](https://github.com/dareljohnson/plasma/releases/tag/v0.2.28)
[![Written in Blood](https://img.shields.io/badge/written%20in-Blood-red.svg)](https://github.com/anomalyco/blood)
[![Platforms: Windows 11 | macOS 15+ | Linux](https://img.shields.io/badge/platforms-Windows%2011%20%7C%20macOS%2015%2B%20%7C%20Linux-lightgrey.svg)](#install)
[![Status: alpha](https://img.shields.io/badge/status-alpha-orange.svg)](https://github.com/dareljohnson/plasma/releases)

An AI coding agent harness written in [Blood](https://github.com/anomalyco/blood) — a terminal AI coding
agent for your workspace. It streams responses from an LLM, calls tools against your
workspace (read/write/edit/search files, run shell commands, fetch web pages, spawn subagents, call MCP
server tools), gates risky actions behind approval, and persists sessions.

Runs on Windows 11, macOS (15+, Apple Silicon or Intel) and Linux (x64, arm64).

> **Alpha software** — Plasma is in early alpha. Use it with caution: features and behaviour may change or break between releases.
>
> Status: v0.2.28. Implemented and tested: providers (Anthropic, OpenAI-compatible Chat Completions, and the
> OpenAI Responses API via `--provider responses` for reasoning models such as `gpt-6.3-astra`), the agent loop,
> workspace tools (read/write/edit/glob/grep, shell, web_fetch, ask_user_question, todo_write, memory, skill,
> task subagent), permission gate, checkpoints, sessions, secret/PII redaction, context (PLASMA.md/AGENTS.md),
> auto-compaction, MCP stdio client, skills (incl. `plasma skills install blood`), endpoint presets, print mode
> (`-p`, text/JSON), the interactive full-screen TUI (`tui` package), installers (`install.ps1` / `install.sh`),
> self-update and error reports. See the feature spec for requirements, plan and validation.
>
> Interactive mode: run `plasma` (optionally `--endpoint`, `--model`, `--permission-mode`, `--resume`). The TUI
> streams replies into the transcript, runs slash commands (`/help /clear /model /mode /think /paste-image /copy-image /copy /cost /mcp /memory /skills
> /quit`), and records every turn to `.plasma/sessions/<id>.jsonl`. Typing `/` at the prompt lists the slash
> commands with their usage above the input; `↑`/`↓` move the highlight, `Tab` completes the highlighted command,
> `Enter` runs it, `Esc` dismisses the list (a second `Esc` clears the input). With no list showing, `↑`/`↓`
> recall previously submitted inputs. A slash command is echoed (`> /cost`) before its output; `/help`, `/mcp`, `/memory`, `/skills` and `/cost` open a read-only dialog (title, windowed lines, `↑`/`↓` scroll, `Esc` closes) instead of printing into the transcript; `/help` shows the same usage catalogue. `/clear` starts a new session — the conversation resets, a new session file is created and the screen returns to the banner and hints (none of the previous output). `Shift+Tab` cycles the agent mode and only the status bar shows the change. `/paste-image` (or `Ctrl+V` where the terminal passes the key to the app) attaches the clipboard image to the next prompt as `.plasma/paste/image-<n>.png`, echoed as `[image #n] <path>`; the prompt line then reads `[1 image] you> …` and the image is sent to the model as image content (OpenAI `image_url` data URL, Responses `input_image`, Anthropic `image` block). `/copy-image [n]` copies an attached image back to the OS clipboard. Clipboard access runs PowerShell on Windows and `pbpaste`/`pngpaste`/`osascript` or `wl-paste`/`xclip` on macOS/Linux (best effort). While a turn runs, an activity line above the prompt shows a spinner (`✻ ✽ ✶ ✳ ✢`) and the current step in the Plasma logo red (the accent colour, bold) — the thinking phase cycles whimsical verbs every 4 s (`Pondering`, `Brewing`, `Marinating`, `Conjuring`, `Forging`, …), `Writing…` while text streams, `Running <tool>…` during a tool call — followed by live request/response stats in the Claude Code style: `✻ Pondering… (1m 2s · ↓ 10.1k tokens · still thinking with max effort)`. The duration reads `42s`, `1m 2s` or `1h 2m`; `↓ N tokens` counts streamed text (~4 chars per token) and switches to the exact usage after each model call; the effort note appears while the model is thinking and a thinking mode is on; ticks every ~100 ms keep it moving while the model is quiet. When the turn ends the spinner glyph is dropped and it mirrors the verb with the finish time: `Conjuring for 1m 2s  done 3:33 PM` (or `cancelled` / `error`) in the same logo red; a quiet recap line under it summarises the turn the Claude Code way — `Thought for 4s, edited 1 file, read 1 file` (the duration, then the tools it called: `ran N shell command(s)`, `edited N file(s)`, `read N file(s)`, `searched N time(s)`, `fetched N page(s)`, `called N other tool(s)`; just `Thought for 5s` when no tools ran). Each turn shows its tools and reasoning line by line in the Claude Code style: a bold link-coloured heading per tool call — `● Update(path)`, `● Write(path)`, `● Bash(command)`, `● Read(path)`, `● Grep(pattern)`, `● Glob(pattern)`, `● Fetch(url)`, else `● name(arg)`; read-only tools finish with `ok read_file · 3 lines` / `x run_shell · exit 1` (errors show the first line); `edit_file` finishes with a quiet `  L Added A lines, removed B lines` summary and a numbered diff read back from the edited file — up to three dim numbered context lines before and after (`    1483  code`), the removed lines (`  - 7  old`, red) then the added lines (`  + 7  new`, green), up to 40 lines per block (longer blocks end with `  + … N more lines`); `write_file` finishes with `  L Added N lines` and lists its content as numbered added lines; the code keeps its indentation (tabs are shown as two spaces, trailing spaces dropped) and a line longer than 90 display columns wraps onto continuation rows that keep the sign and a blank gutter aligned under the first row (`  + 4      /// <summary>…` then `  +    apply.</summary>`) instead of being cut with `…`; thinking text streams into the transcript as a dim italic `✻ thinking: …` block (continuation lines `  │ `) from Anthropic `thinking_delta`, Responses reasoning summaries and Chat Completions `reasoning_content`. Assistant replies are rendered as markdown: `#`/`##`/`###` headings become bold accent titles, `**bold**`, `*italic*` and `` `code` `` are styled inline, `\(…\)` / `\[…\]` math delimiters are dropped and the formula shown in the accent colour, bullet and numbered lists get accent markers, blockquotes a `│` rule, GFM pipe tables are drawn as a box per the delimiter row — a `┌───┬───┐` top border, columns padded to their widest cell (emoji count two; inline `**bold**` / `*italic*` / `` `code` `` markers are measured by their rendered width so the sides stay aligned), `:---:` centred, `---:` right-aligned, header row bold accent, the delimiter row as a `├───┼───┤` rule and a `└───┴───┘` bottom border; `---` rules become a faint line. Fenced code blocks (```` ```python ````) are labelled (`── python ──`) and syntax-coloured — keywords accent bold, strings green, comments quiet italic, numbers amber — for python, JS/TS, Blood, Go, Rust, C-family, shell, SQL, JSON/YAML/TOML, mermaid and plantuml (diagrams are shown as highlighted source, as the competitor CLIs do). The transcript follows its tail as new output arrives — the mouse wheel scrolls three rows, clicking or dragging the scrollbar jumps along the transcript, and `PageUp`/`PageDown` scroll back and forward (10 rows); submitting a prompt snaps back to the tail. Dragging across transcript text with the mouse selects it (highlighted in reverse video) and copies the selection to the OS clipboard on release (`Esc` clears it); `/copy` copies the whole transcript to the clipboard as plain text (Windows PowerShell `Set-Clipboard`, `pbcopy` on macOS, `wl-copy`/`xclip` on Linux). The prompt is a rounded, bordered input box (`> …`) with a `Type a message, or / for
> slash commands` placeholder while it is empty; a blinking reverse-video block cursor marks the insertion point — `←`/`→` move it through the text, typing inserts at the cursor and `Backspace` deletes the character before it. At startup the transcript opens with the pixel PLASMA wordmark banner — the same red pixel brand as the README wordmark and icon (block letters with darker echo outlines), with the words “written in Blood” beside the logo — and the version (`Plasma v0.2.x — an AI coding agent in your terminal`). `/config` (or `/settings`) opens a configuration view — select Endpoint, Model, API key, Agent mode, Thinking or Close with `↑`/`↓` and `Enter` (Esc closes; Model and Endpoint are persisted, a session API key is never written). `/model` without arguments opens a Models view that lists the models the current endpoint offers (fetched from its `/models` API) — pick one with `↑`/`↓` and `Enter`, type another model name, or set the API key for this session. `/endpoint`, `/think` and `/mode` without arguments open picker dialogs in the same overlay style — the endpoint names, the thinking levels (`off`, `low`, `medium`, `high`, `max`) or the agent modes (`manual`, `auto-edits`, `auto`, `plan`), with the current value highlighted: `↑`/`↓` move the highlight, `Enter` applies the choice and `Esc` closes; with a name or level they set it directly. `/key` without a value opens an API key dialog showing the endpoint's key environment variable and whether a key is set, with an input line for a session key (`Enter` applies it for this session only, `Esc` closes). `Shift+Tab` cycles the agent mode — `manual` (every gated tool
> asks), `auto-edits` (file edits allowed), `auto` (all tools, including shell) and `plan` (read-only); `/mode
> <name>` sets and saves it (`ask`, `accept-edits` and `yolo` are accepted too). `/think <level>` sets the reasoning effort for models that support thinking — `off`, `low`, `medium`, `high` or `max` (also `--thinking`, `PLASMA_THINKING` or `thinking` in `.plasma/config.toml`); it is sent as Anthropic extended thinking (`budget_tokens`), OpenAI `reasoning_effort` or the Responses API `reasoning.effort`. When an OpenAI-compatible endpoint rejects `reasoning_effort` together with function tools on Chat Completions (HTTP 400 pointing at `/v1/responses`), Plasma retries the turn through the Responses API automatically. Approval prompts offer `y` (allow once), `a` (always allow — remembered across sessions) and `n`/`Esc` (deny); an always-allow choice stores the tool and its target (`tool:path`, `tool:command` or `memory:scope`) as a line in the global profile's `permissions.txt` (`%APPDATA%\plasma` on Windows, `~/.config/plasma` on Linux/macOS), which is loaded into every new session's allowlist — delete a line (or the file) to forget it. While a turn runs the UI waits for
> it to finish, so tools that need approval are denied in `manual` mode — use `auto-edits` or `auto` to let edits
> and shell commands run.

## Layout

| Path | Contents |
|---|---|
| `main.blood`, `main_tests.blood` | CLI entry (`plasma.main`, `cli.Command`) and its tests |
| `src/cli/` | Config/endpoint resolution (`config`, `endpoints`) and their tests |
| `src/core/` | Domain types and engine: `types`, `json_util`, `agent`, `permission`, `checkpoint`, `session`, `redact` (+ `*_tests.blood`) |
| `src/providers/` | Wire protocols (`provider`: Anthropic + OpenAI-compatible SSE, retries, `/models`), scripted `provider_fake`, tests |
| `src/tools/` | Tool registry and implementations: `tools` (specs, ask/todo), `tool_fs`, `tool_shell`, `tool_web`, tests |
| `assets/` | Brand assets: pixel PLASMA wordmark with “written in Blood” (`plasma-wordmark.svg`), icon (`plasma-logo.svg`, `plasma-logo.png`, `plasma-logo-256.png`, `plasma.ico`, `plasma.icns`) and `make_icons.py`, which regenerates them from the same traced pixel geometry |
| `package.blood`, `package.lock` | Blood manifest, capabilities/grants, pinned dependencies |
| `blood-lint.json` | Lint configuration |

## Install

Per-user installers verify the archive's SHA-256 fail-closed and set the OS environment
(`PLASMA_HOME`, `PATH`; Windows User env + `WM_SETTINGCHANGE`; Unix rc block `# >>> plasma >>>`).
The installers also create a per-user **launcher with the Plasma icon** so Plasma can be started
from the desktop's app launcher — replaced, never duplicated, when the installer runs again:
Windows: Start Menu shortcut “Plasma” (target `<Root>\bin\plasma.exe`, icon `plasma.ico`);
Linux: `~/.local/share/applications/plasma.desktop` (opens Plasma in a terminal, icon installed
to `~/.local/share/icons/hicolor/256x256/apps/plasma.png`); macOS: `~/Applications/Plasma.app`
(opens Plasma in Terminal, icon `Plasma.icns`). Both Unix installers accept `--no-launcher` and
`--launcher-dir DIR`.

```powershell
# Windows 11 x64 (PowerShell)
irm https://raw.githubusercontent.com/dareljohnson/plasma/main/install.ps1 | iex
# or from a checkout with a local archive:
pwsh -NoProfile -File .\install.ps1 -Archive .\plasma-0.2.0-windows-x64.zip -Checksums .\SHA256SUMS.txt
```

```sh
# macOS 15+ arm64 / Linux x64+arm64
curl -fsSL https://raw.githubusercontent.com/dareljohnson/plasma/main/install.sh | sh
# options: --version X.Y.Z --root DIR --archive FILE --checksums FILE --no-modify-path --force
#          --accept-policies --no-launcher --launcher-dir DIR
```

Options (Windows): `-Version`, `-Root`, `-Archive`, `-Checksums`, `-NoPath`, `-Force`, `-Repo`,
`-AcceptPolicies`, `-NoShortcut` (skip the Start Menu shortcut), `-StartMenuDir <dir>` (override
the shortcut folder).

The Windows one-liner (`irm … | iex`) also updates the calling PowerShell session's `PATH` and
`PLASMA_HOME`, so `plasma` runs in that same window right away; when the installer is run as a
child process (`pwsh -File install.ps1`) open a new terminal to pick up the new `PATH`.
## Updating and releases

### `plasma update`

```sh
plasma update --check   # report only: current and latest version (exit 0 = up to date, 10 = update available)
plasma update           # download, verify SHA-256 and replace the installed binary
```

`plasma update` asks the GitHub API for the latest release (`releases/latest`), picks the
`plasma-<version>-<target>` asset for this platform (`windows-x64`, `macos-arm64`, `macos-x64`,
`linux-x64`, `linux-arm64`), downloads the archive and `SHA256SUMS.txt` (following GitHub's `302`
redirect to the release-assets host, up to five hops), checks the SHA-256 (fail-closed), extracts the
archive with `tar` and swaps the binary (`plasma.old.exe` on Windows, removed on the next start). Dev
builds are never replaced. `PLASMA_UPDATE_REPO` (default `dareljohnson/plasma`) and
`PLASMA_GITHUB_API` override the source.
- **Automatic delivery:** an installed copy (from `install.ps1` / `install.sh`) checks the latest
  GitHub Release on startup and self-updates: download → SHA-256 check against `SHA256SUMS.txt`
  (fail-closed) → `tar -xf` → atomic swap of the binary (`plasma.old.exe` on Windows, removed on
  the next start). Set `PLASMA_AUTO_UPDATE=0` to disable. Dev builds are never replaced.
- **Manual:** `plasma update --check` prints current and latest version (exit 0 up to date,
  10 update available); `plasma update` downloads, verifies and replaces. `PLASMA_UPDATE_REPO`
  (default `dareljohnson/plasma`) and `PLASMA_GITHUB_API` override the source.
- **Release gate:** merging a PR never publishes a release. `ci.yml` runs check/lint/test on
  `ubuntu-24.04`, `windows-latest`, `macos-15` for PRs and `main`. `release.yml` runs only on a
  `v*` tag (or a manual dispatch with a tag that matches `version` in `package.blood`), builds
  `plasma-<ver>-{windows-x64,macos-arm64,macos-x64,linux-x64,linux-arm64}` archives plus `SHA256SUMS.txt`,
  and publishes them in the `release` job, which runs in the protected GitHub **Environment**
  `release`. Enable the gate once in the repo: Settings → Environments → `release` → Required
  reviewers → add yourself (then every publish waits for approval).
- **Grouping PRs and builds into a release:** each release collects the PRs merged between the
  previous release tag and this tag (plus any PR numbers named in the `pull_requests` input of a
  manual dispatch). They are listed in the release notes together with the build run, and
  `release-manifest.json` (attached to the release) records `tag`, `version`, `previous_tag`,
  `commit`, `builds` and `pull_requests` as data. A merged PR is therefore grouped into whichever
  release tag first includes it.
- **Release numbers:** every published release carries a version (the tag `vX.Y.Z`, matching
  `package.blood`) and a sequential **release number** `#N` (1-based in publication order; stable
  when a release is re-uploaded). It is shown in the release title (`Plasma v0.2.0 — Release #2`),
  as the heading of the release notes, and as `release_number` in `release-manifest.json`.

## Error reports

When the CLI fails it prepares a GitHub issue (title + description with the error, PC info, local
timezone, username and git email; secrets/PII in the error text are masked with `[REDACTED:*]`).

- Without a token nothing leaves the machine: the report is saved under
  `.plasma/error-reports/` and a prefilled `github.com/dareljohnson/plasma/issues/new` link is
  printed for you to file.
- With `GITHUB_TOKEN` (the GitHub token configured on the machine, e.g. Windows user
  environment) or `PLASMA_GITHUB_TOKEN` set (a token that may open issues on the repo) Plasma
  creates the issue automatically. `PLASMA_GITHUB_REPO` overrides the target repo and `PLASMA_GITHUB_API` the
  API base. `PLASMA_REPORT_ERRORS=0` turns reporting off.

## Launching from other tools (Ollama, OpenAI-compatible, Anthropic-compatible)

Plasma reads the environment conventions those launchers set:

| Environment | Effect |
|---|---|
| `OPENAI_BASE_URL`, `OPENAI_MODEL`, `OPENAI_API_KEY` | OpenAI-compatible endpoint (e.g. `http://127.0.0.1:11434/v1`, key `ollama`); with a base URL the key is optional. This is the Ollama/Qwen launch pattern. |
| `OLLAMA_HOST` | Infers the `ollama` endpoint and `http://<host>/v1` base URL (e.g. `OLLAMA_HOST=127.0.0.1:11434 plasma --model gemma2:2b`). |
| `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN` | Infers the `anthropic` endpoint against an Anthropic-compatible proxy (key optional when the base URL is set). |

`ollama launch plasma` needs a `plasma` integration compiled into Ollama (its launch registry has no
plugin hook); the integration source and steps are in [`integrations/ollama/`](integrations/ollama/README.md).
If an Ollama model rejects tools (`HTTP 400: does not support tools`), Plasma retries once without
tool definitions so plain chat still works.

## Closing issues when a release completes

`close-on-release.yml` runs on the `release: published` event (i.e. after the gated release in
`release.yml` is approved and published):

- every issue that a grouped PR closes (`Closes #N` / `Fixes #N` in the PR body, via GitHub's
  `closingIssuesReferences`) is closed with reason `completed`;
- every open issue in the milestone named like the release tag (e.g. `v0.2.0`) is closed, and
  that milestone is closed afterwards;
- each closed issue gets a comment linking the published release.

Merging a PR closes nothing; only publishing the release does. Keep a release's user stories and
features in its milestone (or write `Closes #N` in the PR body) so they are closed with the release.

## Demo

Recorded from real CLI runs against the local kindi endpoint (frames render the captured output).

### Video walkthrough

![Plasma demo — animated recording of real CLI runs](docs/demo/plasma-demo.gif)

[▶ plasma-demo.mp4](docs/demo/plasma-demo.mp4) (full quality) — `--help`, `endpoints`, installing the Blood skill, a live print-mode tool loop (`read_file`), JSON output, `update --check`.

### Screenshots

| Help | Endpoints | Skills |
|---|---|---|
| ![plasma --help](docs/demo/demo-0-help.png) | ![plasma endpoints](docs/demo/demo-1-endpoints.png) | ![plasma skills install blood](docs/demo/demo-2-skills.png) |

| Live tool loop | JSON output | Update check |
|---|---|---|
| ![plasma -p read_file tool loop](docs/demo/demo-3-tools.png) | ![plasma -p --output-format json](docs/demo/demo-4-json.png) | ![plasma update --check](docs/demo/demo-5-update.png) |
### Terminal session (PTY) recording

`docs/demo/tty-session.cast` is a recorded real-terminal session of the interactive TUI (play it with
`asciinema play docs/demo/tty-session.cast`): startup banner, a streamed reply, the approval modal
(denied with `Esc`), the ask modal (answered with `1`) and `/quit`. It is produced offline by the
scripted `--provider fake` turns and verified on every run by the cross-platform PTY smoke:

```sh
python scripts/pty_smoke.py --exe ./plasma --record docs/demo/tty-session.cast
```

`scripts/pty_smoke.py` needs `pywinpty` on Windows (ConPTY) and only the standard library `pty` module on macOS/Linux.

## Policies

Installing or using Plasma requires accepting its policies. Both installers show them and ask you to opt in before anything is downloaded or installed (automated installs pass `-AcceptPolicies` for `install.ps1` or `--accept-policies` for `install.sh`). Acceptance is recorded locally in `<install root>/consent.txt` and never transmitted; the documents ship in every release archive under `legal/`.

- [Terms of Use](legal/TERMS_OF_USE.md)
- [Privacy Policy (including GDPR information)](legal/PRIVACY_POLICY.md)
- [Data Usage Policy](legal/DATA_USAGE.md)

## License

GNU Affero General Public License v3.0 (AGPL-3.0) — see [LICENSE](LICENSE).
