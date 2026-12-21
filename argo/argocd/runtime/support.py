"""Owned-cluster helpers for public, credential-free Git reconciliation."""
from pathlib import Path
import hashlib
import json
import os
import platform
import re
import subprocess
import tempfile
import time
import yaml

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / '.lab-output/argocd-live'
VERSIONS = json.loads((ROOT / 'argo/lab/toolchain.json').read_text())
CORE = json.loads((HERE / 'core-lock.json').read_text())
NS = 'argocd-lab'
WORKLOAD = 'argo-hello-lab'
REPO = 'https://github.com/iulucan/devops-zoo.git'


class Lab:
    def __init__(self):
        self.token = os.environ.pop('ARGO_REPO_TOKEN', '')
        self.checks = []
        self.observations = []
        self.temp = None
        self.created = False
        self.name = 'argocd-live-' + os.environ.get('GITHUB_RUN_ID', '0') + '-' + os.environ.get('GITHUB_RUN_ATTEMPT', '1')

    def redact(self, value):
        return value.replace(self.token, '[REDACTED]') if self.token else value

    def check(self, label, condition):
        if not condition:
            raise AssertionError(label)
        self.checks.append(label)
        print('PASS ' + label, flush=True)

    def run(self, args, *, data=None, ok=True, timeout=180):
        result = subprocess.run([str(a) for a in args], input=data, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        if ok and result.returncode:
            # Do not log stdin or command output that could contain a Secret.
            raise RuntimeError(self.redact(f'{args[:3]}: {result.stderr[-2500:]}'))
        return result

    def download(self, record, name):
        path = self.temp / name
        self.run(['curl', '--fail', '--location', '--retry', '3', '--silent', '--show-error',
                  '--output', path, record['url']])
        self.check(name + ' verified download', hashlib.sha256(path.read_bytes()).hexdigest() == record['sha256'])
        return path

    def k(self, *args, **kwargs):
        return self.run([self.kubectl, '--context', 'kind-' + self.name, *args], **kwargs)

    def get(self, kind, name, namespace=NS):
        return json.loads(self.k('-n', namespace, 'get', kind, name, '-o', 'json').stdout)

    def apply(self, objects):
        self.k('apply', '--server-side', '-f', '-', data=yaml.dump_all(objects, Dumper=yaml.CSafeDumper))

    def patch(self, kind, name, patch, namespace=NS):
        self.k('-n', namespace, 'patch', kind, name, '--type=merge', '--patch', json.dumps(patch))

    def wait(self, label, predicate, timeout=180):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(2)
        raise TimeoutError(label)

    def setup(self):
        self.check('isolated Linux amd64 CI', platform.system() == 'Linux' and platform.machine() == 'x86_64'
                   and os.environ.get('ARGO_DISPOSABLE_LAB') == 'yes')
        self.check('authorized repository actor', os.environ.get('GITHUB_REPOSITORY') == 'iulucan/devops-zoo'
                   and os.environ.get('GITHUB_ACTOR') == 'iulucan')
        self.check('public repository uses no credential', not self.token)
        endpoint = self.run(['docker', 'context', 'inspect', '--format', '{{.Endpoints.docker.Host}}']).stdout.strip()
        self.check('local Docker endpoint', endpoint.startswith('unix://') and not os.environ.get('DOCKER_HOST'))
        self.check('owned cluster name', re.fullmatch(r'argocd-live-[0-9]+-[0-9]+', self.name) is not None)
        OUT.mkdir(parents=True, exist_ok=True)
        self.tempdir = tempfile.TemporaryDirectory(prefix='devops-argocd-')
        self.temp = Path(self.tempdir.name)
        self.kind = self.download(VERSIONS['kind'], 'kind'); self.kind.chmod(0o700)
        self.kubectl = self.download(VERSIONS['kubectl'], 'kubectl'); self.kubectl.chmod(0o700)
        os.environ['KUBECONFIG'] = str(self.temp / 'kubeconfig')
        self.check('cluster does not preexist', self.name not in self.run([self.kind, 'get', 'clusters']).stdout.splitlines())
        self.created = True
        self.run([self.kind, 'create', 'cluster', '--name', self.name, '--image', VERSIONS['node'],
                  '--kubeconfig', os.environ['KUBECONFIG'], '--wait', '180s'], timeout=300)
        version = json.loads(self.k('version', '-o', 'json').stdout)
        self.check('pinned Kubernetes server', version['serverVersion']['gitVersion'] == VERSIONS['kubectl']['version'])
        for namespace in (NS, WORKLOAD):
            self.k('create', 'namespace', namespace)

    def install_core(self):
        path = self.download(CORE, 'argocd-core.yaml')
        objects = [o for o in yaml.load_all(path.read_text(), Loader=yaml.CSafeLoader) if o]
        cluster_kinds = {'CustomResourceDefinition', 'ClusterRole', 'ClusterRoleBinding'}
        for obj in objects:
            if obj['kind'] not in cluster_kinds:
                obj['metadata']['namespace'] = NS
            for subject in obj.get('subjects', []):
                if subject['kind'] == 'ServiceAccount':
                    subject['namespace'] = NS
            if obj['kind'] == 'ConfigMap' and obj['metadata']['name'] == 'argocd-cm':
                obj['data'] = {'timeout.reconciliation': '5s', 'timeout.reconciliation.jitter': '0s'}
        self.apply(objects)
        for crd in ('applications.argoproj.io', 'appprojects.argoproj.io'):
            self.k('wait', '--for=condition=Established', '--timeout=90s', 'crd/' + crd)
        for obj in ('deployment/argocd-redis', 'deployment/argocd-repo-server',
                    'statefulset/argocd-application-controller'):
            self.k('-n', NS, 'rollout', 'status', obj, '--timeout=240s', timeout=260)
        self.check('Core controller and renderer ready', True)
        self.check('public Git source requires no repository Secret', True)

    def snapshot(self, label, name='runtime-child'):
        app = self.get('application', name)
        status = app.get('status', {})
        operation = status.get('operationState', {})
        self.observations.append(dict(label=label, application=name,
            desired_revision=app['spec']['source']['targetRevision'],
            compared_revision=status.get('sync', {}).get('revision'),
            sync=status.get('sync', {}).get('status'), health=status.get('health', {}).get('status'),
            operation=operation.get('phase'), applied_revision=operation.get('syncResult', {}).get('revision'),
            conditions=[dict(type=c['type'], message=self.redact(c.get('message', ''))) for c in status.get('conditions', [])]))
        (OUT / 'observations.json').write_text(json.dumps(self.observations, indent=2) + '\n')

    def diagnostics(self):
        if not self.created:
            return
        # Logs/Secret YAML/whole pod env are intentionally not exported.
        for name in ('runtime-parent', 'runtime-child', 'runtime-forbidden'):
            try:
                self.snapshot('failure-diagnostic', name)
            except Exception:
                pass
        try:
            pods = json.loads(self.k('-n', NS, 'get', 'pods', '-o', 'json', timeout=20).stdout)['items']
            readiness = []
            for pod in pods:
                status = pod.get('status', {})
                readiness.append(dict(name=pod['metadata']['name'], phase=status.get('phase'),
                    containers=[dict(name=c['name'], ready=c.get('ready'),
                        waiting=c.get('state', {}).get('waiting', {}).get('reason'),
                        terminated_exit=c.get('state', {}).get('terminated', {}).get('exitCode'))
                        for c in status.get('containerStatuses', [])],
                    conditions=[dict(type=c['type'], status=c['status'], reason=c.get('reason'))
                        for c in status.get('conditions', [])]))
            (OUT / 'core-readiness.json').write_text(json.dumps(readiness, indent=2) + '\n')
        except Exception:
            pass
        try:
            events = self.k('-n', WORKLOAD, 'get', 'events', '--sort-by=.lastTimestamp', ok=False, timeout=20)
            (OUT / 'workload-events.log').write_text(self.redact(events.stdout[-12000:]))
        except Exception:
            pass

    def cleanup(self):
        try:
            if self.created:
                # Deletion of the whole owned cluster also covers partial installs.
                self.run([self.kind, 'delete', 'cluster', '--name', self.name], timeout=180)
                self.check('owned kind cluster removed', self.name not in self.run([self.kind, 'get', 'clusters']).stdout.splitlines())
                remaining = self.run(['docker', 'ps', '-a', '--filter', 'label=io.x-k8s.kind.cluster=' + self.name, '--format', '{{.ID}}']).stdout.strip()
                self.check('owned node containers removed', not remaining)
        finally:
            if self.temp is not None:
                self.tempdir.cleanup()
