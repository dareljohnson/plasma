# Plasma

![Plasma](assets/plasma-wordmark.svg)

An AI coding agent harness written in [Blood](https://github.com/anomalyco/blood) — a terminal agent in the
class of Claude Code and GitHub Copilot CLI. It streams responses from an LLM, calls tools against your
workspace (read/write/edit/search files, run shell commands, fetch web pages, spawn subagents, call MCP
server tools), gates risky actions behind approval, and persists sessions.

Runs on Windows 11, macOS (15+, Apple Silicon) and Linux (x64, arm64).

> Status: under active construction (v0.1.0). The provider layer (Anthropic + OpenAI-compatible), agent loop,
> workspace tools (read/write/edit/glob/grep, shell, web_fetch, ask_user_question, todo_write), permission gate,
> checkpoints, sessions, secret/PII redaction, endpoint presets and CLI/config are implemented and tested.
> The TUI, print mode wiring, context/memory/skills/compaction, subagent, MCP client, installers and updater are
> still in progress; see the feature spec for requirements, plan and validation.

## Layout

| Path | Contents |
|---|---|
| `main.blood`, `main_tests.blood` | CLI entry (`plasma.main`, `cli.Command`) and its tests |
| `src/cli/` | Config/endpoint resolution (`config`, `endpoints`) and their tests |
| `src/core/` | Domain types and engine: `types`, `json_util`, `agent`, `permission`, `checkpoint`, `session`, `redact` (+ `*_tests.blood`) |
| `src/providers/` | Wire protocols (`provider`: Anthropic + OpenAI-compatible SSE, retries, `/models`), scripted `provider_fake`, tests |
| `src/tools/` | Tool registry and implementations: `tools` (specs, ask/todo), `tool_fs`, `tool_shell`, `tool_web`, tests |
| `assets/` | Logo (SVG, PNG, Windows ICO) and `make_icons.py` |
| `package.blood`, `package.lock` | Blood manifest, capabilities/grants, pinned dependencies |
| `blood-lint.json` | Lint configuration |

## License

GNU Affero General Public License v3.0 (AGPL-3.0) — see [LICENSE](LICENSE).
