"""Git history and Helm schema checks that require no cluster or credentials."""
import json
import subprocess
import unittest
import yaml
from support import HERE, ROOT


class SourceContracts(unittest.TestCase):
    def test_fault_is_valid_kubernetes_shape_and_revert_restores_files(self):
        revisions = json.loads((HERE / 'revisions.json').read_text())
        for key, release in [('healthy','v1'), ('broken','broken'), ('reverted','v1')]:
            prefix = revisions[key] + ':' + revisions['scope'] + '/'
            cm = yaml.safe_load(subprocess.check_output(['git','show',prefix+'configmap.yaml'], cwd=ROOT, text=True))
            self.assertEqual((cm['apiVersion'], cm['kind'], cm['data']['RELEASE']), ('v1','ConfigMap',release))
            deployment = yaml.safe_load(subprocess.check_output(['git','show',prefix+'deployment.yaml'], cwd=ROOT, text=True))
            self.assertEqual(deployment['spec']['template']['metadata']['annotations']['learning.devops/release'], release)
            self.assertEqual(deployment['spec']['strategy']['type'], 'Recreate')
        self.assertEqual(subprocess.check_output(['git','diff',revisions['healthy'],revisions['reverted'],'--',revisions['scope']], cwd=ROOT, text=True), '')
        message = subprocess.check_output(['git','show','-s','--format=%B',revisions['reverted']], cwd=ROOT, text=True)
        self.assertIn('This reverts commit '+revisions['broken'], message)

    def test_bootstrap_schema_rejects_mutable_revision(self):
        result = subprocess.run(['helm','template','runtime-parent',str(HERE/'bootstrap-chart'),
                                 '--set-string','workloadRevision=main'], text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('workloadRevision', result.stderr)

    def test_bootstrap_renders_only_restricted_manual_child(self):
        result = subprocess.check_output(['helm','template','runtime-parent',str(HERE/'bootstrap-chart')], text=True)
        objects = [o for o in yaml.safe_load_all(result) if o]
        self.assertEqual(len(objects), 1)
        app = objects[0]
        self.assertEqual((app['kind'],app['metadata']['namespace'],app['spec']['project']), ('Application','argocd-lab','hello-lab'))
        self.assertEqual(app['spec']['source']['repoURL'], 'https://github.com/iulucan/devops-zoo.git')
        self.assertEqual(app['spec']['destination']['namespace'], 'argo-hello-lab')
        self.assertNotIn('automated', app['spec'].get('syncPolicy', {}))
        self.assertFalse(app['metadata'].get('finalizers'))


if __name__ == '__main__':
    unittest.main()
