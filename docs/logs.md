# Performance log and crash log

Plasma keeps two local diagnostic logs in its log directory: `PLASMA_LOG_DIR` when set, otherwise
`<global dir>/logs` (`%APPDATA%\plasma\logs` on Windows, `~/.config/plasma/logs` on macOS/Linux).
Nothing is sent anywhere; `/feedback` attaches the latest crash log only when you send feedback.

## Performance log

One JSONL file per day — `perf-<YYYYMMDD>.jsonl` (UTC date) — with one event per line. Events carry
timings and token counts only: **never** prompt or response text, tool arguments or tool output.
The newest 14 daily files are kept; older ones are pruned when an event is written.

| Event | Fields |
|---|---|
| `turn_start` | `turn`, `endpoint`, `model` |
| `request` (one per model call) | `turn`, `model`, `duration_ms`, `ttft_ms` (ms to the first streamed text token), `ok`, `error` (redacted, on failure) |
| `tool` | `turn`, `tool`, `approval` (`auto` read-only, `allow_once`, `allow_session`, `denied`, `policy`), `duration_ms`, `ok`, `bytes` |
| `compaction` | `turn`, `duration_ms`, `before`, `after` (message counts) |
| `turn_end` | `turn`, `ok`, `duration_ms`, `input_tokens`, `output_tokens`, `tokens_per_s`, `stop`, `error` (redacted, on failure) |

Every line also has `v: 1`, `ts` (RFC 3339 UTC) and `session` (the session id).

`PLASMA_PERF_LOG=0` (also `false`, `off`, `no`) turns the performance log off.

### Reading it

```
plasma perf            the last 10 turns
plasma perf --last 3   the last 3 turns
/perf [N]              the same summary in a scrollable dialog in the TUI
```

```
perf log: C:\Users\you\AppData\Roaming\plasma\logs
showing 2 of 2 turn(s)
turn 1  ok  end_turn  40ms  in 5  out 3 tokens  75 tok/s  claude-test
  request 1  13ms  ttft 12ms  ok
turn 2  failed  error  1.5s  in 0  out 0 tokens  0 tok/s  claude-test
  request 1  1.5s  failed
  error: HTTP 500: loopback exploded
```

## Crash log

When a turn fails — a provider error (HTTP error, network failure, cancelled streams do not count
as crashes) or a compaction failure — Plasma writes `crash-<YYYYMMDD-HHMMSS>.log` in the same log
directory and the error shown in the TUI (`error: … (crash log: <path>)`) or by print mode
(`plasma: …`) carries its path. The crash log is always written, even when `PLASMA_PERF_LOG=0`.

It contains: the UTC time, the Plasma version, OS and architecture, the endpoint and model (never
keys), the session id, the failing operation, the error text with secrets and PII masked by the
same redaction as error reports (`[REDACTED:*]`), and the last 50 performance-log events of the
session for context.

## Sending a crash log with `/feedback` (#224)

`/feedback` attaches the newest crash log to the feedback issue when one exists:

- `/feedback <message>` — your message plus the crash log;
- `/feedback` with no message — sends the crash log alone (`Feedback: crash log` as the title);
- without `GITHUB_TOKEN` / `PLASMA_GITHUB_TOKEN` the report (with the crash log) is saved under
  `.plasma/feedback/` and the prefilled issue page is opened in the browser.

The TUI confirms the attachment (`with crash log crash-….log`). See [Error reports](error-reports.md).
