# Layout

| Path | Contents |
|---|---|
| `main.blood`, `main_tests.blood` | CLI entry (`plasma.main`, `cli.Command`): flags, subcommands (`endpoints`, `update`, `skills`, `mcp`), print mode and the TUI start, and their tests |
| `src/cli/` | Config, endpoint presets and custom endpoints: `config` (resolution, global profile dir, saved keys/URLs), `endpoints` (`builtin_endpoints`, `[endpoints.<name>]`), tests |
| `src/core/` | Engine and TUI: `types`, `json_util`, `agent` (turn loop), `runtime` (wiring), `permission`, `checkpoint`, `session`, `compact` (auto-compaction), `context` (system prompt, PLASMA.md/AGENTS.md, git status), `memory`, `skills`, `mcp` (stdio client), `subagent` (`task` tool), `redact`, `report` / `feedback` (GitHub issues), `update` (self-update), `cost`, `clipboard`, `config_write` (TOML writing), `print_mode`, `tui_mode` (full-screen TUI), `tui_markdown` (markdown rendering), each with `*_tests.blood` |
| `src/providers/` | Wire protocols: `provider` (Anthropic Messages + OpenAI-compatible Chat Completions and Responses API, SSE streaming, retries, `/models`), scripted `provider_fake` (offline demo turns), tests |
| `src/tools/` | Tool registry and implementations: `tools` (specs, dispatch, ask/todo/memory/skill/task), `tool_fs` (read/write/edit/glob/grep), `tool_shell` (run_shell), `tool_web` (web_fetch), tests |
| `assets/` | Brand assets: pixel PLASMA wordmark with “written in Blood” (`plasma-wordmark.svg`), icon (`plasma-logo.svg`, `plasma-logo.png`, `plasma-logo-256.png`, `plasma.ico`, `plasma.icns`) and `make_icons.py`, which regenerates them from the same traced pixel geometry |
| `docs/` | Documentation: [TUI](tui.md), [Configuration](configuration.md), [Tools and permissions](tools.md), [Updating and releases](updating-and-releases.md), [Error reports](error-reports.md), [Performance log and crash log](logs.md), [Closing issues](closing-issues.md), this layout, and the recorded demo media under `docs/demo/` |
| `integrations/ollama/` | `ollama launch plasma` integration for Ollama (Go source, tests and steps) |
| `legal/` | Terms of Use, Privacy Policy (GDPR) and Data Usage Policy shipped in every release archive |
| `scripts/pty_smoke.py` | Cross-platform PTY smoke test of the TUI (`pywinpty` on Windows, stdlib `pty` elsewhere); records `docs/demo/tty-session.cast` |
| `install.ps1`, `install.sh` | Per-user installers for Windows and macOS/Linux: SHA-256-verified archive install, environment setup, the launcher with the Plasma icon, the policy opt-in |
| `package.blood`, `package.lock` | Blood manifest, capabilities/grants, pinned dependencies |
| `blood-lint.json` | Lint configuration |
| `.github/workflows/` | `ci.yml` (check/lint/test, README pills, CHANGELOG, build), `release.yml` (tag-triggered builds of the five targets, gated publish), `close-on-release.yml` (closes milestone issues when a release is published) |
| `CHANGELOG.md` | Every published release and the changes it shipped (Keep a Changelog format; a section per version is required by CI) |
| `README.md` | Project overview, install, launching from other tools, demo media, policies |
| `AGENTS.md` | Repository instructions for coding agents working on Plasma itself |
