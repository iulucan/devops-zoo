#!/usr/bin/env python3
"""Bounded, proxy-free, redirect-free readiness probe for local teaching fixtures."""
import argparse
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('version')
    parser.add_argument('--attempts', type=int, default=3)
    parser.add_argument('--timeout', type=float, default=0.5)
    parser.add_argument('--delay', type=float, default=0.1)
    args = parser.parse_args()
    try:
        url = urlsplit(args.url)
        valid = (url.scheme == 'http' and url.hostname == '127.0.0.1'
                 and url.port is not None and 1 <= url.port <= 65535
                 and url.path == '/healthz' and not url.query and not url.fragment
                 and url.username is None and url.password is None)
    except ValueError:
        valid = False
    if not valid or not re.fullmatch(r'v[1-9][0-9]*', args.version):
        parser.error('use http://127.0.0.1:PORT/healthz and version vN')
    if not (1 <= args.attempts <= 5 and 0.1 <= args.timeout <= 2 and 0 <= args.delay <= 1):
        parser.error('attempts 1..5, timeout 0.1..2 seconds, delay 0..1 seconds')
    opener = build_opener(ProxyHandler({}), NoRedirect())
    for attempt in range(1, args.attempts + 1):
        try:
            with opener.open(args.url, timeout=args.timeout) as response:
                body = response.read(4097)
                payload = json.loads(body) if len(body) <= 4096 else None
                if response.status == 200 and payload == {'status': 'ok', 'version': args.version}:
                    print(f'probe=ready attempts={attempt} version={args.version}')
                    return 0
        except (HTTPError, URLError, TimeoutError, OSError, ValueError):
            pass
        if attempt < args.attempts:
            time.sleep(args.delay)
    print(f'probe=failed attempts={args.attempts} expected_version={args.version}')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
