#!/usr/bin/env python3
"""Check tracked source for unapproved address literals and high-confidence credential markers."""
import argparse
import ipaddress
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / 'docs/security/ip-policy.json'
IPV4 = re.compile(r'(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])')
IPV6 = re.compile(r'(?<![\w:])(?:[0-9a-fA-F]{1,4}:){2,}[0-9a-fA-F:]+(?![\w:])|(?<![\w:])::[0-9a-fA-F]{1,4}(?![\w:])')
CREDENTIAL = re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16})\b')


def inspect(text, allowed, restricted_terms=()):
    findings = set()
    for pattern in (IPV4, IPV6):
        for match in pattern.finditer(text):
            try:
                address = str(ipaddress.ip_address(match.group()))
            except ValueError:
                continue
            if address not in allowed:
                findings.add(('unapproved-address', text.count('\n', 0, match.start()) + 1))
    for match in CREDENTIAL.finditer(text):
        findings.add(('credential-marker', text.count('\n', 0, match.start()) + 1))
    for term in restricted_terms:
        if term.casefold() in text.casefold():
            findings.add(('restricted-term', 0))
    return sorted(findings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--terms-file', type=Path,
                        help='private newline-separated terms; values are never printed')
    args = parser.parse_args()
    terms = args.terms_file.read_text().splitlines() if args.terms_file else []
    terms = [t.strip() for t in terms if t.strip()]
    policy = json.loads(POLICY.read_text())
    assert policy['source'].startswith('https://kubernetes.io/')
    allowed = policy['allowed']
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    errors = []
    checked = 0
    for name in filter(None, names):
        path = ROOT / name
        if not path.is_file():
            continue
        if path.suffix in ('.tfstate', '.tfplan', '.pem', '.p12', '.pfx', '.pdf'):
            errors.append(f'{name}: private/generated asset type')
        try:
            text = path.read_text()
        except UnicodeError:
            continue
        checked += 1
        for kind, line in inspect(text, allowed, terms):
            errors.append(f'{name}:{line}: {kind}')
    if errors:
        for error in errors:
            print('FAIL', error)
        raise SystemExit(1)
    print(f'PASS {checked} tracked text files: address policy and credential marker checks')
    print('This source check does not clear history, GitHub metadata, logs or binary visual review.')


if __name__ == '__main__':
    main()
