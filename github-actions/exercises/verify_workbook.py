#!/usr/bin/env python3
"""Validate workbook identities/syntax and optionally execute its bounded local drills."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-drills', action='store_true')
    parser.add_argument('--expected-source', help='tested candidate identity, such as github.sha in CI')
    args = parser.parse_args()
    completed = []
    pages = sorted(HERE.glob('[0-9][0-9]-*.md'))
    assert len(pages) == 10
    for station, page in enumerate(pages, 1):
        text = page.read_text()
        ids = re.findall(r'^### (GHA-\d{2}\.\d)', text, re.M)
        assert ids == [f'GHA-{station:02d}.{q}' for q in range(1, 6)], page
        assert text.count('<details>') == text.count('</details>') == 6, page
        blocks = re.findall(r'^```bash\n(.*?)^```', text, re.M | re.S)
        assert len(blocks) == 1, page
        subprocess.run(['bash', '-n'], input=blocks[0], text=True, check=True)
        if args.run_drills:
            subprocess.run(['bash'], input=blocks[0], text=True, cwd=ROOT,
                           check=True, timeout=45)
        completed.append(page.stem)
        print('PASS station', page.stem)
    if args.run_drills:
        source = args.expected_source or subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], text=True, cwd=ROOT).strip()
        command = [sys.executable, str(HERE / 'capstone.py'), '--expected-source', source]
        result = subprocess.run(command, text=True, capture_output=True, check=True, timeout=45)
        print(result.stdout, end='')
        records = [json.loads(line.removeprefix('ACTIONS_CAPSTONE '))
                   for line in result.stdout.splitlines() if line.startswith('ACTIONS_CAPSTONE ')]
        expected = {'expected_source_sha': source, 'baseline': 'accepted',
                    'stale_source': 'source_mismatch', 'corrupt_candidate': 'digest_mismatch',
                    'recovered': 'accepted', 'receipt': source, 'cleanup_verified': True}
        assert records == [expected], records
        summary = {'stations_executed': completed, 'capstone': expected,
                   'scope': 'local fixture execution; no deployment or personal grading'}
        output = ROOT / '.lab-output/actions-workbook/summary.json'
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(summary, indent=2) + '\n')
        print('PASS independent summary verification:', output)


if __name__ == '__main__':
    main()
