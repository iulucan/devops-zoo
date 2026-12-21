"""Protect topic isolation, CLI recording and precise candidate rejection reasons."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning_progress import ROOT, measure, project_sessions, validate
from record_learning_session import prepare
from render_learning_progress import generated
from test_learning_progress import record, snapshot

SPEC = importlib.util.spec_from_file_location(
    'actions_capstone', ROOT / 'github-actions/exercises/capstone.py')
CAPSTONE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CAPSTONE)


class ActionsProgressTests(unittest.TestCase):
    def test_new_topic_never_borrows_or_replaces_other_topic_assessments(self):
        docker = snapshot()
        docker['stations']['01']['scores'] = [2] * 5
        previous = record(docker)
        with self.assertRaises(ValueError):
            prepare(previous, 'actions-copy', '2026-11-13', True, 'github-actions')
        actions = prepare(previous, 'actions-first', '2026-11-13', project='github-actions')
        self.assertEqual(measure(actions)['answered'], 0)
        actions['stations']['08']['scores'] = [2, 1, 0, None, None]
        actions['stations']['08']['practice'] = 'observed'
        saved = validate(record(docker, actions))
        copied = prepare(saved, 'actions-next', '2026-11-13', True, 'github-actions')
        self.assertEqual(copied['stations']['08'], actions['stations']['08'])
        self.assertEqual(project_sessions(saved, 'docker'), [docker])
        before, after = generated(previous), generated(saved)
        for name in before:
            if name.endswith('.svg') and not name.startswith('assets/github-actions-'):
                self.assertEqual(before[name], after[name], name)
        self.assertIn('| 3/100 | 3/50 | 0/10 |', after['github-actions.md'])

    def test_cli_record_preserves_existing_history_and_creates_topic_charts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / 'sessions.json'
            docker = snapshot()
            data.write_text(json.dumps(record(docker)))
            command = [sys.executable, str(ROOT / 'scripts/record_learning_session.py'),
                       '--data', str(data), '--output', str(folder / 'output')]
            draft = subprocess.run(command + ['prepare', '--project', 'github-actions',
                                   '--id', 'actions-test', '--date', '2026-11-13',
                                   '--draft-dir', tmp], capture_output=True, text=True)
            self.assertEqual(draft.returncode, 0, draft.stderr)
            self.assertNotIn('Legacy', draft.stderr)
            result = subprocess.run(command + ['record', str(folder / 'actions-test.json')],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            saved = json.loads(data.read_text())
            self.assertEqual(saved['sessions'][0], docker)
            self.assertEqual(saved['sessions'][1]['project'], 'github-actions')
            self.assertTrue((folder / 'output/assets/github-actions-topics.svg').is_file())
            self.assertIn('Not assessed', (folder / 'output/github-actions.md').read_text())

    def test_capstone_proves_exact_rejections_recovery_and_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = Path(tmp) / 'summary.json'
            subprocess.run([sys.executable, str(ROOT / 'github-actions/exercises/capstone.py'),
                            '--expected-source', 'b' * 40, '--summary', str(summary)],
                           check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(summary.read_text()), {
                'expected_source_sha': 'b' * 40, 'baseline': 'accepted',
                'stale_source': 'source_mismatch', 'corrupt_candidate': 'digest_mismatch',
                'recovered': 'accepted', 'receipt': 'b' * 40, 'cleanup_verified': True})

    def test_missing_files_are_not_accepted_as_an_expected_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                CAPSTONE.require_rejection(Path(tmp), 'a' * 40, 'digest_mismatch')
        with self.assertRaises(ValueError):
            CAPSTONE.exercise('not-a-complete-sha')

    def test_question_ids_and_shell_syntax(self):
        subprocess.run([sys.executable, str(ROOT / 'github-actions/exercises/verify_workbook.py')],
                       check=True, capture_output=True, text=True)


if __name__ == '__main__':
    unittest.main()
