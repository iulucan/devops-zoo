#!/usr/bin/env python3
"""Prove separate artifact integrity/source gates in an owned temporary workspace."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FILES = ('candidate.txt', 'source-revision.txt')


class VerificationError(ValueError):
    """An expected rejection with a specific, independently checked reason."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def write_manifest(folder):
    manifest = {name: sha256((folder / name).read_bytes()).hexdigest() for name in FILES}
    (folder / 'checksums.json').write_text(json.dumps(manifest, sort_keys=True) + '\n')


def verify(folder, expected_source):
    manifest = json.loads((folder / 'checksums.json').read_text())
    if not isinstance(manifest, dict) or set(manifest) != set(FILES):
        raise VerificationError('manifest_shape')
    for name in FILES:
        actual = sha256((folder / name).read_bytes()).hexdigest()
        if manifest[name] != actual:
            raise VerificationError('digest_mismatch')
    if (folder / 'source-revision.txt').read_text() != expected_source + '\n':
        raise VerificationError('source_mismatch')
    if (folder / 'candidate.txt').read_bytes() != b'hello from the reviewed candidate\n':
        raise VerificationError('payload_mismatch')
    return expected_source


def require_rejection(folder, expected_source, reason):
    try:
        verify(folder, expected_source)
    except VerificationError as error:
        if error.reason != reason:
            raise AssertionError(f'Expected {reason}, got {error.reason}') from error
    else:
        raise AssertionError(f'Expected {reason}; verifier incorrectly accepted the candidate')
    print('PASS expected rejection:', reason)


def exercise(expected_source):
    if not re.fullmatch(r'[0-9a-f]{40}', expected_source):
        raise ValueError('expected source must be a complete lowercase 40-hex commit SHA')
    with tempfile.TemporaryDirectory(prefix='actions-artifact-capstone-') as temporary:
        folder = Path(temporary)
        original = b'hello from the reviewed candidate\n'
        (folder / 'candidate.txt').write_bytes(original)
        (folder / 'source-revision.txt').write_text(expected_source + '\n')
        write_manifest(folder)
        assert verify(folder, expected_source) == expected_source
        print('PASS baseline integrity, source identity and payload')

        # A stale source can have a perfectly consistent checksum manifest.
        wrong_source = ('b' if expected_source != 'b' * 40 else 'a') * 40
        (folder / 'source-revision.txt').write_text(wrong_source + '\n')
        write_manifest(folder)
        require_rejection(folder, expected_source, 'source_mismatch')

        # Restore identity, then corrupt the candidate without changing its digest.
        (folder / 'source-revision.txt').write_text(expected_source + '\n')
        write_manifest(folder)
        (folder / 'candidate.txt').write_bytes(b'corrupted candidate\n')
        require_rejection(folder, expected_source, 'digest_mismatch')

        # Recover the exact original bytes; do not bless corruption with a new hash.
        (folder / 'candidate.txt').write_bytes(original)
        receipt = verify(folder, expected_source)
        assert receipt == expected_source
        print('PASS recovery: exact original candidate and expected receipt')
    assert not folder.exists(), 'temporary workspace cleanup failed'
    return {
        'expected_source_sha': expected_source,
        'baseline': 'accepted', 'stale_source': 'source_mismatch',
        'corrupt_candidate': 'digest_mismatch', 'recovered': 'accepted',
        'receipt': receipt, 'cleanup_verified': True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-source', help='identity chosen for this local fixture')
    parser.add_argument('--summary', type=Path,
                        default=ROOT / '.lab-output/actions-workbook/capstone.json')
    args = parser.parse_args()
    try:
        source = args.expected_source or subprocess.check_output(
            ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
        summary = exercise(source)
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(summary, indent=2) + '\n')
        print('ACTIONS_CAPSTONE ' + json.dumps(summary, sort_keys=True))
        print('Evidence:', args.summary)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Cannot verify candidate fixture: {error}\n')


if __name__ == '__main__':
    main()
