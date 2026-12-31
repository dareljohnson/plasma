# Layout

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
