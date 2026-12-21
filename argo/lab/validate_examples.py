"""Validate the teaching policy and Helm profile; not Argo CD reconciliation."""
from pathlib import Path
import copy
import subprocess
import yaml

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / 'argo/argocd/examples'
REPO = 'https://github.com/iulucan/devops-zoo.git'


def load(name):
    return yaml.safe_load((EXAMPLES / name).read_text())


def validate_application(app, project):
    spec, policy = app['spec'], project['spec']
    assert spec['project'] == project['metadata']['name']
    assert spec['source']['repoURL'] == REPO
    assert policy['sourceRepos'] == [REPO]
    assert spec['destination'] in policy['destinations']
    assert policy['clusterResourceWhitelist'] == []
    assert 'automated' not in spec.get('syncPolicy', {})
    assert not app['metadata'].get('finalizers')


def validate():
    child, project = load('children/hello.yaml'), load('project.yaml')
    validate_application(child, project)
    validate_application(load('parent.yaml'), load('bootstrap-project.yaml'))
    bad = copy.deepcopy(child)
    bad['spec']['destination']['namespace'] = 'kube-system'
    try:
        validate_application(bad, project)
    except AssertionError:
        pass
    else:
        raise AssertionError('policy accepted forbidden destination')
    source = child['spec']['source']
    chart = ROOT / source['path']
    values = (chart / source['helm']['valueFiles'][0]).resolve()
    assert values == EXAMPLES / 'values-lab.yaml'
    assert source['helm']['skipTests'] is True
    output = subprocess.check_output([
        'helm', 'template', 'hello-lab', str(chart), '--namespace',
        'argo-hello-lab', '--skip-tests', '-f', str(values)], text=True)
    objects = [o for o in yaml.safe_load_all(output) if o]
    allowed = {(r['group'], r['kind']) for r in project['spec']['namespaceResourceWhitelist']}
    assert {o['kind'] for o in objects} == {'Deployment', 'Service', 'ConfigMap'}
    for obj in objects:
        group = obj['apiVersion'].split('/')[0] if '/' in obj['apiVersion'] else ''
        assert (group, obj['kind']) in allowed
        assert obj['metadata'].get('namespace', 'argo-hello-lab') == 'argo-hello-lab'
    deployment = next(o for o in objects if o['kind'] == 'Deployment')
    assert deployment['spec']['replicas'] == 1
    assert deployment['metadata']['name'] == 'argo-hello'
    print('PASS restricted sources/destinations, negative policy and Helm render')
    return objects


if __name__ == '__main__':
    validate()
