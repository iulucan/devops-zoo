"""Loopback-only HTTP fixture; VERSION belongs to this immutable release."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path

HEALTHY = True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port-file', type=Path, required=True)
    args = parser.parse_args()
    version = Path(__file__).resolve().with_name('VERSION').read_text().strip()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != '/healthz':
                self.send_error(404)
                return
            body = json.dumps({'status': 'ok' if HEALTHY else 'unhealthy', 'version': version}).encode()
            self.send_response(200 if HEALTHY else 503)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            pass

    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        args.port_file.write_text(str(server.server_port))
        server.serve_forever()


if __name__ == '__main__':
    main()
