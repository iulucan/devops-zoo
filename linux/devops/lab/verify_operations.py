#!/usr/bin/env python3
"""Verify real local operations; never connect SSH or start system services."""
import fcntl
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE.parents[1] / '.lab-output' / 'linux-devops'


def main():
    if platform.system() != 'Linux' or os.geteuid() == 0:
        raise SystemExit('Use non-root Ubuntu Linux for the operations runtime lab.')
    for tool in ('bash', 'flock', 'timeout', 'ss', 'ssh', 'systemd-analyze'):
        if shutil.which(tool) is None:
            raise SystemExit('Missing required lab tool: ' + tool)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summary_file = OUTPUT / 'summary.json'
    summary_file.unlink(missing_ok=True)
    root = Path(tempfile.mkdtemp(prefix='devops-linuxops.', dir='/tmp'))
    (root / '.linux-devops-owned').write_text('devops-zoo:linux-ops\n')
    inputs = root / 'inputs'
    inputs.mkdir()
    good = inputs / 'good.py'
    bad = inputs / 'unhealthy.py'
    invalid = inputs / 'invalid.py'
    good.write_text((BASE / 'lab' / 'app.py').read_text())
    bad.write_text(good.read_text().replace('HEALTHY = True', 'HEALTHY = False'))
    invalid.write_text('def invalid(:\n')
    checks = []
    child = None
    children = []

    def require(value, message):
        if not value:
            raise AssertionError(message)

    def passed(name):
        checks.append(name)
        print('PASS ' + name, flush=True)

    def command(name, args, expected=0):
        result = subprocess.run([str(x) for x in args], text=True, capture_output=True,
                                cwd=BASE, timeout=30)
        (OUTPUT / (name + '.log')).write_text(result.stdout + result.stderr)
        require(result.returncode == expected,
                f'{name}: exit {result.returncode}, expected {expected}\n{result.stdout}\n{result.stderr}')
        return result.stdout

    def release(name, action, version, payload=None, expected=0, target=None):
        args = ['bash', BASE / 'scripts' / 'release.sh', action, target or root, version]
        if payload is not None:
            args.append(payload)
        return command(name, args, expected)

    def state():
        # Lock-file timestamps are not release state; opening flock may update them.
        return {str(p.relative_to(root)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in (root / 'releases').rglob('*') if p.is_file()} | {
                    'current': (os.readlink(root / 'current'), (root / 'current').lstat().st_mtime_ns)}

    def stop():
        nonlocal child
        if child is not None:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=3)
            child = None

    def start():
        nonlocal child
        stop()
        port_file = root / 'port.txt'
        port_file.unlink(missing_ok=True)
        child = subprocess.Popen([sys.executable, '-I', str(root / 'current' / 'app.py'),
                                  '--port-file', str(port_file)], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
        children.append(child)
        for _ in range(80):
            value = port_file.read_text() if port_file.exists() else ''
            if value.isdigit():
                port = int(value)
                require(1 <= port <= 65535, 'fixture port')
                return f'http://127.0.0.1:{port}/healthz', port
            require(child.poll() is None, 'fixture exited before startup')
            time.sleep(0.05)
        raise AssertionError('fixture startup exceeded its bound')

    def probe(name, url, version, expected=0):
        return command(name, [sys.executable, '-I', BASE / 'scripts' / 'probe.py', url, version], expected)

    try:
        require('result=activated' in release('publish-v1', 'publish', 'v1', good), 'initial activation')
        url, port = start()
        probe('v1-ready', url, 'v1')
        passed('initial-release-and-real-http-readiness')
        before = state()
        require('result=noop' in release('repeat-v1', 'publish', 'v1', good), 'repeat was not noop')
        require(state() == before, 'noop changed release bytes, current link or mtimes')
        passed('unchanged-release-preserves-bytes-link-and-mtimes')
        release('invalid-version', 'publish', '../bad', good, expected=64)
        require(state() == before, 'rejected version changed release state')
        passed('invalid-version-rejected-before-publication')
        unowned = Path(tempfile.mkdtemp(prefix='devops-linuxops.', dir='/tmp'))
        try:
            sentinel = unowned / 'keep.txt'
            sentinel.write_text('preserve\n')
            release('unowned-root', 'publish', 'v1', good, expected=64, target=unowned)
            require(list(unowned.iterdir()) == [sentinel] and sentinel.read_text() == 'preserve\n', 'unowned modified')
        finally:
            shutil.rmtree(unowned)
        passed('unowned-root-refused-and-preserved')
        release('immutable-v1', 'publish', 'v1', bad, expected=65)
        require(state() == before, 'immutable release changed')
        passed('immutable-version-rejects-different-source')
        with (root / '.deploy.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            release('lock-contention', 'publish', 'v2', good, expected=75)
            require(state() == before and not (root / 'releases' / 'v2').exists(), 'busy lock allowed publication')
        passed('real-lock-contention-exits-75-without-publication')
        release('syntax-failure', 'publish', 'v9', invalid, expected=1)
        require(state() == before and not list(root.glob('.stage.*'))
                and not (root / 'releases' / 'v9').exists(), 'syntax failure leaked staging/release')
        passed('syntax-failure-cleans-stage-and-preserves-active-release')
        release('publish-v2', 'publish', 'v2', good)
        url, port = start()
        probe('v2-ready', url, 'v2')
        passed('second-version-activation-and-readiness')
        result = probe('wrong-version', url, 'v1', expected=1)
        require('attempts=3' in result, 'wrong-version retry bound')
        passed('http-200-with-wrong-version-is-not-ready')
        listener = command('listener', ['ss', '-ltn', f'sport = :{port}'])
        require(f'127.0.0.1:{port}' in listener, 'local listener missing')
        process = command('process', ['ps', '-p', child.pid, '-o', 'pid=,comm=,stat='])
        require(str(child.pid) in process, 'owned fixture process missing')
        stats = os.statvfs(root)
        require(stats.f_bavail >= 0 and stats.f_favail >= 0 and Path('/proc/meminfo').is_file(), 'resource inspection')
        passed('owned-process-loopback-listener-and-resource-inspection')
        release('publish-v3-unhealthy', 'publish', 'v3', bad)
        url, _ = start()
        probe('v3-health-failure', url, 'v3', expected=1)
        require(os.readlink(root / 'current') == 'releases/v3', 'unexpected implicit rollback')
        stop()
        release('rollback-v2', 'rollback', 'v2')
        url, _ = start()
        probe('rollback-v2-ready', url, 'v2')
        passed('real-unhealthy-http-then-explicit-rollback-and-recovery')
        before = state()
        require('result=noop' in release('repeat-rollback', 'rollback', 'v2'), 'rollback noop')
        require(state() == before, 'repeat rollback changed release state')
        passed('repeated-rollback-is-noop')
        release('missing-rollback', 'rollback', 'v99', expected=65)
        require(state() == before, 'missing rollback target changed active state')
        passed('missing-rollback-target-preserves-active-release')
        command('bounded-timeout', ['timeout', '--kill-after=1s', '0.1s', 'sleep', '5'], expected=124)
        passed('bounded-command-timeout-exits-124')
        probe('external-url-refused', 'http://example.invalid:80/healthz', 'v1', expected=2)
        passed('probe-refuses-external-host-before-connecting')
        ssh = command('ssh-offline', ['ssh', '-F', BASE / 'examples' / 'ssh_config', '-G', 'devops-lab'])
        effective = dict(line.split(None, 1) for line in ssh.splitlines() if ' ' in line)
        require(effective.get('hostname') == 'training-node.example.invalid' and effective.get('batchmode') == 'yes'
                and effective.get('stricthostkeychecking') in ('true', 'yes')
                and effective.get('forwardagent') == 'no' and effective.get('identitiesonly') == 'yes', 'SSH policy')
        passed('offline-ssh-config-enforces-identity-and-host-key-policy')
        command('systemd-offline', ['systemd-analyze', '--man=no', 'verify',
                                  BASE / 'examples' / 'linux-devops-fixture.service',
                                  BASE / 'examples' / 'linux-devops-fixture.timer'])
        passed('offline-service-and-calendar-timer-verification')
    finally:
        stop()
        shutil.rmtree(root)
    require(all(c.poll() is not None for c in children) and not root.exists(), 'cleanup incomplete')
    passed('owned-fixture-processes-and-temporary-root-cleaned')
    summary = {'platform': platform.system(), 'uid': os.geteuid(), 'checks': checks,
               'check_count': len(checks), 'cleanup_verified': True,
               'final_active_version_before_cleanup': 'v2',
               'remote_ssh_connected': False, 'system_units_started': False}
    summary_file.write_text(json.dumps(summary, indent=2) + '\n')
    print('PASS operations summary written', flush=True)


if __name__ == '__main__':
    main()
