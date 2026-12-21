#!/usr/bin/env python3
"""Check question identities and Bash syntax; optionally run bounded Linux drills."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-drills', action='store_true')
    args = parser.parse_args()
    if args.run_drills and (sys.platform != 'linux' or os.getuid() == 0):
        parser.error('runtime requires non-root Linux')
    pages = sorted(HERE.glob('[0-9][0-9]-*.md'))
    assert len(pages) == 10
    for n, page in enumerate(pages, 1):
        content = page.read_text()
        ids = re.findall(r'^### (LNX-\d{2}\.\d)', content, re.M)
        assert ids == [f'LNX-{n:02d}.{q}' for q in range(1, 6)], page
        assert content.count('<details>') == content.count('</details>') == 6, page
        blocks = re.findall(r'^```bash\n(.*?)^```', content, re.M | re.S)
        assert len(blocks) == 1, page
        subprocess.run(['bash', '-n'], input=blocks[0], text=True, check=True)
        if args.run_drills:
            subprocess.run(['bash'], input=blocks[0], text=True, check=True, timeout=40)
        print('PASS station', page.stem)
    if args.run_drills:
        result = subprocess.run(['bash', str(HERE / 'capstone.sh')], text=True,
                                capture_output=True, check=True, timeout=40)
        print(result.stdout, end='')
        summaries = [line.removeprefix('LINUX_CAPSTONE ') for line in result.stdout.splitlines()
                     if line.startswith('LINUX_CAPSTONE ')]
        assert len(summaries) == 1
        assert json.loads(summaries[0]) == {
            'broken_status': 23, 'recovered_status': 0,
            'report': 'release=v1 count=3', 'cleanup_verified': True,
        }
        print('PASS independent capstone outcome verification')


if __name__ == '__main__':
    main()
