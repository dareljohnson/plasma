#!/usr/bin/env python3
"""PTY smoke test for the Plasma interactive TUI (issue #24).

Runs the built `plasma` binary inside a real pseudo-terminal and drives a scripted
offline session with the scripted fake provider (`--provider fake`):

  1. the TUI starts in a real terminal (banner, prompt box, status bar);
  2. typing a prompt streams the reply into the transcript;
  3. the scripted `run_shell` call opens the approval modal — Esc denies it promptly;
  4. the scripted `ask_user_question` call opens the ask modal — the number key answers it;
  5. the turn finishes with the scripted summary and `/quit` exits cleanly.

Platforms:
  - Windows: ConPTY through pywinpty (``pip install pywinpty``).
  - macOS / Linux: the standard library ``pty`` module (no extra packages).

Usage:
  python scripts/pty_smoke.py --exe path/to/plasma [--record docs/demo/tty-session.cast]

Exit code 0 when every check passes.
"""

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1bP[^\x1b]*\x1b\\|\x1b[()][A-Za-z0-9]|\x1b[=>]")
ESC = "\x1b"
ENTER = "\r"
FAKE_ARGS = ["--provider", "fake"]


class Session:
    """Accumulates PTY output chunks with timestamps (for checks and the .cast recording)."""

    def __init__(self):
        self.chunks = []
        self.lock = threading.Lock()
        self.start = time.time()

    def push(self, text):
        with self.lock:
            self.chunks.append((time.time() - self.start, text))

    def raw(self):
        with self.lock:
            return "".join(c for _, c in self.chunks)

    def text(self):
        return ANSI.sub(" ", self.raw())

    def wait_for(self, needle, timeout):
        end = time.time() + timeout
        while time.time() < end:
            if needle in self.text():
                return True
            time.sleep(0.05)
        return needle in self.text()


class WinPty:
    """ConPTY backend (pywinpty)."""

    def __init__(self, exe, args, cwd, env, cols, rows, session):
        import winpty  # pywinpty

        self.session = session
        self.p = winpty.PtyProcess.spawn([exe] + args, cwd=cwd, env=env, dimensions=(rows, cols))
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while True:
            try:
                chunk = self.p.read(4096)
            except Exception:
                return
            if not chunk:
                return
            self.session.push(chunk if isinstance(chunk, str) else chunk.decode("utf-8", "replace"))

    def write(self, text):
        self.p.write(text)

    def alive(self):
        return self.p.isalive()

    def close(self):
        try:
            if self.p.isalive():
                self.p.terminate(force=True)
        except Exception:
            pass


class PosixPty:
    """POSIX pseudo-terminal backend (stdlib pty)."""

    def __init__(self, exe, args, cwd, env, cols, rows, session):
        import fcntl
        import pty
        import struct
        import termios

        self.session = session
        pid, fd = pty.fork()
        if pid == 0:
            try:
                os.chdir(cwd)
                os.execvpe(exe, [exe] + args, env)
            finally:
                os._exit(127)
        self.pid = pid
        self.fd = fd
        try:
            fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        except OSError:
            pass
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while True:
            try:
                chunk = os.read(self.fd, 4096)
            except OSError:
                return
            if not chunk:
                return
            self.session.push(chunk.decode("utf-8", "replace"))

    def write(self, text):
        os.write(self.fd, text.encode("utf-8"))

    def alive(self):
        try:
            done, _ = os.waitpid(self.pid, os.WNOHANG)
            return done == 0
        except ChildProcessError:
            return False

    def close(self):
        try:
            os.close(self.fd)
        except OSError:
            pass
        try:
            os.kill(self.pid, 9)
        except OSError:
            pass


def write_cast(path, session, cols, rows):
    """Write the recorded chunks as an asciinema v2 file (playable with `asciinema play`)."""
    header = {
        "version": 2,
        "width": cols,
        "height": rows,
        "timestamp": int(session.start),
        "title": "Plasma TUI PTY smoke (issue #24)",
        "env": {"TERM": os.environ.get("TERM", "xterm-256color"), "SHELL": os.environ.get("SHELL", "cmd")},
    }
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(header) + "\n")
        with session.lock:
            chunks = list(session.chunks)
        for t, data in chunks:
            f.write(json.dumps([round(t, 3), "o", data]) + "\n")


def main():
    parser = argparse.ArgumentParser(description="PTY smoke test for the Plasma interactive TUI.")
    parser.add_argument("--exe", default=shutil.which("plasma") or "plasma", help="path to the plasma binary")
    parser.add_argument("--record", default="", help="write the session as an asciinema v2 .cast file")
    parser.add_argument("--timeout", type=float, default=30.0, help="seconds to wait for each model step")
    parser.add_argument("--cols", type=int, default=110)
    parser.add_argument("--rows", type=int, default=40)
    parser.add_argument("--no-esc-check", action="store_true", help="skip the Esc promptness bound (slow terminals)")
    args = parser.parse_args()

    env = dict(os.environ)
    env["PLASMA_AUTO_UPDATE"] = "0"
    cwd = tempfile.mkdtemp(prefix="plasma-pty-smoke-")
    session = Session()

    if os.name == "nt":
        term = WinPty(args.exe, FAKE_ARGS, cwd, env, args.cols, args.rows, session)
    else:
        term = PosixPty(args.exe, FAKE_ARGS, cwd, env, args.cols, args.rows, session)

    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok)))
        print(("PASS  " if ok else "FAIL  ") + name + (("  [" + detail + "]") if detail else ""))

    try:
        check("TUI starts in a real terminal (banner drawn)", session.wait_for("Plasma v", args.timeout))
        check(
            "prompt box and status bar drawn",
            session.wait_for("Type a message", 5.0) and "\u25cf" in session.text(),
        )
        term.write("hello demo")
        time.sleep(0.2)
        term.write(ENTER)
        check("reply streams into the transcript", session.wait_for("Running the demo shell", args.timeout))
        check(
            "approval modal opens for the gated run_shell call",
            session.wait_for("Allow tool?", args.timeout) and "run_shell" in session.text(),
        )
        time.sleep(0.3)
        t0 = time.time()
        term.write(ESC)
        denied = session.wait_for("Approval answered", 5.0)
        elapsed = time.time() - t0
        check(
            "Esc denies the approval modal promptly",
            denied and (args.no_esc_check or elapsed < 2.0),
            "%.2fs after Esc" % elapsed,
        )
        check(
            "ask modal opens for ask_user_question",
            session.wait_for("Proceed with the demo?", 5.0) and "1. Yes" in session.text(),
        )
        term.write("1")
        check(
            "number key answers the ask modal and the turn finishes",
            session.wait_for("Demo complete", 5.0) and "User answered: Yes" in session.text(),
        )
        term.write("/quit")
        time.sleep(0.2)
        term.write(ENTER)
        end = time.time() + 5.0
        while time.time() < end and term.alive():
            time.sleep(0.05)
        check("/quit exits the TUI cleanly", not term.alive())
    finally:
        term.close()
        if args.record:
            write_cast(args.record, session, args.cols, args.rows)
            print("recorded: " + args.record)
        shutil.rmtree(cwd, ignore_errors=True)

    failed = [name for name, ok in results if not ok]
    print("%d checks, %d failed" % (len(results), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
