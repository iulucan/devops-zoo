"""Protect independent Terraform assessments without requiring a Terraform CLI here."""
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


class TerraformProgressTests(unittest.TestCase):
    def test_new_topic_does_not_borrow_or_replace_existing_assessments(self):
        docker = snapshot()
        docker['stations']['01']['scores'] = [2] * 5
        previous = record(docker)
        with self.assertRaises(ValueError):
            prepare(previous, 'terraform-copy', '2026-11-22', True, 'terraform')
        session = prepare(previous, 'terraform-first', '2026-11-22', project='terraform')
        self.assertEqual(measure(session)['answered'], 0)
        session['stations']['09']['scores'] = [2, 1, 0, None, None]
        session['stations']['09']['practice'] = 'observed'
        saved = validate(record(docker, session))
        copied = prepare(saved, 'terraform-next', '2026-11-22', True, 'terraform')
        self.assertEqual(copied['stations']['09'], session['stations']['09'])
        self.assertEqual(project_sessions(saved, 'docker'), [docker])
        before, after = generated(previous), generated(saved)
        for name in before:
            if name.endswith('.svg') and not name.startswith('assets/terraform-'):
                self.assertEqual(before[name], after[name], name)
        self.assertIn('| 3/100 | 3/50 | 0/10 |', after['terraform.md'])

    def test_cli_record_keeps_old_history_and_generates_terraform_charts(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            data = folder / 'sessions.json'
            docker = snapshot()
            data.write_text(json.dumps(record(docker)))
            command = [sys.executable, str(ROOT / 'scripts/record_learning_session.py'),
                       '--data', str(data), '--output', str(folder / 'output')]
            prepared = subprocess.run(command + ['prepare', '--project', 'terraform',
                                      '--id', 'terraform-test', '--date', '2026-11-22',
                                      '--draft-dir', temporary], capture_output=True, text=True)
            self.assertEqual(prepared.returncode, 0, prepared.stderr)
            self.assertNotIn('Legacy', prepared.stderr)
            saved = subprocess.run(command + ['record', str(folder / 'terraform-test.json')],
                                   capture_output=True, text=True)
            self.assertEqual(saved.returncode, 0, saved.stderr)
            result = json.loads(data.read_text())
            self.assertEqual(result['sessions'][0], docker)
            self.assertEqual(result['sessions'][1]['project'], 'terraform')
            self.assertTrue((folder / 'output/assets/terraform-topics.svg').is_file())
            self.assertIn('Not assessed', (folder / 'output/terraform.md').read_text())

    def test_fifty_questions_and_bash_syntax_do_not_require_terraform_execution(self):
        result = subprocess.run([sys.executable, str(ROOT / 'terraform/exercises/verify_workbook.py')],
                                check=True, capture_output=True, text=True)
        self.assertEqual(result.stdout.count('PASS station '), 10)


if __name__ == '__main__':
    unittest.main()
