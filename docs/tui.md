# Interactive TUI

Running `plasma` with no arguments starts the full-screen terminal UI; use print mode
(`plasma -p "..."`) for scripts and pipes. The TUI opens even when nothing is configured yet — the
startup banner (the Plasma wordmark with “written in Blood”, the alpha notice and usage hints)
points at `/config`, where endpoint, API endpoint URL, model, API key, agent mode and thinking
level can all be set from inside the app.

At the end of the startup transcript Plasma prints a `loaded:` summary of what this session has
loaded — instructions (`PLASMA.md`, `AGENTS.md`), memory rules (project + global), skills, MCP
servers (connected / failed and the MCP tools they expose), the total tool count and the agents
(the `task` subagent plus the background worker limit, `PLASMA_BACKGROUND_LIMIT`):

```text
loaded: 2 instructions (PLASMA.md, AGENTS.md) · 5 memory rules · 3 skills (debug-and-fix, ui-ux-pro-max, frontend-design) · 2 MCP servers (1 connected, 1 failed · 4 tools) · 12 tools · agents: task subagent, 3 background workers
warning: MCP server 'broken' failed: could not start 'nope'
```

Failed MCP servers get their own `warning:` line (warn colour) with the failure detail. The
summary is built from the already-loaded runtime state — no extra model call, no MCP handshake
— and `/status` prints it again on demand, reflecting the live runtime (servers added with
`/mcp add`, skills installed with `/skills install`, the workspace after `/cd`).

Any number of Plasma terminals can run side by side, like other coding-agent CLIs. A launch within
2.5 seconds of the previous one is treated as a double-click on the Start icon and ignored
(`plasma: a Plasma window was just opened — wait a moment and run plasma again to open another
terminal`); the launch time is kept in `<global dir>/plasma.lock`. `/restart` clears the stamp first,
so the relaunched window is always admitted (#221, #238). `plasma -p` and the other subcommands are
not affected.

## Keys

| Key | Action |
|---|---|
| `Enter` | submit the prompt (or run the highlighted slash command) |
| `Tab` | complete the slash command in the prompt |
| `Up` / `Down` | move through the slash-command list while it is shown, otherwise through the prompt history |
| `Left` / `Right` | move the cursor in the prompt |
| `Esc` | while a turn is running: interrupt it (the turn ends as `cancelled`, the prompt stays editable — with the command list open the first `Esc` only dismisses the list); otherwise dismiss the command list, or clear the prompt and any transcript selection |
| `Shift+Tab` | cycle the agent mode: manual → auto-edits → auto → plan |
| `PageUp` / `PageDown` | scroll the transcript one window up / down |
| `End` / `Ctrl+End` | after scrolling up: jump straight to the end of the transcript and follow the tail again; at the tail it moves the prompt cursor to the end of the input (the status bar shows `↑ scrolled` while scrolled up) |
| `Home` / `Ctrl+Home` | after scrolling up: jump to the top of the transcript; at the tail it moves the prompt cursor to the start of the input |
| mouse wheel | scroll the transcript; the view follows the tail again at the bottom |
| drag on the transcript | select text — copied to the OS clipboard on release; drag the scrollbar to jump |
| `Ctrl+C` | copy the selected transcript text; with no selection the first press only asks to press again — a second `Ctrl+C` in a row quits (any other key cancels) |
| `Ctrl+V` | attach a clipboard image (or copied image files) to the next prompt, else insert clipboard text; right-click / middle-click in the prompt area does the same |
| bracketed paste | insert pasted text into the prompt or the focused dialog edit field |

The bordered prompt box shows the blinking input cursor; long input hard-wraps and the box grows
up to 3 lines. Typing `/` opens the command list above the prompt (Up/Down to move, Tab to
complete, Enter to run the highlighted command).

## Slash commands

Discovered skills appear alongside built-ins — listed first, so typing `/` shows them above
the built-ins (the menu window shows eight rows; Up/Down scrolls through the rest). Narrow by
prefix, and use Tab to complete or Enter to submit. For example, `/debug-and-fix "login fails" --base develop --env dev`
loads the skill and sends its instructions and the invocation as a normal agent turn, not a shell command.
Built-ins and aliases take precedence over skills of the same name. Skill commands use letters (ASCII),
digits, dots, underscores and hyphens. The list refreshes at startup, on workspace changes and after
`/skills install`. Run `/skills` to refresh after external changes.

`/help` opens the full list in a scrollable dialog (the same catalogue the `/` list shows).

| Command | Arguments | What it does |
|---|---|---|
| `/help` | | this list |
| `/config` | | the configuration view: Endpoint, API endpoint, Model, API key, Agent mode, Thinking, Close |
| `/status` | | what Plasma loaded for this session: instructions, memory rules, skills, MCP servers, tools and agents (the startup `loaded:` line) |
| `/endpoint` | `[name]` | pick an endpoint (dialog) or switch to one by name: `openai`, `openrouter`, `kindi`, `ollama`, `anthropic` or a custom endpoint |
| `/mode` | `[manual\|auto-edits\|auto\|plan]` | pick or change the agent mode (`ask`, `accept-edits`, `yolo` are accepted too); saved to `.plasma/config.toml` |
| `/think` | `[off\|low\|medium\|high\|max]` | reasoning effort for models that support thinking; saved to `.plasma/config.toml` |
| `/max-turns` | `[N]` | model turns allowed per prompt (default 200); saved to `.plasma/config.toml` |
| `/model` | `[name]` | pick a model from the endpoint's `/models` list or set one by name; saved to `.plasma/config.toml` |
| `/key` | `[--save] [value\|clear]` | set the API key for this session (kept in memory); `--save <value>` also stores it in the profile (`[api_keys]`) for the endpoint; `/key clear` removes the key saved in the profile for the endpoint and the session key |
| `/paste-image` | | attach an image from the clipboard to the next prompt |
| `/copy-image` | `[n]` | copy an attached image back to the clipboard |
| `/copy` | | copy the transcript to the clipboard |
| `/copy-mode` | | select transcript lines with Up/Down from the keyboard and copy them — Enter copies, Esc cancels |
| `/mcp` | `add [--transport stdio\|http] [--scope project\|user] [--header "Name: Value"] <name> <command> [args...]` · `add <name> <http(s)://url>` · `remove <name>` | MCP servers: status dialog, add a local stdio server or a remote Streamable HTTP server (saved to `.plasma/config.toml`, or the user profile with `--scope user`), remove |
| `/memory` | | remembered rules (dialog) |
| `/background` | `<prompt>` | start an independent background agent (a skill invocation like `/background /audit .` is supported); see [Background agents](#background-agents) |
| `/tasks` | `[id\|cancel id\|retry id\|clear\|history]` | background agents: live dashboard when idle (Up/Down select, Enter details, `c` cancels, `r` retries, Esc closes), or a report / control command by id |
| `/shells` | `[id\|kill id\|clear]` | background shells (`run_shell` with `run_in_background`): `list` running and finished shells with their status, output and exit; `/shells <id>` shows the last lines of its output; `/shells kill <id>` stops it; `/shells clear` drops finished ones |
| `/skills` | `[install\|add <source> [--skill <name>] [--force] [--user]]` | discovered skills (dialog); `/skills install owner/repo[:subdir]`, a github.com URL, a local directory or `blood` installs skills; `--skill <name>` picks one skill by name (see [Configuration](configuration.md#instructions-memory-and-skills)) |
| `/clear` | | clear the transcript and start a new session |
| `/compact` | `[instructions]` | summarize the conversation now to free context — all but the last six messages — optionally focused by instructions (e.g. `/compact keep the parser decisions`) |
| `/sessions` | | saved sessions — Up/Down select, Enter resumes the highlighted one |
| `/resume` | `[id\|latest]` | resume a saved session by id or latest (opens the sessions list without an argument) |
| `/cd` | `[path]` | change the workspace directory (a dialog of similar directories opens without a path or when it is not found) |
| `/cost` | | token usage and estimated cost so far (dialog) |
| `/perf` | `[N]` | performance log: the last N turns (default 10) with TTFT, tokens/s, tools and compactions (dialog) — see [Performance log and crash log](logs.md) |
| `/update` | | check for a newer release and update Plasma now — the status bar shows `updating...` and each stage (checking, downloading, verifying, installing) is printed in the transcript as it happens — then `/restart` to use it |
| `/restart` | | restart Plasma — show `restarting plasma...`, close the TUI, relaunch the app with the same arguments and resume this session |
| `/feedback` | `<message>` | send feedback to the Plasma developer (GitHub issue; without a token a saved copy and a prefilled issue page opened in the browser); the latest crash log is attached when one exists, and with no message the crash log is sent alone |
| `/quit`, `/exit` | | leave Plasma |

### Context compaction

When the conversation approaches the model's context window Plasma compacts it automatically.
Between model requests — never mid-stream — it summarizes all but the last six messages
through a tools-free model call and continues with the summary plus the recent messages. The
kept tail is extended back over leading tool results, so a tool output is never left without the
assistant message that made its call (providers reject an orphaned tool result). The
prompt-size pressure is the larger of a chars/4 estimate and the provider-reported usage of
the last response; compaction triggers when that plus a 20 % reserve exceeds the context
window. The transcript shows a notice such as
`✻ compacted conversation: 18 → 7 messages (~24k → ~6k tokens, 1.2s)` and the perf log records
a `compaction` event. `/compact [instructions]` compacts on demand; the instructions focus the
summary. Turn the automatic trigger off with `auto_compact = false` in config.toml or
`PLASMA_AUTO_COMPACT=0` (see [Configuration](configuration.md)).

## Dialogs

- **`/config`** — the configuration view (see the next section).
- **`/model`** — the models reported by the endpoint's `GET /models` (the current one marked
  `(current)`), a `type another model name` row and an `API key` row (session only). Up/Down pick,
  Enter applies, Esc closes.
- **Pickers** (`/endpoint`, `/think`, `/mode` without an argument; `/sessions`; the `/cd`
  navigator) — Up/Down moves the highlighted `> ` row, Enter applies, Esc closes.
- **`/key` dialog** — type or paste the key; `Enter` sets it for the session only, `Ctrl+S`
  saves it in the profile for this endpoint (`[api_keys]`), `Esc` cancels. The dialog shows the
  endpoint's key environment variable.
- **Read-only dialogs** (`/help`, `/mcp`, `/memory`, `/skills`, `/cost`) — Up/Down scroll one row,
  PageUp/PageDown a window, Esc closes.
- **Approval modal** — when a tool needs permission: `y` allow once, `a` always allow (remembered
  across sessions in the global profile's `permissions.txt`), `n` or `Esc` deny.
- **Ask modal** — the `ask_user_question` tool: press the number of an option, `Esc` / `0`
  cancels.
- **Update ready dialog** — when a background poll installed a newer release and the session is
  idle: `Enter` restarts Plasma into the new binary (same as `/restart`), `Esc` keeps working
  (the status bar keeps `update ready vX.Y.Z · /restart`; the dialog is not shown again this
  session).

Dialogs widen with the terminal: up to 120 columns with a 2-column margin on wide terminals, so
the longer slash-command rows (for example in `/help`, `/mcp` and `/cost`) stay readable, and
they shrink to fit small terminals (#229).

## The `/config` view

| Row | Enter |
|---|---|
| Endpoint | cycle to the next endpoint preset (openai → openrouter → kindi → ollama → anthropic → openai); saved to `.plasma/config.toml` |
| API endpoint | edit the base URL of the current endpoint — e.g. a kindi or ollama server on another port; saved in the profile (`[endpoint_urls]`), an empty value resets to the endpoint's own URL |
| Model | type a model name; saved to `.plasma/config.toml` |
| API key | type or paste a key; Enter saves it in the profile (`[api_keys]`) for the endpoint. The row shows `set (saved)`, `set (session only)`, `set (environment)` or `not set` |
| Agent mode | cycle the mode (same as Shift+Tab; the status bar changes, `/mode <name>` persists it) |
| Thinking | cycle the thinking level off → low → medium → high → max → off; saved to `.plasma/config.toml` |
| Close | close the view |

The **API endpoint** row validates the value: it must start with `http://` or `https://`. A URL
equal to the endpoint's built-in default (or an empty value) removes the saved override and
returns the endpoint to its default URL. A paste into any edit line (Ctrl+V, terminal paste) fills
that line.

## Where settings are saved

| Setting | Persisted in |
|---|---|
| Endpoint, model, permission mode (via `/mode`), thinking, max turns | `<workspace>/.plasma/config.toml` |
| API key entered on the `/config` → API key row | `[api_keys]` in the global profile `config.toml` — `%APPDATA%\plasma\config.toml` (Windows), `$XDG_CONFIG_HOME/plasma/config.toml` or `~/.config/plasma/config.toml` (macOS, Linux) |
| `/key <value>` (without `--save`), Enter in the `/key` dialog and the `/model` view's Enter on its API key row | session memory only — never written to disk |
| `/key --save <value>`, Ctrl+S in the `/key` dialog or the `/model` view's API key row (same as the `/config` → API key row) | `[api_keys]` in the global profile `config.toml` (#239) |
| API endpoint (base URL) set on the `/config` → API endpoint row | `[endpoint_urls]` in the global profile `config.toml` |
| “Always allow” tool permissions | `<global dir>/permissions.txt` |
| MCP servers added with `/mcp add` | `[[mcp]]` in `<workspace>/.plasma/config.toml`, or in the global profile `config.toml` with `--scope user` |
| Sessions | `<workspace>/.plasma/sessions/<id>.jsonl` |
| Project memory / global memory | `<workspace>/.plasma/memory.md` / `<global dir>/memory.md` |

An API key or API endpoint URL saved in the profile is used on the next start and on endpoint
switches; the endpoint's environment variable (or `--base-url`, `PLASMA_BASE_URL`, `base_url` in a
config file, `OPENAI_BASE_URL` / `OLLAMA_HOST` / `ANTHROPIC_BASE_URL`) still takes precedence. See
[Configuration](configuration.md) for the full precedence rules.

## Sessions

Every turn is saved to a session file. `/sessions` (and `/resume` without an argument) opens the
sessions picker: the live session is marked `(current)`, Up/Down moves the highlight and Enter
resumes the highlighted session, replaying its messages into the transcript and restoring its
token usage. `/resume <id>` and `/resume latest` resume by id or the newest other saved session.
`/clear` clears the transcript and starts a new session. `plasma --resume <id|latest>` resumes one
at startup.

## Images

Images go into the prompt as attachments (the prompt line shows `[N image]` / `[N images]`) and
are sent to vision-capable models as image parts. Every way to attach one (#234):

| How | What it reads |
|---|---|
| `Ctrl+V`, or right-click / middle-click in the prompt area | the clipboard: a bitmap / screenshot first, then copied image files (Explorer/Finder "Copy"), else the clipboard text is inserted |
| `/paste-image` | the same clipboard image or image files |
| drag-and-drop an image file onto the terminal, or paste a copied path | the pasted text is one or more existing image files (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`; quotes and `file://` prefixes are stripped, relative paths resolve against the workspace) — the files are attached instead of inserting the text |
| iTerm2-style inline paste (Cmd+V in iTerm2) | an OSC 1337 `File=` inline image sequence (OSC 1337 with a base64 PNG, JPEG, GIF or WebP) |

Attached files are copied into `.plasma/paste/image-<n>.<ext>`, so they stay available for
`/copy-image [n]` (copies an attached image back to the clipboard as PNG). Reading the Windows
clipboard uses PowerShell (`System.Windows.Forms`); macOS uses `pngpaste` when installed, else
`osascript`; Linux uses `wl-paste` or `xclip` (Wayland/X11 tools must be installed). `/copy` copies
the whole transcript as text.

## Selecting and copying text

- **Mouse** — drag over the transcript to select it (reverse video); the text is copied to the OS
  clipboard when you release the button. The selection stays highlighted: `Ctrl+C` copies it
  again, `Esc` or a click clears it.
- **Keyboard (`/copy-mode`)** — for terminals where mouse drags do not reach the app: the last
  transcript line is selected; `Up`/`Down` extend or shrink the selection a line at a time,
  `PageUp`/`PageDown` ten lines, `Enter` copies the selected lines to the clipboard and `Esc` (or
  `Ctrl+C`) cancels. The view scrolls to keep the cursor line visible.
- **Whole transcript** — `/copy`.
- **Paste** — `Ctrl+V` (clipboard text or an image) or the terminal's paste (bracketed paste);
  pasted text goes into the prompt or the focused dialog edit field.

`Ctrl+C` with no selection no longer quits at once: the first press shows “Press Ctrl+C again to
quit” and any other key cancels it; a second `Ctrl+C` in a row quits (or use `/quit`).

## While a turn is running

You can keep typing while a turn streams or runs tools: the prompt edits as usual and `Enter`
queues the message instead of starting a second turn. Queued messages are echoed as `queued> …`,
counted on the activity line (`· 1 queued`), and submitted in order as soon as the turn ends.
Bracketed paste, mouse-wheel scrolling and selection copy keep working during a turn too. The
approval and ask dialogs still take their own keys (`y` / `a` / `n` / option number). `Esc`
interrupts the turn: the stream stops at the next tick (within ~0.1 s while waiting or streaming),
the activity line ends with `cancelled`, the status bar shows `cancelled` and the prompt is ready
for the next message — the text you were typing stays in the prompt.

## Agent modes

`Shift+Tab` or `/mode` picks how much the agent may do without asking:

| Mode | Status label | Behaviour |
|---|---|---|
| `ask` | manual | every write, shell command and MCP call asks first: `y` allow once, `a` always allow, `n` deny |
| `accept-edits` | auto-edits | file edits run without asking; shell commands and MCP calls still ask |
| `yolo` | auto | every tool call runs without asking |
| `plan` | plan | read-only planning: `read_file`, `glob`, `grep`, `web_fetch`, `skill`, `task`, `ask_user_question`, `todo_write` and `memory` list work; `write_file`, `edit_file`, `run_shell`, memory add/remove and MCP calls are refused with a `plan mode: <tool> is disabled; present a plan instead of changing anything` error that is returned to the model. The system prompt tells the model it is in plan mode, so it investigates and then replies with a plan for you to approve instead of trying to change anything. |

When the user denies a tool (`n` / Esc) the model is told `User denied this tool call.`; when the
mode refuses it (plan mode), the model is told the reason instead.

## Activity line and transcript

While a turn runs the activity line above the prompt shows a spinner glyph, a rotating verb, and
the stats — elapsed time, live token count (`↓ N tokens`) and, while the model is thinking with
thinking on, the effort level — updating as the model streams. A finished turn shows a done line
with the finish time and a recap of the tools it used. Tool
calls appear as `● description` headings with their arguments, `run_shell` shows the command line
under them, and `edit_file` / `write_file` results are shown as coloured numbered diffs.
Streamed reasoning is shown as a thinking block when the model sends it. Assistant markdown
(inline styles, headings, lists, aligned GFM tables and syntax-coloured code blocks) is rendered
in the transcript, and long lines wrap at the terminal width. Code blocks keep their source
indentation exactly as written — tabs expand to the next 4-column tab stop — and a wrapped
indented line continues on the next row under the same hanging indent, so Blood source stays
aligned; indented prose, nested list items and indented quotes also keep their leading
whitespace. Chat turns and tool steps are
separated by one blank line: a `you> …` turn, an echoed slash command `> /command` (the first
one of a session included), an assistant text block, a thinking block, a
`● …` tool heading and the result of a tool that never ran (denied) each start a new block after a
blank line. The transcript keeps following the tail as new output arrives; scrolling up with the
wheel, PageUp or the scrollbar stops the follow until you return to the bottom — `End` (or
`Ctrl+End`) jumps straight back to the end, `Home` (or `Ctrl+Home`) to the top, and the status
bar shows `↑ scrolled · End jumps to end` while you are scrolled up.

## Cost

`/cost` shows the session's token usage and the estimated model cost, priced from a built-in
list-price table (Anthropic Claude, OpenAI GPT-4o/4.1/5, o3/o4-mini families) or the
`PLASMA_PRICE_INPUT` / `PLASMA_PRICE_OUTPUT` overrides (USD per 1M tokens).

## `/update`, `/restart` and `/feedback`

- **`/update`** runs the same check/download/SHA-256-verified replace as `plasma update` and
  echoes the result in the transcript (`already up to date` or `plasma: updated to vX.Y.Z (restart
  to use it)`). See [Updating and releases](updating-and-releases.md).
- **`/restart`** closes the TUI, relaunches this binary with the same arguments — replacing
  `--cwd` and `--resume` with the current workspace and session — and resumes the conversation, so
  after `/update` replaced the binary the new release is the one that runs.
- **`/feedback <message>`** files a GitHub issue on the Plasma repo labelled `feedback`: with
  `GITHUB_TOKEN` / `PLASMA_GITHUB_TOKEN` set it is created automatically; without a token the
  report is saved under `.plasma/feedback/` and a prefilled issue page is opened in the browser.
  Secrets and PII patterns in the message are masked. See [Error reports](error-reports.md).

## Background agents

Keep typing while a model or tool runs. Enter queues normal follow-ups in submission order for
one foreground conversation. Approval and question dialogs still take keyboard focus. Task
commands bypass the follow-up queue, so you can start or cancel an independent job mid-turn.

```text
/background Summarize the tests covering the provider registry
/background /audit . --focus security
/tasks
/tasks 1
/tasks cancel 1
/tasks retry 1
/tasks clear
/tasks history
```

The status bar counts running and queued jobs, and shows `⚙ N shells` while background shells
are running (a completion notice `shell: #2 exited (exit 0) after 42s — /shells 2` is added to
the transcript when one finishes, times out or is killed — see [Tools](tools.md#background-shells)).
`/tasks` opens a live dashboard when idle
(Up/Down select, Enter shows the report, `c` cancels, `r` retries, Esc closes). During a turn
it prints a snapshot instead, leaving the prompt available. Reports include elapsed time, tool
count, token usage and any worktree path. The dashboard totals tokens separately from the parent.
Task IDs are local to the process. Retry uses the original prompt and current settings. Clear
removes finished rows in this workspace, not worktrees or archived results.

Each job starts with fresh context. Set `PLASMA_BACKGROUND_LIMIT` (1–12, default 3) and
`PLASMA_BACKGROUND_TURNS` (1–2000, default 200) before startup. The registry holds up to 100
jobs and each prompt is limited to 128 KiB. A model can use the interactive `task` tool with
`"run_in_background": true` to get a task ID immediately. Without the flag it waits for the
report as before (20 turns). Print mode does not run background tasks.

Plan and ask jobs are read-only. Accept-edits and yolo require a Git checkout and create a
detached worktree at HEAD, **without uncommitted changes**. Review changes using `git -C
<worktree> status` and `git -C <worktree> diff`. Save any changes you want before removing the
worktree with `git worktree remove <worktree>`. Plasma never merges or deletes it automatically.
Background jobs cannot use shell, MCP, memory, nested tasks or interactive questions. If a tool
needs approval Plasma denies it and notifies you; run that step in the foreground instead.
Skills needing those tools cannot complete unattended.

Cancellation is cooperative: an in-flight tool may finish before the worker stops. Exiting cancels
and joins workers; no daemon continues. `/tasks history` reads redacted reports from previously
started jobs in `.plasma/background.log` (32 KiB per result, rotates at 512 KiB). This is not a
resumable queue. Treat the log as private: reports may contain project information.

For the offline concurrency regression run `python scripts/pty_background.py <path-to-plasma>`
(Windows requires `pywinpty`). It uses a temporary Git repo and a loopback model server.
