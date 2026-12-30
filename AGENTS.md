This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

## Engineering standards (user-mandated, 2026-12-29)

- **SOLID:** one responsibility per module/file; extend by adding registrations (tools, endpoints, providers) rather than editing switches; every layer substitutes cleanly for its interface (host layers vs test layers); keep interfaces small (provider stream, approver, stores); depend on injected services/callbacks, not concrete I/O, so tests use fakes and loopback servers.
- **Design patterns, applied where they earn their place:** strategy (wire protocols per endpoint kind), adapter (Anthropic/OpenAI wire formats <-> internal `Message`/`ToolCall`), registry (tool table), gate/chain (permission evaluation), repository (sessions, checkpoints, memory, skills), command (UI -> engine commands), observer (agent events), template method (retry/attempt wrapper), factory (endpoint presets).
- **Security and safety:** no unchecked indexes on input-sized data (use `get_view`/`get_cloned`/bounds), workspace-sandbox every file path, secrets only from environment variables and never logged/stored (redact), fail closed on checksum/verification failures, timeouts and size caps on every network/process/tool call, no `@overflow(wrap)` on untrusted arithmetic, no shell string interpolation of model arguments outside the approval-gated `run_shell` tool.
- **No sycophancy:** reports state facts, evidence and limits plainly; admit unknowns and failures; never flatter or overclaim.
