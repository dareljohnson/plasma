# Changelog

All notable changes to Plasma are documented in this file, newest first — every published release
has a section with the changes it shipped.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Releases are published on
[GitHub](https://github.com/dareljohnson/plasma/releases).

A new section is added when a release is prepared (`PrepareRelease.ps1` inserts it under
`[Unreleased]` in the release pull request) and the `CHANGELOG` step in `ci.yml` fails when the
current `package.blood` version has no section.

## [Unreleased]

## [v0.2.58] - 2027-01-01

### Added

- background shell commands and a running-shells indicator (#271)

## [v0.2.57] - 2027-01-01

### Fixed

- one blank line of space above an echoed slash command (#268)

## [v0.2.56] - 2027-01-01

### Fixed

- alert before updating and ask before restarting into a polled update (#265)

## [v0.2.55] - 2027-01-01

### Added

- show what loaded at startup and add /status (#261)
- jump to the end (and top) of the transcript with End / Home (#259)

## [v0.2.54] - 2027-01-01

### Fixed

- keep source indentation in the transcript, with hanging indent and 4-column tabs (#253)

## [v0.2.53] - 2027-01-01

### Added

- run background agents without blocking prompt entry (#252)

## [v0.2.52] - 2027-01-01

### Added

- expose installed skills as slash commands with autocomplete and argument forwarding (#249)

## [v0.2.51] - 2027-01-01

### Added

- auto-compaction parity — mid-turn trigger, /compact, notice, usage-based threshold (#244)

### Fixed

- visible progress while updating and before restarting (#245)

## [v0.2.50] - 2027-01-01

### Added

- poll GitHub Releases while idle and auto-restart into updates (#237)
- save API keys entered anywhere in the TUI to the profile (#239)

### Fixed

- /restart works again and several Plasma terminals can run side by side (#238)

## [v0.2.49] - 2027-01-01

### Added

- paste images from paths, clipboard image files and iTerm2 inline pastes (#234)

## [v0.2.48] - 2027-01-01

### Added

- performance log, crash log, plasma perf / /perf, and crash log in /feedback (#224)

### Fixed

- dialogs widen with the terminal up to 120 columns (#229)
- Esc interrupts a running turn and the prompt stays usable (#223)
- scratch experiments in the OS temp directory, final artifacts where the user says (#228)
- one interactive Plasma per user — a second launch exits at once (#221)
- refresh the Plasma icon on self-update; shortcut uses a stable icon path (#222)

## [v0.2.47] - 2027-01-01

### Fixed

- plan mode tells the model why, and no empty text blocks reach the API (#218)

## [v0.2.46] - 2027-01-01

### Added

- --skill NAME selector and add alias for skill installs (#215)

### Changed

- add the user-POV TUI video to the README (#216)

## [v0.2.45] - 2027-01-01

### Changed

- add an MCP servers subsection with the /mcp add examples (#201)

## [v0.2.44] - 2027-01-01

### Fixed

- survive a locked stale plasma.exe.old, retry transient downloads and report the cause (#210)

## [v0.2.43] - 2027-01-01

### Added

- install skills from GitHub repositories like plugins — /skills install owner/repo[:subdir], --user, --force (#203)

### Fixed

- one blank line of space between chat turns and tool steps (#206)

## [v0.2.42] - 2027-01-01

### Added

- add remote MCP servers over Streamable HTTP from the prompt — /mcp add --transport http, --scope user, --header (#201)

## [v0.2.41] - 2027-01-01

### Changed

- add a Copy and paste subsection to the Interactive TUI section (#195, #196) (#199)

## [v0.2.40] - 2027-01-01

### Fixed

- type and queue prompts while a turn runs; copy-mode selection and two-press Ctrl+C quit (#195, #196) (#197)

## [v0.2.39] - 2027-01-01

### Changed

- update README and docs for the latest releases (#192)

## [v0.2.38] - 2027-01-01

### Added

- set the API endpoint URL for kindi, ollama and openrouter from /config (#188)
- /restart slash command relaunches Plasma and resumes the session (#187)

## [v0.2.37] - 2027-01-01

### Fixed

- save API keys in the global profile and allow pasting into the API key fields (#180, #181) (#185)

## [v0.2.36] - 2027-01-01

### Added

- prompt text area grows with wrapped input, up to 3 lines (#176)
- /feedback slash command sends user feedback to the developer as a GitHub issue (#175)
- /update slash command runs the self-update and reports it in the transcript (#177)

## [v0.2.35] - 2027-01-01

### Fixed

- Ctrl+C copies the selected transcript text instead of quitting (#172)
- keep the session API key across endpoint switches — fixes HTTP 401 x-api-key header is required (#170)

## [v0.2.34] - 2027-01-01

### Added

- /cd slash command with a directory navigator and similar-directories dialog (#165)

### Fixed

- /sessions opens the selectable sessions picker (highlighted row, Enter resume, per-kind hint) (#167)

## [v0.2.33] - 2027-01-01

### Added

- resume saved sessions — /sessions, /resume [id|latest] picker and history replay (#162)

## [v0.2.32] - 2027-01-01

### Changed

- add CHANGELOG.md (all 32 releases backfilled) with a CI guard and PrepareRelease automation (#158)

### Fixed

- calculate the estimated model cost in /cost with built-in prices and PLASMA_PRICE_* overrides (#157)

## [v0.2.31] - 2027-01-01

### Added

- diff colour scheme — dark red/green row backgrounds with Monokai-style syntax colours (#152)

### Fixed

- wrap long transcript lines at the terminal width (#153)

## [v0.2.30] - 2027-01-01

### Fixed

- raise the model-turn budget to 200, add /max-turns and an actionable limit error (#149)

## [v0.2.29] - 2026-12-31

### Added

- shell activity log — ● description heading and   L $ command line in the TUI and print mode (#146)

### Changed

- add README pills (license, release, written in Blood, platforms, status) and a CI guard for the release pill (#144)
- move Layout, Updating and releases, Error reports and Closing issues to docs/; remove README blockquote (#142)

## [v0.2.28] - 2026-12-31

### Fixed

- Prettier-style code in diffs and aligned markdown tables (#139)

## [v0.2.27] - 2026-12-31

### Added

- complete the Claude Code-style agentic preview — ● tool headings, numbered diffs, Thought-for recap, boxed tables (#136)

## [v0.2.26] - 2026-12-31

### Fixed

- time- and size-bound grep and glob so a huge tree cannot freeze the TUI (#133)

## [v0.2.25] - 2026-12-31

### Added

- select and copy transcript text to the OS clipboard; /copy (#115)
- Claude-Code-style coloured tool diffs for edit_file and write_file (#125)
- remember "always allow" tool permissions across sessions in the global profile (#124)

### Fixed

- bump the CLI version string to 0.2.25 (alpha) (#132)
- render GFM pipe tables as aligned columns per the delimiter row (#116)
- visible blinking prompt cursor with Left/Right editing (#121)
- /help, /mcp, /memory, /skills and /cost open read-only dialogs (#118)
- blank line spacing above and below the activity line (#127)
- done line without spinner glyph, with finish time and a turn recap (#117)

## [v0.2.24] - 2026-12-31

### Added

- render assistant markdown — inline styles, headings, lists, tables, syntax-coloured code blocks (#106)
- alpha notices across the CLI, TUI, print mode, installers and README (#108)

### Fixed

- colour the whimsical activity verb and done line in the Plasma logo red (#107)
- /endpoint, /think, /mode and /key open dialogs without arguments (#105)
- mouse wheel and scrollbar drag scroll the transcript (#103)

## [v0.2.23] - 2026-12-31

### Fixed

- pixel PLASMA wordmark with "written in Blood", matching icons and TUI banner (#100)

## [v0.2.22] - 2026-12-31

### Added

- turn-by-turn tool details, edit diffs, streamed thinking and tail-follow scroll (#96)

## [v0.2.21] - 2026-12-31

### Added

- live LLM request/response stats on the activity line (#92)

## [v0.2.20] - 2026-12-31

### Added

- paste text and clipboard images into the prompt (vision) and copy images back (#90, #91) (#93)

## [v0.2.19] - 2026-12-31

### Added

- rotating whimsical thinking verbs and coloured activity line (#81)

## [v0.2.18] - 2026-12-31

### Added

- live activity line for chat turns — spinner, step, elapsed time, tokens, done line (#81)

## [v0.2.17] - 2026-12-31

### Fixed

- mode cycling only updates the status bar; /clear starts a new session (#82)

## [v0.2.16] - 2026-12-31

### Fixed

- fall back to the Responses API when Chat Completions rejects reasoning_effort with tools (#78)

## [v0.2.15] - 2026-12-31

### Fixed

- plasma update follows GitHub's 302 redirect when downloading release assets (#75)

## [v0.2.14] - 2026-12-31

### Added

- max thinking mode beyond high (#51)

## [v0.2.13] - 2026-12-31

### Added

- thinking modes (off/low/medium/high) for models that support them (#51)

## [v0.2.12] - 2026-12-31

### Fixed

- TTY verification — offline fake demo turns, PTY smoke script and recorded real-terminal session (#24)

## [v0.2.11] - 2026-12-31

### Added

- TUI visual polish — theme-styled transcript, prompt box, status bar and panels (#52)

## [v0.2.10] - 2026-12-31

### Added

- Models configuration view — model list, manual entry and API key from /model (#50)

## [v0.2.9] - 2026-12-31

### Added

- configuration view (/config) for endpoint, model, API key and agent mode (#49)

## [v0.2.8] - 2026-12-31

### Added

- startup banner — Plasma wordmark and version (#48)

## [v0.2.7] - 2026-12-31

### Added

- agent modes — Shift+Tab cycles manual / auto-edits / auto / plan (#47)

## [v0.2.6] - 2026-12-31

### Fixed

- visible bordered prompt input box with placeholder (#46)

## [v0.2.5] - 2026-12-31

### Fixed

- slash-command UX — usage hints, Esc dismiss, input history, command echo (#45)

## [v0.2.4] - 2026-12-31

### Fixed

- slash-command list with arrow scrolling, Tab completion and Enter selection (#44)

## [v0.2.3] - 2026-12-31

### Fixed

- restore valid MCP initialize clientInfo JSON (release version-bump regression) (#41)

## [v0.2.2] - 2026-12-31

### Fixed

- TUI starts with no model configured; installer updates the current PowerShell session (#38)

## [v0.2.1] - 2026-12-31

### Fixed

- launchers with Plasma icon for Windows, macOS and Linux (#35)
- close-on-release milestone lookup uses plain jq (#34)
- call close-on-release as a reusable workflow after publishing (#33)

## [v0.2.0] - 2026-12-31

### Added

- bare plasma starts the TUI; configure endpoint, model, key and MCP inside it (#30)
- add macos-x64 (Intel) build (#29)
- policies (Terms of Use, Privacy/GDPR, Data Usage) with setup opt-in (#25)
- streaming repaint and approval/ask modals (custom event loop) (#23)
- full-screen TUI (pkg/tui) + OpenAI Responses API provider (#22)
- MCP stdio client and README demo embeds (#20)
- task tool runs an isolated subagent loop (scn-16) (#19)
- Claude-compatible skills discovery, skill tool and installer (scn-23) (#17)
- install.ps1 and install.sh for Windows, macOS and Linux (scn-19) (#16)
- automatic and manual context compaction (scn-14) (#15)
- persistent agent memory tool and prompt section (scn-22) (#14)
- Plasma runtime, print mode, launcher env, Ollama integration, error reports, self-update and release gate (#2)
- Plasma AI coding agent harness core (Blood): providers, agent loop, tools, permissions, sessions (#1)

### Changed

- add Plasma demo video and operation screenshots (#18)
- sequential release numbers in release title, notes and manifest (#13)
- close release issues and milestone on release published (#12)

### Fixed

- compute the release number with plain jq (gh api --jq takes no --arg) (#32)
- upload only archive files; hash regular files in SHA256SUMS (#31)
- build the Windows archive with Compress-Archive (#28)
- clear non-TTY message and prompt Esc delivery (#24)
- initialise mcp manager in print test runtime fixture (#21)
- pin Blood 0.0.26 and accept GITHUB_TOKEN for error reports (#3)
