"""Verify draft privacy, explicit carry-over and no mutations from invalid assessments."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning_progress import ROOT
from record_learning_session import prepare
from test_learning_progress import record, snapshot


class RecordingTests(unittest.TestCase):
    def test_prepare_is_blank_unless_copy_is_explicit(self):
        first = snapshot()
        first['stations']['01']['scores'] = [2] * 5
        data = record(first)
        blank = prepare(data, 'new', '2026-11-08')
        self.assertEqual(blank['stations']['01']['scores'], [None] * 5)
        copied = prepare(data, 'new', '2026-11-08', copy_latest=True)
        self.assertEqual(copied['stations']['01']['scores'], [2] * 5)
        copied['stations']['01']['scores'][0] = 0
        self.assertEqual(first['stations']['01']['scores'][0], 2)

    def test_copy_requires_an_existing_session(self):
        with self.assertRaises(ValueError):
            prepare(record(), 'new', '2026-11-08', copy_latest=True)

    def test_prepare_validates_id_before_using_it_as_a_path(self):
        with self.assertRaises(ValueError):
            prepare(record(), '../escape', '2026-11-07')

    def test_cli_records_and_refreshes_then_rejects_duplicate_without_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / 'sessions.json'
            data.write_text(json.dumps(record()))
            output = folder / 'dashboard'
            draft_dir = folder / 'private'
            command = [sys.executable, str(ROOT / 'scripts/record_learning_session.py'),
                       '--data', str(data), '--output', str(output)]
            prepare_command = command + ['prepare', '--id', 'first', '--date', '2026-11-07',
                                         '--draft-dir', str(draft_dir)]
            initial = data.read_bytes()
            prepared = subprocess.run(prepare_command, capture_output=True, text=True)
            self.assertEqual(prepared.returncode, 0, prepared.stderr)
            self.assertEqual(data.read_bytes(), initial)
            draft = draft_dir / 'first.json'
            session = json.loads(draft.read_text())
            session['stations']['01']['scores'] = [2, 1, 0, None, None]
            draft.write_text(json.dumps(session))
            again = subprocess.run(prepare_command, capture_output=True, text=True)
            self.assertEqual(again.returncode, 1)
            self.assertEqual(json.loads(draft.read_text()), session)
            saved = subprocess.run(command + ['record', str(draft)], capture_output=True, text=True)
            self.assertEqual(saved.returncode, 0, saved.stderr)
            self.assertEqual(len(json.loads(data.read_text())['sessions']), 1)
            self.assertIn('3/100', (output / 'docker.md').read_text())
            before = {str(p): p.read_bytes() for p in folder.rglob('*') if p.is_file()}
            duplicate = subprocess.run(command + ['record', str(draft)], capture_output=True, text=True)
            self.assertEqual(duplicate.returncode, 1)
            self.assertEqual(before, {str(p): p.read_bytes() for p in folder.rglob('*') if p.is_file()})
            session['id'] = 'second'
            session['stations']['01']['scores'][0] = True
            draft.write_text(json.dumps(session))
            previous_record = data.read_bytes()
            previous_chart = (output / 'assets/overview.svg').read_bytes()
            invalid = subprocess.run(command + ['record', str(draft)], capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 1)
            self.assertEqual(data.read_bytes(), previous_record)
            self.assertEqual((output / 'assets/overview.svg').read_bytes(), previous_chart)


if __name__ == '__main__':
    unittest.main()
