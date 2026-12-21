#!/usr/bin/env python3
"""Verify Service selector/targetPort failure and recovery in one owned kind namespace."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
import uuid

PROJECT = Path(__file__).resolve().parents[1]


def verify(context, evidence):
    namespace = 'k8s01-cap-' + uuid.uuid4().hex[:12]
    owned = False
    report = {'schema_version': 1, 'context': context, 'namespace': namespace,
              'source_revision': os.environ.get('GITHUB_SHA'), 'checks': [],
              'cleanup_verified': False, 'success': False}

    def kubectl(*args, stdin=None):
        result = subprocess.run(['kubectl', '--context', context, '--namespace', namespace, *args],
                                input=stdin, capture_output=True, text=True, timeout=180)
        if result.returncode:
            raise RuntimeError('kubectl ' + ' '.join(args[:3]) + ': ' + result.stderr.strip())
        return result.stdout

    def get(*args):
        return json.loads(kubectl('get', *args, '-o', 'json'))

    def wait_for(description, predicate, seconds=90):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(2)
        raise RuntimeError('timeout: ' + description)

    def mark(message):
        report['checks'].append(message)
        print('PASS: ' + message, flush=True)

    def healthy_uids():
        pods = get('pods', '-l', 'app.kubernetes.io/name=devops-hello')['items']
        if len(pods) != 2 or any(not any(c['type'] == 'Ready' and c['status'] == 'True'
                                       for c in p.get('status', {}).get('conditions', [])) for p in pods):
            raise RuntimeError('expected two Ready application Pods')
        return sorted(p['metadata']['uid'] for p in pods)

    def slices():
        return get('endpointslices', '-l', 'kubernetes.io/service-name=hello')['items']

    def backend_state(port):
        items = slices()
        ready = [endpoint for item in items for endpoint in item.get('endpoints', [])
                 if endpoint.get('conditions', {}).get('ready') is True]
        return (len(ready) == 2 and all(
            any(p.get('port') == port for p in item.get('ports', []))
            for item in items if item.get('endpoints')))

    def patch(selector, target):
        value = {'spec': {'selector': {'app.kubernetes.io/name': selector},
                          'ports': [{'name': 'http', 'port': 8080, 'targetPort': target, 'protocol': 'TCP'}]}}
        kubectl('patch', 'service', 'hello', '--type=merge', '-p', json.dumps(value))

    def request(name, expected_success):
        # This client runs inside the cluster, so it exercises Service DNS and routing.
        pod = {'apiVersion': 'v1', 'kind': 'Pod', 'metadata': {'name': name}, 'spec': {
            'restartPolicy': 'Never', 'automountServiceAccountToken': False,
            'securityContext': {'runAsNonRoot': True, 'runAsUser': 65534,
                                'seccompProfile': {'type': 'RuntimeDefault'}},
            'containers': [{'name': 'request', 'image': 'busybox:1.37.0',
                            'command': ['wget', '-T', '3', '-t', '1', '-qO-', 'http://hello:8080/healthz'],
                            'securityContext': {'allowPrivilegeEscalation': False,
                                                'readOnlyRootFilesystem': True,
                                                'capabilities': {'drop': ['ALL']}},
                            'resources': {'requests': {'cpu': '5m', 'memory': '8Mi'},
                                          'limits': {'cpu': '100m', 'memory': '32Mi'}}}]}}
        kubectl('create', '-f', '-', stdin=json.dumps(pod))
        wait_for(name + ' terminal phase', lambda: get('pod', name).get('status', {}).get('phase')
                 in ('Succeeded', 'Failed'))
        status = get('pod', name)['status']
        terminated = status['containerStatuses'][0]['state']['terminated']
        logs = kubectl('logs', name)
        if expected_success:
            if status['phase'] != 'Succeeded' or terminated['exitCode'] != 0 or logs.strip() != 'ok':
                raise RuntimeError(name + ' did not return exact healthy HTTP body')
        elif (status['phase'] != 'Failed' or terminated['exitCode'] != 1 or
              not any(message in logs.lower() for message in ("can't connect", 'timed out', 'connection refused'))):
            raise RuntimeError(name + ' did not produce the expected wget network failure')
        return {'pod': name, 'phase': status['phase'], 'exit_code': terminated['exitCode'],
                'log': logs.strip()}

    def stable_request(name, expected_success):
        # EndpointSlice state can precede node routing convergence. Each retry has
        # a fresh bounded client Pod; only an actually observed outcome passes.
        last_error = None
        for attempt in range(1, 6):
            try:
                return request(f'{name}-{attempt}', expected_success)
            except RuntimeError as error:
                last_error = error
                time.sleep(2)
        raise RuntimeError(f'{name}: no expected HTTP outcome after five attempts: {last_error}')

    try:
        kubectl('create', 'namespace', namespace)
        owned = True
        kubectl('apply', '-f', str(PROJECT / 'operations/deployment.yaml'),
                '-f', str(PROJECT / 'operations/service.yaml'))
        kubectl('rollout', 'status', 'deployment/hello', '--timeout=120s')
        initial_uids = healthy_uids()
        report['baseline_pod_uids'] = initial_uids
        wait_for('baseline ready endpoints', lambda: backend_state(8080))
        report['baseline_request'] = stable_request('probe-baseline', True)
        mark('baseline: two Ready Pods, port 8080 endpoints and Service HTTP ok')

        patch('deliberate-no-match', 8081)
        wait_for('mismatched selector has no backend addresses',
                 lambda: all(not item.get('endpoints') for item in slices()))
        if healthy_uids() != initial_uids:
            raise RuntimeError('application Pods changed during Service-only fault')
        report['selector_fault_request'] = stable_request('probe-selector-fault', False)
        mark('bad selector: no backend addresses and failed Service request despite healthy unchanged Pods')

        patch('devops-hello', 8081)
        wait_for('matched ready endpoints resolve to wrong port', lambda: backend_state(8081))
        report['port_fault_request'] = stable_request('probe-port-fault', False)
        mark('selector restored: ready endpoints on 8081 still produce failed Service request')

        patch('devops-hello', 'http')
        wait_for('restored named port resolves to 8080', lambda: backend_state(8080))
        report['recovered_request'] = stable_request('probe-recovered', True)
        report['recovered_pod_uids'] = healthy_uids()
        if report['recovered_pod_uids'] != initial_uids:
            raise RuntimeError('application Pod replacement masked Service recovery')
        mark('named targetPort restored: Service HTTP ok with original healthy Pod UIDs')
        report['success'] = True
    except (RuntimeError, OSError, subprocess.TimeoutExpired, KeyError, ValueError) as error:
        report['error'] = str(error)
        print('FAIL: ' + str(error), flush=True)
    finally:
        if owned:
            try:
                kubectl('delete', 'namespace', namespace, '--wait=true', '--timeout=90s')
                if kubectl('get', 'namespace', namespace, '--ignore-not-found', '-o', 'name').strip():
                    raise RuntimeError('owned namespace remains after deletion')
                report['cleanup_verified'] = True
                mark('owned namespace removed and absence verified')
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
                report['cleanup_error'] = str(error)
                print('FAIL cleanup: ' + str(error), flush=True)
        report['success'] = report['success'] and report['cleanup_verified']
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text(json.dumps(report, indent=2) + '\n')
    return report['success']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('context', help='explicit owned disposable kind-* context')
    parser.add_argument('--evidence', type=Path,
                        default=PROJECT.parents[0] / '.lab-output/kubernetes-practice/summary.json')
    args = parser.parse_args()
    if not args.context.startswith('kind-') or len(args.context) <= len('kind-'):
        parser.error('this exercise requires an explicit owned kind-* context')
    raise SystemExit(0 if verify(args.context, args.evidence) else 1)


if __name__ == '__main__':
    main()
