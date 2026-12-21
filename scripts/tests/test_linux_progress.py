"""Protect historical topic records when adding the Linux learning path."""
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


class LinuxProgressTests(unittest.TestCase):
    def test_linux_copy_isolated_from_legacy_topics(self):
        docker = snapshot()
        docker['stations']['01']['scores'] = [2] * 5
        data = record(docker)
        with self.assertRaises(ValueError):
            prepare(data, 'linux-copy', '2026-11-13', True, 'linux')
        linux = prepare(data, 'linux-first', '2026-11-13', project='linux')
        self.assertEqual(measure(linux)['answered'], 0)
        linux['stations']['01']['scores'] = [1] * 5
        saved = validate(record(docker, linux))
        copied = prepare(saved, 'linux-next', '2026-11-13', True, 'linux')
        self.assertEqual(copied['stations']['01']['scores'], [1] * 5)
        self.assertEqual(project_sessions(saved, 'docker'), [docker])
        before, after = generated(data), generated(saved)
        for name in ('assets/overview.svg', 'assets/topics.svg', 'assets/history.svg',
                     'assets/kubernetes-overview.svg', 'assets/kubernetes-topics.svg',
                     'assets/kubernetes-history.svg'):
            self.assertEqual(before[name], after[name], name)

    def test_linux_cli_record_keeps_existing_record_and_generates_own_charts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / 'sessions.json'
            docker = snapshot()
            data.write_text(json.dumps(record(docker)))
            command = [sys.executable, str(ROOT / 'scripts/record_learning_session.py'),
                       '--data', str(data), '--output', str(folder / 'output')]
            draft = subprocess.run(command + ['prepare', '--project', 'linux', '--id', 'linux-test',
                                   '--date', '2026-11-13', '--draft-dir', tmp],
                                   capture_output=True, text=True)
            self.assertEqual(draft.returncode, 0, draft.stderr)
            self.assertNotIn('Legacy', draft.stderr)
            result = subprocess.run(command + ['record', str(folder / 'linux-test.json')],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            saved = json.loads(data.read_text())
            self.assertEqual(saved['sessions'][0], docker)
            self.assertEqual(saved['sessions'][1]['project'], 'linux')
            self.assertTrue((folder / 'output/assets/linux-topics.svg').is_file())
            self.assertIn('Not assessed', (folder / 'output/linux.md').read_text())

    def test_linux_questions_and_shell_syntax(self):
        subprocess.run([sys.executable, str(ROOT / 'linux/exercises/verify_workbook.py')],
                       check=True, capture_output=True, text=True)


if __name__ == '__main__':
    unittest.main()
