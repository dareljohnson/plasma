# Tools and permissions

Plasma offers the model a fixed set of built-in tools that act on the workspace, plus the tools of
every connected MCP server. Each tool call is gated by the permission mode and, when it needs
approval, shown in the approval modal.

## Built-in tools

| Tool | Class | What it does |
|---|---|---|
| `read_file` | read-only | read a text file inside the workspace and return numbered lines; `offset` (1-based line) and `limit` (default 2000) page through large files |
| `write_file` | mutating | create or overwrite a file inside the workspace, creating parent directories |
| `edit_file` | mutating | replace an exact string in a workspace file; `old_string` must occur exactly once unless `replace_all` is true |
| `glob` | read-only | find files by glob pattern (e.g. `**/*.ts`, `*.md`), honouring `.gitignore`; returns workspace-relative paths sorted by path |
| `grep` | read-only | search file contents with a regular expression inside the workspace; returns `path:line: text` matches, skips binary files, supports `path`, `glob` and `ignore_case`; time- and size-bounded |
| `run_shell` | shell | run a command in the workspace (`cmd.exe` on Windows, `/bin/sh` elsewhere) and return its exit status and combined output; `description` is shown to the user as the activity heading, `timeout_ms` defaults to 120000 (max 600000). In the interactive TUI `run_in_background: true` starts a **background shell** (see below) |
| `web_fetch` | read-only | fetch an http(s) URL and return its visible text (HTML is converted to text); `max_chars` defaults to 50000, capped at 200000 |
| `ask_user_question` | read-only | ask the user a multiple-choice question (short header, question, 2-4 options with label and description, optional `multi_select`); opens the ask modal |
| `todo_write` | read-only | replace the task list shown to the user; each item has `content` and a status of `pending`, `in_progress` or `completed` |
| `memory` | mutating (except `list`) | remember a durable rule: `action` `list`, `add` (with `text`) or `remove` (with 1-based `index`); `scope` `project` (default, `<workspace>/.plasma/memory.md`) or `global` (`<global dir>/memory.md`) |
| `skill` | read-only | load a Claude-compatible skill by `name` from `.plasma/skills`, `.claude/skills` or `~/.claude/skills`; returns the skill body and its directory |
| `task` | read-only | delegate a self-contained task to a subagent with a fresh context (same workspace tools, no nesting, 20 turns); returns the subagent's final report |

Tools of connected MCP servers appear as `mcp__<server>__<tool>` and are classed as mutating —
external servers can do anything.

## Background shells

In the interactive TUI, `run_shell` with `"run_in_background": true` starts the command detached
and returns at once with a shell id — `Shell #2 started in the background. Use /shells 2 to read
its output or /shells kill 2 to stop it.` — so the agent can start long-running commands
(servers, builds, watchers) and keep working. The command still goes through the permission gate
first, exactly like a foreground `run_shell`.

- stdout and stderr are merged and captured while the shell runs (64 KiB per shell; output past
  the cap is dropped and shown as truncated). `/shells <id>` shows the last 200 lines at any time.
- When the shell exits, times out or is killed, a notice is posted in the transcript:
  `shell: #2 exited (exit 0) after 42s — /shells 2`.
- At most 8 background shells run (or wait) at once; further requests are refused with an error
  the model sees. The registry keeps 64 shells.
- The timeout (`timeout_ms`, default 120 s, max 600 s) still applies: a shell that outlives it is
  aborted and reported as `timed out (limit Ns)`.
- Exiting Plasma terminates the session's running shells (the whole process group / process
  tree) — nothing keeps running in the background.
- Background *agents* (`/background`, `task` with `run_in_background`) stay shell-less; background
  shells belong to the interactive session and the foreground agent. Print mode does not support
  `run_in_background` — the model gets an error saying it is only available in the interactive TUI.

## Workspace sandbox

File tools resolve paths inside the workspace (following symlinks lexically) and reject anything
that escapes it, e.g. `read_file: '../x' is outside the workspace`. `run_shell` runs in the
workspace directory and is always gated as a shell action.

## Permission modes

The mode is shown in the status bar and cycled with Shift+Tab (manual → auto-edits → auto → plan);
set it with `/mode <name>`, `--permission-mode`, `PLASMA_PERMISSION_MODE` or `permission_mode` in
the config.

| Mode (CLI / config) | TUI label | Read-only tools | Mutating tools (`write_file`, `edit_file`, `memory` write, MCP tools) | `run_shell` |
|---|---|---|---|---|
| `ask` | manual | run | ask | ask |
| `accept-edits` | auto-edits | run | run | ask |
| `yolo` | auto | run | run | run |
| `plan` | plan | run | denied — “plan mode: … is disabled; present a plan instead of changing anything” | denied |

In `ask` and `accept-edits`, a tool call that matches an earlier “always allow” choice runs without
asking.

## The approval modal

When a tool call needs approval the TUI shows the tool name, the action summary and three choices:

| Key | Decision |
|---|---|
| `y` | allow once |
| `a` | always allow — remembered for the rest of the session and across sessions in the global profile's `permissions.txt` (keyed by tool and target: path, command or memory scope) |
| `n` or `Esc` | deny (the model receives the denial and can continue) |

The ask modal for `ask_user_question` is answered with the option number (`1`-`9`); `Esc` or `0`
cancels.

## Secrets and PII

Secrets and PII patterns are masked with `[REDACTED:*]` in everything Plasma persists or sends as a
report: session files (`.plasma/sessions/*.jsonl`), memory entries, error reports and feedback.
The redactor covers `password`/`secret`-style assignments (`password=…`, `client_secret: …`),
known token prefixes (`sk-`, `sk-ant-`, `ghp_`, `gho_`, `ghu_`, `ghs_`, `github_pat_`,
`xoxb-`/`xoxp-`, `AKIA…`, `eyJ…`), PEM private-key blocks, `Bearer`/`Basic` credentials and email
addresses. The model still receives the real text it needs to work on.
