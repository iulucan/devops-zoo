#!/usr/bin/env python3
"""Validate fifty question identities/Bash syntax and optionally execute local Terraform drills."""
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
    args = parser.parse_args()
    pages = sorted(HERE.glob('[0-9][0-9]-*.md'))
    assert len(pages) == 10
    executed = []
    for n, page in enumerate(pages, 1):
        text = page.read_text()
        ids = re.findall(r'^### (TF-\d{2}\.\d)', text, re.M)
        assert ids == [f'TF-{n:02d}.{q}' for q in range(1, 6)], page
        assert text.count('<details>') == text.count('</details>') == 6, page
        blocks = re.findall(r'^```bash\n(.*?)^```', text, re.M | re.S)
        assert len(blocks) == 1, page
        subprocess.run(['bash', '-n'], input=blocks[0], text=True, check=True)
        if args.run_drills:
            subprocess.run(['bash'], input=blocks[0], text=True, cwd=ROOT, check=True, timeout=120)
            executed.append(page.stem)
        print('PASS station', page.stem, flush=True)
    if args.run_drills:
        result = subprocess.run([sys.executable, str(HERE.parent / 'use-cases/verify_bootstrap.py')],
                                text=True, capture_output=True, check=True, timeout=180)
        print(result.stdout, end='')
        records = [json.loads(line.removeprefix('TERRAFORM_BOOTSTRAP '))
                   for line in result.stdout.splitlines() if line.startswith('TERRAFORM_BOOTSTRAP ')]
        assert len(records) == 1
        summary = records[0]
        assert summary['invalid_title_rejected'] is True
        assert summary['recipe_package'] == 'nginx' and summary['yaml_roundtrip_verified'] is True
        assert summary['remaining_records'] == 0 and summary['temporary_cleanup_verified'] is True
        assert summary['vm_created'] is False and summary['nginx_installed'] is False
        output = ROOT / '.lab-output/terraform/workbook-summary.json'
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({'stations_executed': executed, 'bootstrap': summary}, indent=2) + '\n')
        print('PASS independent workbook outcome verification:', output)


if __name__ == '__main__':
    main()
