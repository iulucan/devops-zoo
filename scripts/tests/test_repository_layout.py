"""Public catalogue, self-contained GitOps fixtures and assessment identity contracts."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning_progress import PROFILES, project_sessions
from record_learning_session import prepare
from repository_index import ROOT, learning_projects

class LayoutTests(unittest.TestCase):
    def test_topic_catalogue_matches_public_layout(self):
        expected = ['linux','docker','github-actions','terraform','ansible','kubernetes',
                    'helm','jenkins','argo','monitoring','k8s','k8s-certifications']
        self.assertEqual([p['path'] for p in learning_projects()], expected)
        self.assertFalse(list(ROOT.glob('Project*')))
        for certification in ('CKA','CKAD','CKS'):
            self.assertTrue((ROOT/'k8s-certifications'/certification/'README.md').is_file())

    def test_gitops_uses_current_public_paths_and_reachable_revisions(self):
        argo = 'argo/argocd/runtime/'
        revisions = json.loads((ROOT/argo/'revisions.json').read_text())
        self.assertEqual(revisions['scope'], argo+'desired')
        child = (ROOT/argo/'bootstrap-chart/templates/child.yaml').read_text()
        self.assertIn('path: '+revisions['scope'], child)
        for name in ('healthy','broken','reverted'):
            subprocess.run(['git','cat-file','-e',revisions[name]+':'+revisions['scope']+'/configmap.yaml'],cwd=ROOT,check=True,capture_output=True)

    def test_semantic_selectors_preserve_saved_assessment_keys(self):
        empty = {'schema_version': 1, 'learner': 'iulucan', 'sessions': []}
        docker = prepare(empty, 'docker-new', '2026-11-08', project='docker')
        k8s = prepare(empty, 'k8s-new', '2026-11-08', project='kubernetes')
        self.assertEqual((docker['project'], k8s['project']), ('00', '01'))
        self.assertEqual(PROFILES['00']['folder'], 'docker')
        self.assertEqual(PROFILES['01']['folder'], 'kubernetes')
        saved = {**empty, 'sessions': [docker, k8s]}
        self.assertEqual(project_sessions(saved, 'docker'), project_sessions(saved, '00'))
        self.assertEqual(project_sessions(saved, 'kubernetes'), project_sessions(saved, '01'))
        self.assertEqual(prepare(empty, 'legacy-docker', '2026-11-08', project='00')['project'], '00')
        self.assertEqual(prepare(empty, 'legacy-k8s', '2026-11-08', project='01')['project'], '01')

    def test_legacy_cli_explains_the_topic_without_relabeling_the_draft(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / 'sessions.json'
            data.write_text(json.dumps({'schema_version': 1, 'learner': 'iulucan', 'sessions': []}))
            result = subprocess.run([
                sys.executable, str(ROOT / 'scripts/record_learning_session.py'),
                '--data', str(data), 'prepare', '--id', 'compatibility-check', '--date', '2026-11-08',
                '--project', '01', '--draft-dir', folder,
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('means Kubernetes', result.stderr)
            self.assertIn('--project kubernetes', result.stderr)
            draft = json.loads((Path(folder) / 'compatibility-check.json').read_text())
            self.assertEqual(draft['project'], '01')


if __name__ == '__main__':
    unittest.main()
