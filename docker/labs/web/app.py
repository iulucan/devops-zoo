"""Small dependency-free HTTP fixture, not a production application server."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path


def make_server(address, data_dir, greeting):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/healthz':
                status, body = 200, 'ok\n'
            elif self.path == '/':
                status, body = 200, greeting + '\n'
            elif self.path == '/message':
                try:
                    body = (data_dir / 'message.txt').read_text()
                    status = 200
                except FileNotFoundError:
                    status, body = 404, 'message missing\n'
            else:
                status, body = 404, 'not found\n'
            payload = body.encode()
            self.send_response(status)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    return HTTPServer(address, Handler)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8000'))
    if not 1 <= port <= 65535:
        raise SystemExit('PORT must be between 1 and 65535')
    with make_server(('0.0.0.0', port), Path(os.environ.get('DATA_DIR', '/data')),
                     os.environ.get('LAB_GREETING', 'hello docker')) as server:
        print(f'listening on {port}', flush=True)
        server.serve_forever()
