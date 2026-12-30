# Ollama launch integration (`ollama launch plasma`)

Ollama's `ollama launch` integrations are compiled into the Ollama binary
(`cmd/launch/registry.go` in [ollama/ollama](https://github.com/ollama/ollama)); there is no
plugin or config hook for adding a new agent. This folder holds the `plasma` integration so it
can be built into Ollama (or sent upstream).

## What the integration does

`ollama launch plasma --model <model> [-- <plasma args>]` starts Plasma connected to Ollama's
OpenAI-compatible endpoint, writing no settings file. Only the child environment is set — the
same pattern Ollama's Qwen Code integration uses:

| Variable | Value |
|---|---|
| `OPENAI_API_KEY` | `ollama` (placeholder; replaces any inherited real key) |
| `OPENAI_BASE_URL` | `<Ollama host>/v1` (from `envconfig.Host()`) |
| `OPENAI_MODEL` | the chosen model |

Plasma's config (`src/cli/config.blood`) reads exactly these variables, so the integration is a
thin launcher: `plasma --base-url <host>/v1 --model <model> [user args]`.

## Building Ollama with this integration (from an Ollama source checkout)

1. Copy `plasma.go` and `plasma_test.go` into `cmd/launch/`.
2. In `cmd/launch/registry.go`, add to `integrationSpecs`:

   ```go
   {
       Name:        "plasma",
       Runner:      &Plasma{},
       Description: "Plasma — AI coding agent harness (OpenAI-compatible)",
       Install: IntegrationInstallSpec{
           CheckInstalled: func() bool { _, err := findPlasmaBinary(); return err == nil },
           URL:            "https://github.com/dareljohnson/plasma",
       },
   },
   ```

   and add `"plasma"` to `launcherIntegrationOrder`.
3. `go test ./cmd/launch/ -run TestPlasma` then build Ollama as usual.
4. Install Plasma so `plasma` (or `plasma.exe`) is on `PATH` or in
   `%LOCALAPPDATA%\Programs\Plasma\bin` / `~/.local/bin`, then run:

   ```sh
   ollama launch plasma --model deepseek-v4.1-flash:1214-cloud
   ```

## Status

- **Not verified in this repo:** there is no Go toolchain or Ollama source checkout on the build
  machine, so these Go files have not been compiled or tested here. They mirror Ollama's
  `cmd/launch/qwen.go` (`Runner` interface: `String()`, `Run(model, models, args)`).
- **Works today without patching Ollama** because Plasma accepts the same environment:

  ```sh
  # Ollama/Qwen-style env (what the integration sets)
  OPENAI_API_KEY=ollama OPENAI_BASE_URL=http://127.0.0.1:11434/v1 OPENAI_MODEL=gemma2:2b plasma -p "hello"

  # or OLLAMA_HOST inference
  OLLAMA_HOST=127.0.0.1:11434 plasma --model gemma2:2b -p "hello"
  ```

  Verified live on Windows against Ollama 0.40.25 (`gemma2:2b`, text reply; Plasma retries once
  without tool definitions when a model answers HTTP 400 "does not support tools").
