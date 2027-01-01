# Plasma

![Plasma](assets/plasma-wordmark.svg)

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![Release v0.2.52](https://img.shields.io/badge/release-v0.2.52-lightgrey.svg)](https://github.com/dareljohnson/plasma/releases/tag/v0.2.52)
[![Written in Blood](https://img.shields.io/badge/written%20in-Blood-red.svg)](https://github.com/anomalyco/blood)
[![Platforms: Windows 11 | macOS 15+ | Linux](https://img.shields.io/badge/platforms-Windows%2011%20%7C%20macOS%2015%2B%20%7C%20Linux-lightgrey.svg)](#install)
[![Status: alpha](https://img.shields.io/badge/status-alpha-orange.svg)](https://github.com/dareljohnson/plasma/releases)

An AI coding agent harness written in [Blood](https://github.com/anomalyco/blood) — a terminal AI coding
agent for your workspace. It streams responses from an LLM, calls tools against your
workspace (read/write/edit/search files, run shell commands, fetch web pages, spawn subagents, call MCP
server tools), gates risky actions behind approval, and persists sessions.

Runs on Windows 11, macOS (15+, Apple Silicon or Intel) and Linux (x64, arm64).

## Documentation

| Document | Contents |
|---|---|
| [Interactive TUI](docs/tui.md) | The full-screen TUI: keys, slash commands, dialogs, the `/config` view, sessions, images, where settings are saved |
| [Configuration](docs/configuration.md) | Endpoints and custom endpoints, config files, `[api_keys]` and `[endpoint_urls]`, precedence, environment variables, memory, skills, MCP servers, the CLI |
| [Tools and permissions](docs/tools.md) | The built-in tools, the workspace sandbox, the permission modes, the approval modal, secret/PII redaction |
| [Changelog](CHANGELOG.md) | Every published release and the changes it shipped (newest first) |
| [Layout](docs/layout.md) | Repository layout: where the CLI, engine, providers, tools, assets and build files live |
| [Updating and releases](docs/updating-and-releases.md) | `plasma update`, `/update` and `/restart`, automatic update delivery, the release gate, grouping PRs and builds into a release, release numbers |
| [Error reports](docs/error-reports.md) | Automatic GitHub issue reports when Plasma fails (PC info, redaction, tokens) and `/feedback` |
| [Performance log and crash log](docs/logs.md) | Local `perf-<day>.jsonl` timings (TTFT, tokens/s, tools), `crash-<ts>.log` on a failed turn, `plasma perf` / `/perf`, and `/feedback` attaching the latest crash log |
| [Closing issues when a release completes](docs/closing-issues.md) | How publishing a release closes its milestone issues and closing PR references |

## What's new

Full history in the [Changelog](CHANGELOG.md); the latest releases brought:

- **v0.2.38** — `/restart` relaunches Plasma and resumes your session (use it after `/update`
  installed a newer release); the `/config` view gained an **API endpoint** row to view and set
  the base URL for kindi, ollama, openrouter and the other endpoints.
- **v0.2.37** — API keys entered in `/config` are saved in the global profile, and Ctrl+V /
  terminal paste now fill the API key, API endpoint and model edit fields.
- **v0.2.36** — the prompt box grows with wrapped input (up to 3 lines), `/feedback` files feedback
  as a GitHub issue, and `/update` runs the self-update from inside the TUI.

## Interactive TUI

Run `plasma` with no arguments to open the full-screen TUI. It starts even before anything is
configured: type `/` for the slash commands (`/help` shows the full list), `/config` to set the
endpoint, API endpoint URL, model, API key, agent mode and thinking level, `/model` to pick a
model, `/sessions` to resume a saved session, `/cost` for token usage, `/update` then `/restart`
to move to the newest release, `/feedback` to report an issue and `/quit` to leave.

Keys: `Enter` submits, `Tab` completes slash commands, `Up`/`Down` moves through the command list
or prompt history, `Shift+Tab` cycles the agent mode (manual → auto-edits → auto → plan),
`PageUp`/`PageDown` and the mouse wheel scroll the transcript, dragging selects text (`Ctrl+C`
copies it; with no selection a second `Ctrl+C` quits, and `/copy-mode` selects lines from the
keyboard), and `Ctrl+V` pastes text or a clipboard image. You can keep typing while a turn is
running — `Enter` queues the message and it is sent when the turn ends.

### Copy and paste

| Action | How |
|---|---|
| Copy a transcript area | drag over the text — the selection is highlighted and copied to the OS clipboard when you release the button; `Ctrl+C` copies the highlighted selection again, `Esc` or a click clears it |
| Copy lines from the keyboard | `/copy-mode` — `Up`/`Down` extend or shrink the selection a line (`PageUp`/`PageDown` ten lines), `Enter` copies, `Esc` or `Ctrl+C` cancels |
| Copy everything | `/copy` copies the whole transcript; `/copy-image [n]` copies an attached image back to the clipboard |
| Paste | `Ctrl+V` (or the terminal's own paste) inserts clipboard text into the prompt or the focused `/config`, `/key` or `/model` edit field, and attaches a clipboard image to the next prompt; `/paste-image` does the image part explicitly |
| Leave with Ctrl+C | with no selection the first `Ctrl+C` only asks to press again — two `Ctrl+C` in a row quit; `/quit` always works |

Everything — slash commands, dialogs, keys and what is saved where — is documented in
[docs/tui.md](docs/tui.md).

### MCP servers

Add MCP servers from the prompt with `/mcp add` — a local stdio command or a remote Streamable
HTTP endpoint (a URL target is taken as HTTP even without the flag):

```
/mcp add fetch npx -y @modelcontextprotocol/server-fetch                              a local stdio server
/mcp add --transport http --scope user producthunt https://mcp.producthunt.com/mcp    a remote server, saved in your profile
```

`--scope user` stores the entry in the global profile `config.toml` (the default is the workspace
`.plasma/config.toml`); `--header "Name: Value"` adds an HTTP header such as an `Authorization`
token (repeatable). `/mcp` shows each server's status and tool count, `/mcp remove <name>` deletes
one, and a connected server's tools are offered to the model right away as
`mcp__<server>__<tool>`. Full syntax and the `[[mcp]]` config format are in
[docs/configuration.md](docs/configuration.md#mcp-servers).

## Configuration

Flags, environment variables, a project config (`<workspace>/.plasma/config.toml`) and a global
profile (`%APPDATA%\plasma\config.toml` on Windows, `~/.config/plasma/config.toml` elsewhere) are
resolved in that order. The built-in endpoints are `openai`, `openrouter`, `kindi`
(`http://127.0.0.1:8093/v1`), `ollama` (`http://127.0.0.1:11434/v1`) and `anthropic`; custom
endpoints come from `[endpoints.<name>]`. API keys and API endpoint URLs entered in `/config` are
saved per endpoint in the profile; `plasma endpoints` lists them all. See
[docs/configuration.md](docs/configuration.md).

## Tools and permissions

The model can read, write and edit files inside the workspace, search with glob/grep, run shell
commands, fetch web pages, ask you multiple-choice questions, keep a todo list, remember durable
rules, load skills and delegate to subagents — plus the tools of connected MCP servers. Every
write, shell and MCP action is gated by the agent mode (manual, auto-edits, auto, plan); the
approval modal offers allow once (`y`), always allow (`a`) or deny (`n`/`Esc`). See
[docs/tools.md](docs/tools.md).

## Install

Per-user installers verify the archive's SHA-256 fail-closed and set the OS environment
(`PLASMA_HOME`, `PATH`; Windows User env + `WM_SETTINGCHANGE`; Unix rc block `# >>> plasma >>>`).
The installers also create a per-user **launcher with the Plasma icon** so Plasma can be started
from the desktop's app launcher — replaced, never duplicated, when the installer runs again:
Windows: Start Menu shortcut “Plasma” (target `<Root>\bin\plasma.exe`, icon `plasma.ico`);
Linux: `~/.local/share/applications/plasma.desktop` (opens Plasma in a terminal, icon installed
to `~/.local/share/icons/hicolor/256x256/apps/plasma.png`); macOS: `~/Applications/Plasma.app`
(opens Plasma in Terminal, icon `Plasma.icns`). The Unix installer accepts `--no-launcher` and
`--launcher-dir DIR`; the Windows installer accepts `-NoShortcut` and `-StartMenuDir <dir>` (see
the options below).

```powershell
# Windows 11 x64 (PowerShell)
irm https://raw.githubusercontent.com/dareljohnson/plasma/main/install.ps1 | iex
# or from a checkout with a local archive (x.y.z = the release version):
pwsh -NoProfile -File .\install.ps1 -Archive .\plasma-<x.y.z>-windows-x64.zip -Checksums .\SHA256SUMS.txt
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

## Demo

### User-POV video — the TUI builds a Python program

![Plasma user-POV video — the TUI creating game_of_life.py](docs/demo/plasma-pov.gif)

[▶ plasma-pov.mp4](docs/demo/plasma-pov.mp4) (18.8 s, 1280×720, full quality) — a real TUI session
(v0.2.45, `gpt-6-astra`, Windows 11): the banner, then the prompt “Create game_of_life.py: a
Conway’s Game of Life with argparse, RLE pattern loading and an ASCII board” is typed into the
prompt box. The agent globs the workspace, writes `game_of_life.py` behind the `Allow tool?` gate,
runs the tests behind another gate, adds `test_game_of_life.py`, runs them again and reports — the
turn ends with the “Thought for 45s, ran 2 shell commands, edited 2 files, searched 1 time” recap.

### Video walkthrough

Recorded from real CLI runs against the local kindi endpoint (frames render the captured output).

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
