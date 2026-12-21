"""Check real HTTP behavior and persistence reads without requiring Docker."""
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

from app import make_server


class HTTPBehavior(unittest.TestCase):
    def test_routes_and_changed_file_are_observed(self):
        with tempfile.TemporaryDirectory() as scratch:
            data = Path(scratch)
            (data / 'message.txt').write_text('first\n')
            server = make_server(('127.0.0.1', 0), data, 'custom greeting')
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            base = f'http://127.0.0.1:{server.server_port}'
            try:
                for route, expected in [('/', b'custom greeting\n'),
                                        ('/healthz', b'ok\n'), ('/message', b'first\n')]:
                    with urlopen(base + route, timeout=2) as response:
                        self.assertEqual(response.status, 200)
                        self.assertEqual(response.read(), expected)
                (data / 'message.txt').write_text('second\n')
                with urlopen(base + '/message', timeout=2) as response:
                    self.assertEqual(response.read(), b'second\n')
                for route in ('/unknown', '/../../etc/passwd'):
                    with self.assertRaises(HTTPError) as failure:
                        urlopen(base + route, timeout=2)
                    self.assertEqual(failure.exception.code, 404)
                (data / 'message.txt').unlink()
                with self.assertRaises(HTTPError) as failure:
                    urlopen(base + '/message', timeout=2)
                self.assertEqual(failure.exception.code, 404)
            finally:
                server.shutdown()
                worker.join(timeout=3)
                server.server_close()
