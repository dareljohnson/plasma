# Plasma

![Plasma](assets/plasma-wordmark.svg)

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![Release v0.2.37](https://img.shields.io/badge/release-v0.2.37-lightgrey.svg)](https://github.com/dareljohnson/plasma/releases/tag/v0.2.37)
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
| [Changelog](CHANGELOG.md) | Every published release and the changes it shipped (newest first) |
| [Layout](docs/layout.md) | Repository layout: where the CLI, engine, providers, tools, assets and build files live |
| [Updating and releases](docs/updating-and-releases.md) | `plasma update`, automatic update delivery, the release gate, grouping PRs and builds into a release, release numbers |
| [Error reports](docs/error-reports.md) | Automatic GitHub issue reports when Plasma fails (PC info, redaction, tokens) |
| [Closing issues when a release completes](docs/closing-issues.md) | How publishing a release closes its milestone issues and closing PR references |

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
