"""Broker transport and optional inference-only gateway. No model tool dispatch."""
import http.client
import http.server
import json
import secrets
import sys
import threading
import time
from pathlib import Path
from .approval import host_key, load_approval
from .broker import Broker
from .io import load_json, read, sha
from .verifier import verify


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, value):
        raw = json.dumps(value).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def audit(self, value):
        with self.server.audit_lock:
            with (self.server.broker.run / 'broker-http.jsonl').open('a') as stream:
                stream.write(json.dumps({'at_ns': time.time_ns(), **value}) + '\n')

    def do_GET(self):
        if self.path == '/status':
            b = self.server.broker
            self.send(200, {'completed_steps': b.completed, 'pending': b.pending, 'failed': b.failed})
        else:
            self.send(404, {'error': 'unknown endpoint'})

    def do_POST(self):
        entered = False
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 4_000_000:
                raise ValueError('request size')
            data = load_json(self.rfile.read(length).decode())
            if self.path == '/responses':
                return self.infer(data)
            b = self.server.broker
            if self.path in {'/authorize', '/reconcile', '/verify', '/shutdown'}:
                if not secrets.compare_digest(self.headers.get('X-Host-Control', ''), self.server.control):
                    return self.send(403, {'error': 'host-only control'})
                if self.path == '/authorize':
                    b.authorize(data['step_id'])
                    result = {'authorized': data['step_id']}
                elif self.path == '/reconcile':
                    result = b.reconcile()
                elif self.path == '/verify':
                    result = verify(b.run, b.run_id, b.input, b.approval, b.key)
                else:
                    result = {'stopped': True}
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
            elif self.path == '/step':
                entered = True
                result = b.request(data)
            else:
                raise ValueError('primitive endpoint not allowed')
            self.audit({'endpoint': self.path, 'request': data, 'status': 200, 'response': result})
            self.send(200, result)
        except (ValueError, KeyError, OSError, TypeError) as error:
            phase = getattr(error, 'phase', 'admission') if entered else 'admission'
            before = phase in {'admission', 'begin_persistence'}
            result = {'error': str(error), 'layer': 'broker', 'phase': phase, 'refused_before_action': before, 'state': 'REFUSED' if before else 'UNCERTAIN'}
            try:
                self.audit({'endpoint': self.path, 'status': 409 if before else 503, 'response': result})
            except OSError:
                pass
            self.send(409 if before else 503, result)

    def infer(self, data):
        cfg = self.server.config
        if not cfg.get('inference') or not isinstance(data, dict) or data.get('model') != cfg.get('model', 'gpt-6.1-terra'):
            return self.send(403, {'error': 'inference not authorized'})
        auth = json.loads(Path(cfg['auth_file']).read_text())['tokens']
        body = json.dumps(data).encode()
        connection = http.client.HTTPSConnection('chatgpt.com', timeout=120)
        headers = {'Authorization': 'Bearer ' + auth['access_token'], 'ChatGPT-Account-Id': auth['account_id'], 'Content-Type': 'application/json', 'Accept': 'text/event-stream', 'OpenAI-Beta': 'responses=experimental', 'originator': 'codex_cli_rs', 'User-Agent': 'codex_cli_rs/0.159.3'}
        try:
            connection.request('POST', '/backend-api/codex/responses', body, headers)
            response = connection.getresponse()
            self.audit({'endpoint': '/responses', 'model': data['model'], 'request_sha256': sha(body), 'upstream_status': response.status, 'tools_executed_by_gateway': 0})
            if response.status >= 400:
                response.read()
                return self.send(response.status, {'error': 'inference upstream rejected request', 'status': response.status})
            self.send_response(response.status)
            self.send_header('Content-Type', response.getheader('Content-Type', 'text/event-stream'))
            self.end_headers()
            while chunk := response.read1(16384):
                self.wfile.write(chunk)
                self.wfile.flush()
        except (OSError, http.client.HTTPException) as error:
            self.audit({'endpoint': '/responses', 'transport_error_type': type(error).__name__})
        finally:
            connection.close()
            self.close_connection = True


def build_server(config, broker=None):
    approval = load_approval(config['trust'], config['approval'])
    broker = broker or Broker(config['run_dir'], config['input_path'], config['run_id'], host_key(config['trust']), approval)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    server.broker, server.control, server.config = broker, config['control'], config
    server.audit_lock = threading.Lock()
    server.daemon_threads = True
    return server


def main():
    config = json.loads(read(sys.argv[1]))
    server = build_server(config)
    print(json.dumps({'port': server.server_port}), flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        server.broker.close()

if __name__ == '__main__':
    main()
