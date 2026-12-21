"""Public-Git reconciliation, drift, denial and Git-revert recovery."""
import copy
import json
import os
import re
import socket
import subprocess
import time
import urllib.error
import urllib.request
import yaml
from support import Lab, HERE, ROOT, OUT, NS, WORKLOAD, CORE


def validate_history(lab):
    revisions = json.loads((HERE / 'revisions.json').read_text())
    for key in ('healthy', 'broken', 'reverted'):
        lab.check(key + ' immutable revision', re.fullmatch('[0-9a-f]{40}', revisions[key]) is not None)
    scope = revisions['scope']
    def file_at(key, name):
        value = lab.run(['git', 'show', revisions[key] + ':' + scope + '/' + name]).stdout
        return yaml.safe_load(value)
    for key, release in [('healthy', 'v1'), ('broken', 'broken'), ('reverted', 'v1')]:
        config = file_at(key, 'configmap.yaml')
        deploy = file_at(key, 'deployment.yaml')
        lab.check(key + ' expected desired state', config['apiVersion'] == 'v1'
                  and config['data']['RELEASE'] == release
                  and deploy['spec']['template']['metadata']['annotations']['learning.devops/release'] == release)
    lab.run(['git', 'merge-base', '--is-ancestor', revisions['healthy'], revisions['broken']])
    lab.run(['git', 'merge-base', '--is-ancestor', revisions['broken'], revisions['reverted']])
    lab.check('Git revert restores exact desired files', not lab.run([
        'git', 'diff', revisions['healthy'], revisions['reverted'], '--', scope]).stdout)
    message = lab.run(['git', 'show', '-s', '--format=%B', revisions['reverted']]).stdout
    lab.check('recovery is an actual Git revert', 'This reverts commit ' + revisions['broken'] in message)
    return revisions


def sync(lab, name, revision, suffix=""):
    previous = lab.get('application', name).get('status', {}).get('operationState', {}).get('finishedAt')
    lab.patch('application', name, {'operation': {'initiatedBy': {'username': 'iulucan'},
              'sync': {'revision': revision, 'prune': False}}})
    def finished():
        app = lab.get('application', name)
        state = app.get('status', {}).get('operationState', {})
        if state.get('finishedAt') and state['finishedAt'] != previous:
            if state.get('phase') != 'Succeeded':
                raise AssertionError('sync failed: ' + name + ': ' + lab.redact(state.get('message', '')))
            return not app.get('operation')
        return False
    lab.wait('sync operation ' + name, finished)
    state = lab.get('application', name)['status']['operationState']
    lab.check(name + ' sync applied ' + revision[:8] + suffix, state['syncResult']['revision'] == revision)


def healthy(lab, revision, suffix=""):
    def ready():
        status = lab.get('application', 'runtime-child').get('status', {})
        return status.get('sync', {}).get('revision') == revision and status.get('sync', {}).get('status') == 'Synced' and status.get('health', {}).get('status') == 'Healthy'
    lab.wait('child sync and readiness', ready)
    deploy = lab.get('deployment', 'gitops-runtime', WORKLOAD)
    lab.check('healthy ready replica at ' + revision[:8] + suffix, deploy['spec']['replicas'] == 1
              and deploy['status'].get('availableReplicas') == 1
              and deploy['status'].get('observedGeneration', 0) >= deploy['metadata']['generation'])


def http_probe(lab, label, expected):
    with socket.socket() as reserve:
        reserve.bind(('127.0.0.1', 0)); port = reserve.getsockname()[1]
    command = [str(lab.kubectl), '--context', 'kind-' + lab.name, '-n', WORKLOAD,
               'port-forward', 'service/gitops-runtime', f'{port}:80', '--address=127.0.0.1']
    with open(lab.temp / 'port-forward.log', 'w') as log:
        proc = subprocess.Popen(command, stdout=log, stderr=log)
        body = None
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                try:
                    with urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=1) as response:
                        body = response.read().decode()
                    break
                except (urllib.error.URLError, OSError):
                    if proc.poll() is not None:
                        break
                    time.sleep(0.5)
            lab.check(label, body == expected if expected is not None else body is None)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill(); proc.wait(timeout=5)
            with socket.socket() as probe:
                probe.settimeout(1)
                lab.check(label + ' listener cleaned', probe.connect_ex(('127.0.0.1', port)) != 0)


def select_child_revision(lab, source_sha, revision):
    lab.patch('application', 'runtime-parent', {'spec': {'source': {'helm': {'parameters': [
        {'name': 'workloadRevision', 'value': revision}]}}}})
    sync(lab, 'runtime-parent', source_sha, ' selecting ' + revision[:8])
    lab.wait('parent updates child revision', lambda: lab.get('application', 'runtime-child')['spec']['source']['targetRevision'] == revision)
    lab.check('parent selects child ' + revision[:8], True)


def exercise(lab, revisions, source_sha):
    examples = HERE.parent / 'examples'
    lab.apply([yaml.safe_load((examples / name).read_text()) for name in ('project.yaml', 'bootstrap-project.yaml')])
    parent = yaml.safe_load((HERE / 'parent.yaml').read_text())
    parent['spec']['source']['targetRevision'] = source_sha
    parent['spec']['source']['helm'] = {'parameters': [{'name': 'workloadRevision', 'value': revisions['healthy']}]}
    lab.apply([parent])
    sync(lab, 'runtime-parent', source_sha)
    lab.wait('parent creates child Application', lambda: bool(lab.k('-n', NS, 'get', 'application', 'runtime-child', '--ignore-not-found', '-o', 'name').stdout.strip()))
    child = lab.get('application', 'runtime-child')
    lab.check('app-of-apps child project and revision', child['spec']['project'] == 'hello-lab'
              and child['spec']['source']['targetRevision'] == revisions['healthy'])
    sync(lab, 'runtime-child', revisions['healthy']); healthy(lab, revisions['healthy'])
    http_probe(lab, 'initial Service HTTP v1', 'v1\n'); lab.snapshot('initial-public-Git-sync')

    # Manual sync policy: detect live drift, retain it, then reconcile explicitly.
    lab.patch('deployment', 'gitops-runtime', {'spec': {'replicas': 2}}, WORKLOAD)
    lab.wait('two drifted ready replicas', lambda: lab.get('deployment', 'gitops-runtime', WORKLOAD).get('status', {}).get('availableReplicas') == 2)
    lab.patch('application', 'runtime-child', {'metadata': {'annotations': {'argocd.argoproj.io/refresh': 'hard'}}})
    lab.wait('drift detected', lambda: lab.get('application', 'runtime-child').get('status', {}).get('sync', {}).get('status') == 'OutOfSync')
    time.sleep(8)
    lab.check('manual policy detects and preserves replica drift', lab.get('deployment', 'gitops-runtime', WORKLOAD)['spec']['replicas'] == 2)
    lab.snapshot('manual-drift-out-of-sync')
    sync(lab, 'runtime-child', revisions['healthy'], ' after drift')
    healthy(lab, revisions['healthy'], ' after drift')
    lab.check('manual drift repaired to one replica', lab.get('deployment', 'gitops-runtime', WORKLOAD)['spec']['replicas'] == 1)

    denied = copy.deepcopy(lab.get('application', 'runtime-child'))
    denied = {key: denied[key] for key in ('apiVersion', 'kind', 'spec')}
    denied['metadata'] = {'name': 'runtime-forbidden', 'namespace': NS}
    denied['spec']['destination']['namespace'] = 'kube-system'
    lab.apply([denied])
    def rejected():
        conditions = lab.get('application', 'runtime-forbidden').get('status', {}).get('conditions', [])
        return any(c['type'] == 'InvalidSpecError'
                   and "namespace 'kube-system'" in c.get('message', '')
                   and "project 'hello-lab'" in c.get('message', '')
                   and 'allowed destinations' in c.get('message', '') for c in conditions)
    lab.wait('controller rejects forbidden destination', rejected)
    lab.check('real AppProject destination rejection', True)
    lab.check('no forbidden workload created', not lab.k('-n', 'kube-system', 'get', 'deployment', 'gitops-runtime', '--ignore-not-found', '-o', 'name').stdout.strip())
    lab.snapshot('project-denied', 'runtime-forbidden')

    select_child_revision(lab, source_sha, revisions['broken'])
    sync(lab, 'runtime-child', revisions['broken'])
    lab.wait('controlled rollout degraded', lambda: lab.get('application', 'runtime-child').get('status', {}).get('health', {}).get('status') == 'Degraded', timeout=180)
    pods = json.loads(lab.k('-n', WORKLOAD, 'get', 'pods', '-l', 'app=gitops-runtime', '-o', 'json').stdout)['items']
    lab.check('broken Git revision exits 42', any(
        any((c.get('lastState', {}).get('terminated', {}).get('exitCode') == 42 or c.get('state', {}).get('terminated', {}).get('exitCode') == 42)
            for c in pod.get('status', {}).get('containerStatuses', [])) for pod in pods))
    slices = json.loads(lab.k('-n', WORKLOAD, 'get', 'endpointslices', '-l', 'kubernetes.io/service-name=gitops-runtime', '-o', 'json').stdout)['items']
    lab.check('broken revision has no ready Service endpoints', not any(
        endpoint.get('conditions', {}).get('ready', True) for item in slices for endpoint in item.get('endpoints', [])))
    http_probe(lab, 'broken revision cannot serve HTTP', None); lab.snapshot('broken-Git-revision')

    select_child_revision(lab, source_sha, revisions['reverted'])
    sync(lab, 'runtime-child', revisions['reverted']); healthy(lab, revisions['reverted'])
    http_probe(lab, 'Git revert restores Service HTTP v1', 'v1\n'); lab.snapshot('Git-revert-recovered')
    lab.check('recovered compared revision is the revert commit', lab.get('application', 'runtime-child')['status']['sync']['revision'] == revisions['reverted'])

    lab.k('-n', NS, 'delete', 'application', 'runtime-parent', 'runtime-child', 'runtime-forbidden', '--wait=true')
    lab.check('owned Applications removed', not json.loads(lab.k('-n', NS, 'get', 'applications', '-o', 'json').stdout)['items'])
    # Examples omit deletion finalizers: demonstrate that removing the app leaves its workload.
    lab.check('no-finalizer deletion leaves workload for explicit cleanup', lab.get('deployment', 'gitops-runtime', WORKLOAD)['spec']['replicas'] == 1)
    lab.check('repository credential absent', not lab.k('-n', NS, 'get', 'secret', 'lab-repository', '--ignore-not-found', '-o', 'name').stdout.strip())
    lab.k('delete', 'namespace', WORKLOAD, '--wait=true', '--timeout=90s', timeout=100)
    lab.check('owned workload namespace removed', not lab.k('get', 'namespace', WORKLOAD, '--ignore-not-found', '-o', 'name').stdout.strip())


def main():
    lab = Lab()
    source_sha = os.environ.get('SOURCE_SHA', '')
    lab.check('exact source checkout', re.fullmatch('[0-9a-f]{40}', source_sha) is not None
              and lab.run(['git', 'rev-parse', 'HEAD']).stdout.strip() == source_sha)
    revisions = validate_history(lab)
    try:
        lab.setup(); lab.install_core(); exercise(lab, revisions, source_sha)
    except BaseException:
        lab.diagnostics()
        raise
    finally:
        lab.cleanup()
    lab.check('unique check labels', len(lab.checks) == len(set(lab.checks)))
    summary = dict(checks=lab.checks, check_count=len(lab.checks), source_sha=source_sha,
        argocd_version=CORE['version'], public_repository='iulucan/devops-zoo',
        owned_context='kind-' + lab.name, controller_namespace=NS, workload_namespace=WORKLOAD,
        kubeconfig_exported=False,
        revisions=revisions, public_git_reconciled=True, app_of_apps_executed=True,
        drift_detected_and_repaired=True, forbidden_destination_rejected=True,
        broken_exit_code=42, recovery_http_body='v1\n', repository_secret_absent=True,
        cleanup_verified=True, api_server_login_tested=False, auto_prune_tested=False)
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print('PASS completed live GitOps lab after cleanup', flush=True)


if __name__ == '__main__':
    main()
