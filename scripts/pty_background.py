"""Exercise concurrent agents and busy prompt input against a loopback-only SSE provider."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pty_smoke import ENTER, Session, WinPty, PosixPty


class Provider(BaseHTTPRequestHandler):
    def do_POST(self):
        self.connection.settimeout(10)
        size = int(self.headers['Content-Length'])
        assert size < 2_000_000
        messages = json.loads(self.rfile.read(size))['messages']
        prompt = next(m['content'] for m in reversed(messages) if m['role'] == 'user')
        self.server.calls.append(prompt)
        if prompt.startswith('child'):
            self.server.release.wait(15)
        if prompt == 'parent' and messages[-1]['role'] == 'user':
            self.server.parent.wait(10)
            command = 'ping -n 4 127.0.0.1 >nul' if os.name == 'nt' else 'sleep 3'
            call = {'index': 0, 'id': 'slow', 'type': 'function', 'function': {
                'name': 'run_shell', 'arguments': json.dumps({'command': command, 'description': 'Delayed tool'})}}
            delta, reason = {'tool_calls': [call]}, 'tool_calls'
        else:
            delta, reason = {'content': 'Finished ' + prompt}, 'stop'
        data = json.dumps({'choices': [{'index': 0, 'delta': delta, 'finish_reason': None}]})
        end = json.dumps({'choices': [{'index': 0, 'delta': {}, 'finish_reason': reason}]})
        payload = f'data: {data}\n\ndata: {end}\n\ndata: [DONE]\n\n'.encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def run(exe, server, cwd):
    server.calls = []
    server.release = threading.Event()
    server.parent = threading.Event()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = dict(os.environ, PLASMA_AUTO_UPDATE='0', OPENAI_API_KEY='loopback', HOME=cwd, USERPROFILE=cwd,
               PLASMA_BACKGROUND_LIMIT='2')
    args = ['--endpoint', 'openai', '--provider', 'openai', '--model', 'local', '--base-url',
            f'http://127.0.0.1:{server.server_port}/v1', '--permission-mode', 'yolo']
    for cmd in (['init', '-q'], ['-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '--allow-empty', '-qm', 'base']):
        subprocess.run(['git', '-c', 'core.hooksPath=', *cmd], cwd=cwd, env=env, timeout=10, check=True)
    env['TEMP'] = env['TMPDIR'] = cwd
    session = Session()
    term = (WinPty if os.name == 'nt' else PosixPty)(exe, args, cwd, env, 130, 45, session)

    def send(text):
        term.write(text)
        time.sleep(.15)
        term.write(ENTER)
        time.sleep(.2)

    try:
        assert session.wait_for('Type a message', 6)
        send('parent')
        for name in ('child1', 'child2', 'child3'):
            send('/background ' + name)
        send('follow1')
        assert session.wait_for('queued> follow1', 2)
        for _ in range(30):
            if len(server.calls) >= 3:
                break
            time.sleep(.05)
        assert sorted(server.calls) == ['child1', 'child2', 'parent'], server.calls
        server.parent.set()
        assert session.wait_for('Delayed tool', 4)
        send('follow2')
        assert session.wait_for('queued> follow2', 1)
        assert server.calls.count('parent') == 1
        assert session.wait_for('Finished follow2', 8)
        assert server.calls[-3:] == ['parent', 'follow1', 'follow2']
        server.release.set()
        assert session.wait_for('#3 completed', 6)
        send('/tasks')
        assert session.wait_for('arrows select', 3)
        term.write('\x1b')
        time.sleep(.3)
        send('/quit')
        for _ in range(50):
            if not term.alive():
                break
            time.sleep(.1)
        assert not term.alive()
        history = (Path(cwd) / '.plasma' / 'background.log').read_text(encoding='utf8')
        assert all('Finished child' + str(i) in history for i in range(1, 4))
        print('PASS: concurrent workers, FIFO during provider and tool, dashboard, history and shutdown')
    finally:
        server.parent.set()
        server.release.set()
        term.close()
        server.shutdown()


if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1', 0), Provider) as server, tempfile.TemporaryDirectory() as cwd:
        run(str(Path(sys.argv[1]).resolve()), server, cwd)
