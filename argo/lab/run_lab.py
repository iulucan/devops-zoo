"""Disposable Linux/amd64 CI lab. Never reads or switches the user's kubeconfig."""
from pathlib import Path
import copy
import hashlib
import json
import os
import platform
import re
import subprocess
import tempfile
import time
import yaml
from validate_examples import validate, EXAMPLES

ROOT = Path(__file__).resolve().parents[2]
LAB = Path(__file__).resolve().parent
WF = LAB.parent / 'workflows/examples'
OUT = ROOT / '.lab-output/argo'
LOCK = json.loads((LAB / 'toolchain.json').read_text())
CHECKS = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    CHECKS.append(name)
    print('PASS ' + name, flush=True)


def run(args, *, data=None, ok=True, timeout=180):
    result = subprocess.run(args, input=data, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=timeout)
    if ok and result.returncode:
        raise RuntimeError(f'{args[0:3]}: {result.stderr[-4000:]}')
    return result


def download(key, dest):
    record = LOCK[key]
    # curl handles release redirects/retries, no ambient authorization headers.
    run(['curl', '--fail', '--location', '--retry', '3', '--silent', '--show-error',
         '--output', str(dest), record['url']], timeout=180)
    check(key + ' checksum', hashlib.sha256(dest.read_bytes()).hexdigest() == record['sha256'])
    return dest


def main():
    check('Linux amd64 runner', platform.system() == 'Linux' and platform.machine() == 'x86_64')
    check('CI opt-in', os.environ.get('ARGO_DISPOSABLE_LAB') == 'yes')
    endpoint = run(['docker', 'context', 'inspect', '--format', '{{.Endpoints.docker.Host}}']).stdout.strip()
    check('local Docker endpoint', endpoint.startswith('unix://') and not os.environ.get('DOCKER_HOST'))
    run(['docker', 'info'], timeout=30)
    validate()
    check('restricted Argo CD policy and negative destination', True)
    check('Helm values render', True)
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory(prefix='devops-argo-') as scratch:
        temp = Path(scratch)
        kind = download('kind', temp / 'kind'); kind.chmod(0o700)
        kubectl = download('kubectl', temp / 'kubectl'); kubectl.chmod(0o700)
        # Both subprocesses inherit only this disposable path, not ~/.kube/config.
        os.environ['KUBECONFIG'] = str(temp / 'kubeconfig')
        name = 'argo-learning-' + os.environ.get('GITHUB_RUN_ID', str(os.getpid())) + '-' + os.environ.get('GITHUB_RUN_ATTEMPT', '1')
        check('safe cluster name', re.fullmatch(r'argo-learning-[0-9]+-[0-9]+', name) is not None)
        check('cluster name unused', name not in run([str(kind), 'get', 'clusters']).stdout.splitlines())
        attempted = False
        def k(*args, data=None, ok=True, timeout=180):
            return run([str(kubectl), '--context', 'kind-' + name, *args], data=data, ok=ok, timeout=timeout)
        def apply(objects):
            k('apply', '--server-side', '-f', '-', data=yaml.dump_all(objects, Dumper=yaml.CSafeDumper))
        def submit(filename, wf_name, overrides=None):
            body = yaml.safe_load((WF / filename).read_text())
            body['metadata']['name'] = wf_name
            if overrides:
                body['spec']['arguments'] = {'parameters': [{'name': key, 'value': value} for key, value in overrides.items()]}
            k('create', '-f', '-', data=yaml.safe_dump(body))
            deadline = time.monotonic() + 240
            while time.monotonic() < deadline:
                obj = json.loads(k('-n', 'argo', 'get', 'workflow', wf_name, '-o', 'json').stdout)
                if obj.get('status', {}).get('phase') in ('Succeeded', 'Failed', 'Error'):
                    break
                time.sleep(2)
            else:
                raise TimeoutError(wf_name)
            # Retain controlled status evidence; no kubeconfig, Secret, token or pod env dump.
            status = obj['status']
            nodes = list(status.get('nodes', {}).values())
            result = dict(name=wf_name, phase=status['phase'], nodes=[{key: n[key] for key in
                ('name', 'displayName', 'type', 'phase', 'templateName', 'startedAt', 'finishedAt', 'message', 'outputs') if key in n} for n in nodes])
            results.append(result)
            (OUT / 'outcomes.json').write_text(json.dumps(results, indent=2) + '\n')
            return status, nodes
        try:
            attempted = True  # A failed create can still leave a cluster needing cleanup.
            run([str(kind), 'create', 'cluster', '--name', name, '--image', LOCK['node'],
                 '--kubeconfig', os.environ['KUBECONFIG'], '--wait', '180s'], timeout=300)
            version = json.loads(k('version', '-o', 'json').stdout)
            check('owned cluster reachable', version['serverVersion']['gitVersion'] == 'v1.35.8')
            k('create', 'namespace', 'argo'); k('create', 'namespace', 'argocd-lab')
            manifests = download('workflows', temp / 'workflows.yaml')
            objects = [o for o in yaml.load_all(manifests.read_text(), Loader=yaml.CSafeLoader) if o]
            # The namespaced controller is enough. No UI/server/login service.
            objects = [o for o in objects if not o['metadata']['name'].startswith('argo-server')]
            for obj in objects:
                if obj['kind'] not in ('CustomResourceDefinition', 'PriorityClass'):
                    obj['metadata']['namespace'] = 'argo'
                if obj['kind'] == 'RoleBinding':
                    for subject in obj.get('subjects', []):
                        if subject['kind'] == 'ServiceAccount':
                            subject['namespace'] = 'argo'
            apply(objects)
            crds = [o['metadata']['name'] for o in objects if o['kind'] == 'CustomResourceDefinition']
            for crd in crds:
                k('wait', '--for=condition=Established', '--timeout=90s', 'crd/' + crd)
            k('-n', 'argo', 'rollout', 'status', 'deployment/workflow-controller', '--timeout=240s', timeout=260)
            deployments = json.loads(k('-n', 'argo', 'get', 'deployments', '-o', 'json').stdout)
            check('controller ready and UI absent',
                  {item['metadata']['name'] for item in deployments['items']} == {'workflow-controller'})
            for key in ('argocd_application', 'argocd_project'):
                path = download(key, temp / (key + '.yaml'))
                apply(list(yaml.load_all(path.read_text(), Loader=yaml.CSafeLoader)))
            for crd in ('applications.argoproj.io', 'appprojects.argoproj.io'):
                k('wait', '--for=condition=Established', '--timeout=60s', 'crd/' + crd)
            manifests = [yaml.safe_load((EXAMPLES / f).read_text()) for f in
                         ('project.yaml', 'bootstrap-project.yaml', 'parent.yaml', 'children/hello.yaml')]
            k('apply', '--server-side', '--dry-run=server', '-f', '-', data=yaml.safe_dump_all(manifests))
            check('Argo CD CRD server validation', True)
            bad = copy.deepcopy(manifests[-1]); bad['spec']['destination']['server'] = 42
            check('Argo CD invalid type rejected', k('apply', '--server-side', '--dry-run=server', '-f', '-', data=yaml.safe_dump(bad), ok=False).returncode != 0)
            # Applications are dry-run only: no CD controller, repo credentials or sync.
            rendered = validate()
            k('create', 'namespace', 'argo-hello-lab')
            k('apply', '--dry-run=server', '-n', 'argo-hello-lab', '-f', '-', data=yaml.safe_dump_all(rendered))
            check('rendered Kubernetes objects server validation', True)
            apply(list(yaml.safe_load_all((WF / 'rbac.yaml').read_text())))
            actor = '--as=system:serviceaccount:argo:lab-runner'
            for verb, resource, expected in [('create', 'workflowtaskresults.argoproj.io', True), ('patch', 'workflowtaskresults.argoproj.io', True), ('get', 'secrets', False), ('create', 'deployments.apps', False), ('delete', 'pods', False)]:
                response = k('-n', 'argo', 'auth', 'can-i', verb, resource, actor, ok=False)
                check(f'executor {verb} {resource} = {expected}', (response.stdout.strip() == 'yes') == expected)
            apply([yaml.safe_load((WF / 'dag-template.yaml').read_text())])
            for wf_name, message in [('dag-default', 'hello argo'), ('dag-custom', 'DevOps data with spaces; $(kept-as-data)')]:
                status, nodes = submit('dag-run.yaml', wf_name, {'message': message})
                pods = [n for n in nodes if n['type'] == 'Pod']
                check(wf_name + ' four successful task pods', status['phase'] == 'Succeeded' and len(pods) == 4 and all(n['phase'] == 'Succeeded' for n in pods))
                by_template = {n['templateName']: n for n in pods}
                receipt = by_template['finish']['outputs']['parameters'][0]['value']
                check(wf_name + ' exact data receipt', receipt == message + '|' + hashlib.sha256(message.encode()).hexdigest())
                check(wf_name + ' dependency ordering', all(by_template[n]['startedAt'] >= by_template['prepare']['finishedAt'] for n in ('check', 'fingerprint')) and all(by_template['finish']['startedAt'] >= by_template[n]['finishedAt'] for n in ('check', 'fingerprint')))
            for mode, phases in [('recover', ['Failed', 'Succeeded']), ('fail', ['Failed'] * 3)]:
                status, nodes = submit('retry-demo.yaml', 'retry-' + mode, {'mode': mode})
                pods = sorted([n for n in nodes if n['type'] == 'Pod'], key=lambda n: n['name'])
                check('retry ' + mode + ' bounded attempts', [n['phase'] for n in pods] == phases and status['phase'] == ('Succeeded' if mode == 'recover' else 'Failed'))
            status, nodes = submit('failure-gate.yaml', 'failure-gate')
            check('failure blocks dependent pod', status['phase'] == 'Failed' and not any(n['type'] == 'Pod' and n.get('templateName') == 'after' for n in nodes))
            check('exit handler succeeds after failure', any(n['type'] == 'Pod' and n.get('templateName') == 'cleanup' and n['phase'] == 'Succeeded' for n in nodes))
        except BaseException:
            # Bounded controller/event diagnostics only, no Secrets/kubeconfig export.
            for label, args in [('controller', ('-n','argo','logs','deployment/workflow-controller','--tail=100')), ('events', ('-n','argo','get','events','--sort-by=.lastTimestamp'))]:
                try:
                    response = k(*args, ok=False, timeout=20)
                    (OUT / (label + '.log')).write_text(response.stdout[-20000:] + response.stderr[-2000:])
                except Exception:
                    pass
            raise
        finally:
            if attempted:
                run([str(kind), 'delete', 'cluster', '--name', name], timeout=180)
                check('owned cluster removed', name not in run([str(kind), 'get', 'clusters']).stdout.splitlines())
                containers = run(['docker', 'ps', '-a', '--filter', 'label=io.x-k8s.kind.cluster=' + name, '--format', '{{.ID}}']).stdout.strip()
                check('owned node containers removed', not containers)
    summary = dict(checks=CHECKS, check_count=len(CHECKS), cleanup_verified=True,
                   argo_cd_reconciled=False, argo_workflows_executed=True,
                   versions={key: LOCK[key]['version'] for key in ('kind', 'kubectl', 'workflows', 'argocd_application')},
                   workflow_phases={r['name']: r['phase'] for r in results})
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print('PASS persisted summary after cleanup', flush=True)


if __name__ == '__main__':
    main()
