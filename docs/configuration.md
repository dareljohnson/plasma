# Configuration

Plasma resolves its settings from command-line flags, environment variables, a project config and
a global profile — in that order of precedence (flag > environment > project > global > default).
Everything can also be set from the TUI's `/config` view ([Interactive TUI](tui.md)).

## Config files

| File | Location | Holds |
|---|---|---|
| Project config | `<workspace>/.plasma/config.toml` | per-workspace settings written by the TUI and its commands: `endpoint`, `model`, `permission_mode`, `thinking`, `max_turns`, plus custom endpoints (`[endpoints.<name>]`) and MCP servers (`[[mcp]]`) |
| Global profile | `%APPDATA%\plasma\config.toml` (Windows); `$XDG_CONFIG_HOME/plasma/config.toml` or `~/.config/plasma/config.toml` (macOS, Linux) | per-user settings: saved API keys (`[api_keys]`), saved API endpoint URLs (`[endpoint_urls]`), and any of the top-level keys as a default for every workspace. `permissions.txt` (remembered “always allow” choices) and `memory.md` (global memory) live next to it |

Top-level keys: `endpoint`, `provider`, `model`, `base_url`, `permission_mode`, `max_turns`,
`context_window`, `auto_compact`, `thinking`.

```toml
# .plasma/config.toml
endpoint = "ollama"
model = "qwen2.5-coder:7b"
permission_mode = "ask"
thinking = "off"
max_turns = 200
```

```toml
# global profile config.toml (%APPDATA%\plasma\config.toml on Windows)
[api_keys]
openrouter = "sk-or-…"

[endpoint_urls]
kindi = "http://127.0.0.1:9000/v1"
```

## Endpoints

An endpoint is a named way to reach a model: a wire protocol, a base URL, a key environment
variable and a model. `plasma endpoints` lists the built-in presets and any custom endpoints.

| Endpoint | `kind` | Base URL | Key variable | Notes |
|---|---|---|---|---|
| `openai` | `openai` | `https://api.openai.com/v1` | `OPENAI_API_KEY` | key required, model required |
| `openrouter` | `openai` | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | key required, model required |
| `kindi` | `openai` | `http://127.0.0.1:8093/v1` | `KINDI_API_KEY` | local; no key needed; model auto-picked from `/models` |
| `ollama` | `openai` | `http://127.0.0.1:11434/v1` | `OLLAMA_API_KEY` | local; no key needed; model auto-picked from `/models` |
| `anthropic` | `anthropic` | `https://api.anthropic.com` | `ANTHROPIC_API_KEY` | key required; default model `claude-sonnet-5-6` |

The wire protocol is `openai` (OpenAI-compatible Chat Completions), `anthropic` (Anthropic Messages
API) or `fake` (scripted offline turns used by demos and the PTY smoke). The OpenAI-compatible
provider falls back to the Responses API when a reasoning model rejects `reasoning_effort` together
with tools.

### Custom endpoints

Add `[endpoints.<name>]` to the project or global config to add an endpoint or override a built-in
one (a project entry overrides a global entry, which overrides the built-in with the same name):

```toml
[endpoints.local-qwen]
kind = "openai"             # openai (default) or anthropic
base_url = "http://127.0.0.1:8000/v1"
api_key_env = "QWEN_KEY"    # optional; when set a key is required
model = "qwen2.5-coder"     # optional; pinned model for this endpoint
auto_model = true           # optional; pick the first model from /models when none is set
```

Select one with `--endpoint local-qwen`, `PLASMA_ENDPOINT=local-qwen` or `/endpoint local-qwen` in
the TUI (the `/endpoint` picker dialog lists the built-in presets).

### Endpoint selection

`--endpoint` > `PLASMA_ENDPOINT` > project `endpoint` > global `endpoint` > inferred from the
environment: `ANTHROPIC_API_KEY` → `anthropic`; `OPENAI_BASE_URL` → `openai`; `OLLAMA_HOST` →
`ollama`; `ANTHROPIC_BASE_URL` → `anthropic`; otherwise `openai`.

### API keys

The key for the chosen endpoint is resolved as: the endpoint's key environment variable (e.g.
`OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`) → `ANTHROPIC_AUTH_TOKEN` for the
Anthropic protocol → the key saved in the profile under `[api_keys] <endpoint>`.

- `/config` → **API key** row → type or paste a key → Enter saves it in the profile
  (`[api_keys]`) for the current endpoint. The row shows `set (saved)`, `set (session only)`,
  `set (environment)` or `not set`.
- `/key <value>` sets a key for this session only (kept in memory, never written to disk); the
  session key is kept across endpoint switches.
- `/key --save <value>` also saves the key in the profile (`[api_keys]`) for the current endpoint
  — the same place the `/config` row writes (#239).
- In the `/key` dialog Enter keeps the key for the session only and `Ctrl+S` saves it in the
  profile; the `/model` view's API key row works the same way.
- `/key clear` removes the saved profile key for the endpoint (and the session key).
- An endpoint launched through a base-URL environment variable (`OPENAI_BASE_URL`,
  `ANTHROPIC_BASE_URL`) does not require a key.

### Base URL precedence

`--base-url` > `PLASMA_BASE_URL` > `base_url` in the project config > `base_url` in the global
config > launcher environment (`ANTHROPIC_BASE_URL` for the Anthropic protocol; `OLLAMA_HOST` for
the `ollama` endpoint when `OPENAI_BASE_URL` is not set; `OPENAI_BASE_URL` otherwise) > the URL
saved in the profile under `[endpoint_urls] <endpoint>` > the endpoint's own URL.

### Setting the API endpoint URL from the TUI

`/config` → **API endpoint** row shows the current endpoint's base URL (e.g. kindi's
`http://127.0.0.1:8093/v1`) and Enter opens an edit line:

- a URL (`http://…` or `https://…`) is applied to the current endpoint and saved in the profile
  `config.toml` as `[endpoint_urls] <endpoint> = "<url>"`, so it survives endpoint switches and
  restarts;
- an empty value, or the endpoint's own default URL, removes the saved override and returns the
  endpoint to its default;
- a value that does not start with `http://` or `https://` is rejected with a message and nothing
  is saved.

Typical use: `kindi` or `ollama` running on a different port or host, or pointing `openrouter` /
`openai` at a proxy.

### Provider, model, permission mode, thinking

| Setting | Precedence (highest first) | Values |
|---|---|---|
| Wire protocol (`provider`) | `--provider` > `PLASMA_PROVIDER` > project/global `provider` > the endpoint's `kind` | `openai`, `anthropic`, `fake` |
| Model | `--model` > `PLASMA_MODEL` > project `model` > global `model` > `OPENAI_MODEL` (OpenAI protocol) > the endpoint's model | a model id; `kindi` and `ollama` pick the first model from `/models` when none is set |
| Permission mode | `--permission-mode` > `PLASMA_PERMISSION_MODE` > project/global `permission_mode` > `ask` | `ask` (manual), `accept-edits` (auto-edits), `yolo` (auto), `plan` |
| Thinking | `--thinking` > `PLASMA_THINKING` > project/global `thinking` > `off` | `off`, `low`, `medium`, `high`, `max` (aliases: `none`/`disabled`, `think`, `think-hard`, `ultrathink`, `xhigh`) |
| Max turns | `--max-turns` > `PLASMA_MAX_TURNS` > project/global `max_turns` > `200` | model turns allowed per prompt |
| Context window | `PLASMA_CONTEXT_WINDOW` > project/global `context_window` > the model family default | tokens; the transcript is compacted automatically as it approaches this size. The default is `200000` for Claude models (`claude…`), `1000000` for Gemini models (`gemini…`) and `128000` otherwise |
| Auto-compact | `PLASMA_AUTO_COMPACT` > project/global `auto_compact` > `true` | `true`/`false`; compact the transcript automatically when it approaches the context window (a manual `/compact` always works). `PLASMA_AUTO_COMPACT=0` (or `off`/`false`/`no`) turns only the automatic trigger off |

In the TUI: `/model`, `/mode`, `/think` and `/max-turns` edit and persist these to
`.plasma/config.toml`; Shift+Tab and the Agent mode row only cycle the live mode. See
[Tools and permissions](tools.md) for what each permission mode allows.

## Environment variables

| Variable | Purpose |
|---|---|
| `PLASMA_ENDPOINT`, `PLASMA_PROVIDER`, `PLASMA_MODEL`, `PLASMA_BASE_URL` | Choose the endpoint, wire protocol, model and base URL |
| `PLASMA_PERMISSION_MODE`, `PLASMA_THINKING`, `PLASMA_MAX_TURNS`, `PLASMA_CONTEXT_WINDOW` | Agent mode, thinking level, turn budget, context window |
| `PLASMA_AUTO_COMPACT` | `0` turns the automatic context compaction off (manual `/compact` still works) |
| `PLASMA_BACKGROUND_LIMIT` | concurrent background agents (1–12, default 3); read at TUI startup |
| `PLASMA_BACKGROUND_TURNS` | model turn budget per background agent (1–2000, default 200); read at TUI startup |
| `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` | OpenAI-compatible endpoint (the Ollama/Qwen launch pattern) |
| `OPENROUTER_API_KEY`, `KINDI_API_KEY`, `OLLAMA_API_KEY` | Endpoint key variables |
| `OLLAMA_HOST` | Infers the `ollama` endpoint and `http://<host>/v1` base URL |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL` | Anthropic endpoint and Anthropic-compatible proxies |
| `PLASMA_AUTO_UPDATE` | `0` disables the startup auto-update |
| `PLASMA_UPDATE_REPO`, `PLASMA_GITHUB_API` | Override the release source (repo, API base) |
| `PLASMA_UPDATE_POLL_SECONDS` | How often the idle TUI polls for a newer release (default 900 s; `0` turns polling off) |
| `PLASMA_AUTO_UPDATE` | `0` turns the startup auto-update and the TUI release polling off |
| `GITHUB_TOKEN`, `PLASMA_GITHUB_TOKEN`, `PLASMA_GITHUB_REPO` | Token and repo used to create error-report and feedback issues |
| `PLASMA_REPORT_ERRORS` | `0` turns automatic error reports off |
| `PLASMA_PERF_LOG` | `0` turns the local performance log off (`perf-<day>.jsonl`) |
| `PLASMA_LOG_DIR` | directory of the local logs (default `<global dir>/logs`; crash logs and the perf log) |
| `PLASMA_PRICE_INPUT`, `PLASMA_PRICE_OUTPUT` | `/cost` prices in USD per 1M tokens for models without a built-in price |

## Instructions, memory and skills

- **Instructions** — the nearest `PLASMA.md` and `AGENTS.md` found from the workspace upwards are
  added to the system prompt as project and workspace instructions, together with the git branch
  and status. The base prompt also tells the model to keep scratch experiments in the OS temp
  directory (its path is added to the prompt) and to write final artifacts only where the user
  says — asking first when unsure (#228).
- **Memory** — durable rules the agent should retain: project memory in
  `<workspace>/.plasma/memory.md`, global memory in `<global dir>/memory.md`. The `memory` tool
  (`list`, `add`, `remove`) writes them when the user asks the agent to remember a rule; the
  remembered rules and the discovered skills are added to the system prompt. `/memory` shows the
  rules.
- **Skills** — Claude-compatible skills (`SKILL.md` in a directory per skill) discovered in
  `<workspace>/.plasma/skills`, `<workspace>/.claude/skills` and `~/.claude/skills`. The `skill`
  tool loads one by name and `/skills` lists them.

  Install a skill from the TUI prompt or the CLI:

  ```
  /skills install anthropics/skills:skills/pdf        one skill from a GitHub repository
  /skills install anthropics/skills --skill frontend-design   one skill selected by name
  /skills install anthropics/skills                   every skill (SKILL.md) in the repository
  /skills install owner/repo@v1.2:skills/pdf          a branch, tag or commit (@ref)
  /skills install https://github.com/owner/repo/tree/main/skills/pdf   github.com URL form
  /skills install ./my-skill                           a local skill directory
  /skills install blood                                the official Blood skill
  plasma skills install anthropics/skills:skills/pdf --user    the same from the CLI
  plasma skills install https://github.com/anthropics/skills --skill frontend-design
  ```

  `add` is accepted for `install` (`/skills add <source> --skill <name>`), like `npx skills add`.

  | Source | Meaning |
  |---|---|
  | `owner/repo` | GitHub repository's default branch; every directory holding a `SKILL.md` is installed |
  | `owner/repo@ref` | a branch, tag or commit (default `HEAD`) |
  | `owner/repo:subdir` (or `owner/repo/subdir`) | only the skills under that repository directory |
  | `--skill <name>` | only the skill whose directory or frontmatter `name` is `<name>` |
  | `https://github.com/owner/repo[/tree/<ref>[/<subdir>]]` | the URL form of the same |
  | a local directory | a single skill directory with a valid `SKILL.md` |
  | `blood` | the official Blood skill from `anomalyco/blood` (git clone) |

  Repository sources download the repository archive from GitHub, extract it with `tar` and
  install each skill into `<workspace>/.claude/skills/<name>/`; `--user` (or `--scope user`)
  installs into `~/.claude/skills/<name>/` instead, and `--force` overwrites an existing copy.
  A repository holding plugin-style skills (`.claude-plugin` plugin repos, `skills/*/SKILL.md`)
  works the same way — every `SKILL.md` found is a skill.

## MCP servers

MCP servers are configured with `[[mcp]]` tables in the project or global config — or added from
the TUI prompt with `/mcp add` and removed with `/mcp remove <name>`.

### Adding a server from the prompt

```
/mcp add <name> <command> [args...]                                  a local stdio server
/mcp add --transport http <name> <http(s)://url>                     a remote Streamable HTTP server
/mcp add --scope user producthunt https://mcp.producthunt.com/mcp    saved in the user profile
/mcp add --header "Authorization: Bearer <token>" api https://host/mcp   with an auth header
```

| Option | Meaning |
|---|---|
| `--transport stdio\|http` | how Plasma talks to the server; a target that starts with `http://` or `https://` is taken as `http` even without the flag |
| `--scope project\|user` | where the entry is saved: `project` (default, `<workspace>/.plasma/config.toml`) or `user` (the global profile `config.toml`; `global` and `local` are accepted as aliases) |
| `--header "Name: Value"` | extra HTTP header for the http transport, repeatable |

Options may come before or after the name, and values with spaces go in double quotes. `/mcp`
shows the status of every server (connected with its tool count, or the failure reason) and the
newly added server's tools become available to the model right away.

### Config file format

```toml
# a stdio server (the default transport)
[[mcp]]
name = "fetch"
command = "npx"
args = ["-y", "@modelcontextprotocol/server-fetch"]

# a remote Streamable HTTP server
[[mcp]]
name = "producthunt"
transport = "http"
url = "https://mcp.producthunt.com/mcp"
headers = ["Authorization: Bearer <token>"]   # optional
```

### Transports

- **stdio** — Plasma spawns the command and speaks newline-delimited JSON-RPC over its
  stdin/stdout; a short session runs the handshake and the tool call, then the child is closed.
- **Streamable HTTP** — Plasma POSTs JSON-RPC to the `url` with
  `Accept: application/json, text/event-stream` and `MCP-Protocol-Version: 2025-06-18`; the server
  answers with JSON or an SSE stream carrying the response, and the `Mcp-Session-Id` it returns on
  `initialize` is sent on later requests. Extra `headers` (e.g. an `Authorization` token) ride on
  every request.

Each server's tools are offered to the model as `mcp__<server>__<tool>` alongside the built-in
tools and are gated like edits (mutating). A server that fails to start or answers with an HTTP
error is shown as failed in `/mcp` (and `plasma mcp list`) with the reason, without aborting the
run.

## Command line

`plasma [OPTIONS] [COMMAND]...`

| Option | Meaning |
|---|---|
| `-p`, `--print <PROMPT>` | run one prompt non-interactively and print the result (`--output-format text\|json`) |
| `--endpoint <NAME>` | endpoint preset or custom endpoint |
| `--provider <KIND>` | wire protocol: `openai`, `anthropic` or `fake` |
| `--model <MODEL>`, `--base-url <URL>` | model id and provider base URL |
| `--cwd <DIR>` | workspace directory (default: current directory) |
| `--permission-mode <MODE>` | `ask`, `accept-edits`, `yolo` or `plan` |
| `--resume <ID>` | resume a session by id or `latest` |
| `--max-turns <N>`, `--thinking <LEVEL>` | turn budget and thinking level |
| `--check`, `--force`, `--user`, `--skill <NAME>` | with `update`: report only; with `skills install`: overwrite an existing skill / install into `~/.claude/skills` / install only the skill named `NAME` |
| `--last <N>` | with `perf`: how many recent turns to summarise (default 10) |

Subcommands: `plasma endpoints`, `plasma update [--check]`, `plasma skills list`,
`plasma skills install <dir | owner/repo[@ref][:subdir] | github.com URL | blood> [--skill <name>] [--force] [--user]` (`add` is accepted for `install`),
`plasma mcp list`, `plasma perf [--last N]` (the local performance log — see [Performance log and crash log](logs.md)).
