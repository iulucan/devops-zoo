"""Protect per-project assessment history, draft copying and workbook integration."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning_progress import PROFILES, ROOT, measure, project_sessions, validate
from record_learning_session import prepare
from render_learning_progress import generated
from test_learning_progress import record, snapshot


def kubernetes(session_id='k8s-first', session_date='2026-11-07'):
    session = snapshot()
    session.update(id=session_id, date=session_date, project='01')
    return session


class MultiProjectTests(unittest.TestCase):
    def test_interleaved_projects_have_independent_latest_scores(self):
        docker = snapshot()
        docker.update(date='2026-11-08')
        docker['stations']['01']['scores'] = [2] * 5
        k8s = kubernetes()
        k8s['stations']['01']['scores'] = [1] * 5
        data = validate(record(docker, k8s))
        self.assertEqual(measure(project_sessions(data, '00')[-1])['points'], 10)
        self.assertEqual(measure(project_sessions(data, '01')[-1])['points'], 5)

    def test_ordering_is_checked_within_each_project(self):
        docker = snapshot()
        k8s = kubernetes()
        earlier_k8s = kubernetes('k8s-earlier', '2026-11-06')
        with self.assertRaises(ValueError):
            validate(record(k8s, docker, earlier_k8s))

    def test_ids_remain_unique_across_projects(self):
        docker = snapshot()
        with self.assertRaises(ValueError):
            validate(record(docker, kubernetes(docker['id'])))

    def test_kubernetes_does_not_change_docker_charts_or_history(self):
        docker = snapshot()
        docker['stations']['02']['scores'] = [2] * 5
        before = generated(validate(record(docker)))
        after = generated(validate(record(docker, kubernetes())))
        for name in ('docker.md', 'assets/overview.svg', 'assets/topics.svg', 'assets/history.svg'):
            self.assertEqual(before[name], after[name], name)
        self.assertIn('k8s-first', after['kubernetes.md'])
        self.assertNotIn('k8s-first', after['docker.md'])

    def test_empty_kubernetes_does_not_borrow_docker_points(self):
        docker = snapshot()
        docker['stations']['01']['scores'] = [2] * 5
        files = generated(validate(record(docker)))
        self.assertIn('No personal assessment recorded yet', files['kubernetes.md'])
        self.assertNotIn('<circle', files['assets/kubernetes-history.svg'])
        self.assertIn('Kubernetes fundamentals', files['assets/kubernetes-overview.svg'])

    def test_copy_selects_latest_of_requested_project(self):
        k8s = kubernetes()
        k8s['stations']['04']['scores'] = [1] * 5
        docker = snapshot()
        docker['stations']['04']['scores'] = [2] * 5
        data = validate(record(k8s, docker))
        copied = prepare(data, 'k8s-next', '2026-11-08', copy_latest=True, project='01')
        self.assertEqual(copied['project'], '01')
        self.assertEqual(copied['stations']['04']['scores'], [1] * 5)
        self.assertEqual(prepare(data, 'docker-next', '2026-11-08')['project'], '00')

    def test_copy_never_falls_back_to_another_project(self):
        with self.assertRaises(ValueError):
            prepare(record(snapshot()), 'k8s-new', '2026-11-08', copy_latest=True, project='01')
        blank = prepare(record(snapshot()), 'k8s-new', '2026-11-08', project='01')
        self.assertEqual(blank['project'], '01')
        self.assertEqual(measure(blank)['answered'], 0)

    def test_profiles_match_fifty_real_questions_and_templates(self):
        for project, profile in PROFILES.items():
            with self.subTest(project=project):
                template = json.loads((ROOT / 'docs/progress/templates' / profile['template']).read_text())
                self.assertEqual(template['project'], project)
                self.assertEqual(len(profile['stations']), 10)
                self.assertEqual(len(profile['lessons']), 10)
                for n, slug in enumerate(profile['lessons'], 1):
                    page = ROOT / profile['folder'] / f'exercises/{n:02d}-{slug}.md'
                    ids = re.findall(r'^### ((?:[DK]\d{2}|LNX|GHA|TF)-\d{2}\.\d)', page.read_text(), re.M)
                    prefix = {'00': 'D00', '01': 'K01', 'linux': 'LNX', 'github-actions': 'GHA', 'terraform': 'TF'}[project]
                    self.assertEqual(ids, [f'{prefix}-{n:02d}.{q}' for q in range(1, 6)], str(page))

    def test_kubernetes_cli_preserves_existing_docker_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / 'sessions.json'
            docker = snapshot()
            data.write_text(json.dumps(record(docker)))
            command = [sys.executable, str(ROOT / 'scripts/record_learning_session.py'),
                       '--data', str(data), '--output', str(folder / 'output')]
            prepared = subprocess.run(command + ['prepare', '--id', 'k8s-first', '--project', '01',
                                      '--date', '2026-11-08', '--draft-dir', str(folder / 'drafts')],
                                      capture_output=True, text=True)
            self.assertEqual(prepared.returncode, 0, prepared.stderr)
            saved = subprocess.run(command + ['record', str(folder / 'drafts/k8s-first.json')],
                                   capture_output=True, text=True)
            self.assertEqual(saved.returncode, 0, saved.stderr)
            result = json.loads(data.read_text())
            self.assertEqual(result['sessions'][0], docker)
            self.assertEqual(result['sessions'][1]['project'], '01')
            self.assertTrue((folder / 'output/assets/kubernetes-topics.svg').is_file())


if __name__ == '__main__':
    unittest.main()
