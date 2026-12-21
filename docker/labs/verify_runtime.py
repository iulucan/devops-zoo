#!/usr/bin/env python3
"""Real Docker CLI and Compose checks; only this run's resources are removed."""
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen
import uuid

LAB = Path(__file__).resolve().parent
OUTPUT = LAB.parent.parent / '.lab-output' / 'docker-foundations'


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summary_path = OUTPUT / 'summary.json'
    summary_path.unlink(missing_ok=True)
    suffix = uuid.uuid4().hex[:12]
    project = 'devops-project0-' + suffix
    image = 'devops-project0:' + suffix
    network, volume = project + '-net', project + '-data'
    label = 'devops.project0.run=' + suffix
    env = dict(os.environ, LAB_IMAGE=image)
    checks = []
    containers = []
    created_network = created_volume = compose_started = built_image = False

    def run(*args, check=True):
        result = subprocess.run(['docker', *args], cwd=LAB, env=env, text=True,
                                capture_output=True, timeout=240)
        if result.returncode and check:
            raise RuntimeError(f'docker {" ".join(args)} failed:\n{result.stdout}\n{result.stderr}')
        return result

    def inspect(*args):
        return json.loads(run(*args).stdout)

    def passed(name, condition=True):
        if not condition:
            raise AssertionError(name)
        checks.append(name)
        print('PASS ' + name, flush=True)

    def compose(*args, check=True):
        return run('compose', '--project-name', project, '-f', 'compose.yaml', *args, check=check)

    def helper(code, *options):
        return run('run', '--rm', '--label', label, '--read-only', '--cap-drop', 'ALL',
                   '--security-opt', 'no-new-privileges', *options, image, 'python', '-c', code)

    def start(name):
        cid = run('run', '-d', '--name', name, '--label', label, '--read-only',
                  '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
                  '--tmpfs', '/tmp', '--network', network, '--network-alias', 'web',
                  '--publish', '127.0.0.1::8000', '--mount', f'type=volume,src={volume},dst=/data',
                  '--env', 'LAB_GREETING=hello cli', image).stdout.strip()
        containers.append(cid)
        for _ in range(40):
            state = inspect('inspect', cid)[0]['State']
            if state.get('Health', {}).get('Status') == 'healthy':
                return cid
            if not state['Running']:
                break
            time.sleep(1)
        raise RuntimeError('Container did not become healthy: ' + run('logs', cid).stdout)

    def get(cid, route):
        binding = inspect('inspect', cid)[0]['NetworkSettings']['Ports']['8000/tcp'][0]
        passed('loopback-only published port', binding['HostIp'] == '127.0.0.1')
        with urlopen('http://127.0.0.1:' + binding['HostPort'] + route, timeout=3) as response:
            if response.status != 200:
                raise AssertionError('unexpected HTTP status')
            return response.read().decode()

    endpoint = inspect('context', 'inspect', '--format', '{{json .Endpoints.docker.Host}}')
    if env.get('DOCKER_HOST') and not env.get('DOCKER_CONTEXT'):
        endpoint = env['DOCKER_HOST']
    if not endpoint.startswith(('unix://', 'npipe://')):
        raise SystemExit('Use a local socket context for this lab; remote/TCP endpoints are refused.')
    run('info')
    versions = inspect('version', '--format', '{{json .}}')
    if versions['Server']['Os'] != 'linux':
        raise SystemExit('This lab requires a Linux-container Engine.')
    compose_version = run('compose', 'version', '--short').stdout.strip()
    run('buildx', 'version')
    try:
        run('build', '--pull', '-t', image, str(LAB / 'web'))
        built_image = True
        metadata = inspect('image', 'inspect', image)[0]
        config = metadata['Config']
        passed('image metadata and filesystem layers', config['User'] == '10001:10001'
               and config['Cmd'] == ['python', 'app.py'] and config['WorkingDir'] == '/app'
               and '8000/tcp' in config['ExposedPorts'] and bool(metadata['RootFS']['Layers']))
        helper("import os; assert os.getuid() == 10001; print('override ran')")
        passed('CMD override and non-root runtime')
        run('network', 'create', '--label', label, network)
        created_network = True
        run('volume', 'create', '--label', label, volume)
        created_volume = True
        cid = start(project + '-first')
        passed('CLI greeting and healthy HTTP', get(cid, '/') == 'hello cli\n'
               and get(cid, '/healthz') == 'ok\n')
        host = inspect('inspect', cid)[0]['HostConfig']
        passed('runtime readonly capabilities and privilege settings', host['ReadonlyRootfs']
               and host['CapDrop'] == ['ALL']
               and any(x.startswith('no-new-privileges') for x in host['SecurityOpt']))
        run('exec', cid, 'python', '-c', "from pathlib import Path; import errno; "
            "Path('/tmp/probe').write_text('tmpfs works'); "
            "exec(\"try:\\n Path('/app/app.py').write_text('forbidden')\\nexcept OSError as e:\\n assert e.errno == errno.EROFS\\nelse:\\n raise AssertionError('root filesystem writable')\")")
        passed('actual rootfs write rejection and tmpfs write')
        helper("import socket,urllib.request; socket.gethostbyname('web'); "
               "assert urllib.request.urlopen('http://web:8000/healthz',timeout=3).read()==b'ok\\n'",
               '--network', network)
        passed('user-defined network DNS and container-to-container HTTP')
        passed('new volume seeded from image', get(cid, '/message') == 'hello from image\n')
        run('exec', cid, 'python', '-c',
            "from pathlib import Path; Path('/data/message.txt').write_text('persisted volume\\n')")
        run('rm', '-f', cid)
        containers.remove(cid)
        replacement = start(project + '-replacement')
        passed('named volume survives container replacement',
               get(replacement, '/message') == 'persisted volume\n')
        fixture = LAB / 'fixtures' / 'message.txt'
        before = fixture.read_bytes()
        helper("from pathlib import Path; import errno; p=Path('/fixture.txt'); "
               "assert p.read_text()=='readonly fixture\\n'; "
               "exec(\"try:\\n p.write_text('forbidden')\\nexcept OSError as e:\\n assert e.errno == errno.EROFS\\nelse:\\n raise AssertionError('bind mount writable')\")",
               '--mount', f'type=bind,src={fixture},dst=/fixture.txt,readonly')
        passed('readonly bind mount rejects writes and preserves fixture', fixture.read_bytes() == before)
        compose('config', '--quiet')
        compose_started = True
        compose('up', '-d', '--no-build', '--wait', '--wait-timeout', '60', 'web')
        compose_cid = compose('ps', '-q', 'web').stdout.strip()
        passed('Compose readiness and environment', get(compose_cid, '/') == 'hello compose\n')
        probe = compose('--profile', 'tools', 'run', '--rm', 'probe')
        passed('Compose service-name DNS and health dependency', 'PASS compose DNS and HTTP' in probe.stdout)
        compose('exec', '-T', 'web', 'python', '-c',
                "from pathlib import Path; Path('/data/message.txt').write_text('compose persisted\\n')")
        compose('up', '-d', '--no-build', '--force-recreate', '--wait', '--wait-timeout', '60', 'web')
        compose_cid = compose('ps', '-q', 'web').stdout.strip()
        passed('Compose named volume survives recreation', get(compose_cid, '/message') == 'compose persisted\n')
        summary = {'docker_client': versions['Client']['Version'],
                   'docker_server': versions['Server']['Version'], 'compose': compose_version,
                   'image_id': metadata['Id'], 'platform': metadata['Os'] + '/' + metadata['Architecture'],
                   'base': 'python:3.14-slim@sha256:cd89c30eda26ee911a4611b18680086e0ea42e6f5f8cbe653d07fa7958c9cec8',
                   'checks': checks}
    finally:
        if compose_started:
            compose('down', '--volumes', '--remove-orphans')
        # The selector contains a fresh per-run UUID, never an unrelated lab label.
        leftovers = run('ps', '-aq', '--filter', 'label=' + label).stdout.split()
        if leftovers:
            run('rm', '-f', *leftovers)
        if created_volume:
            run('volume', 'rm', volume)
        if created_network:
            run('network', 'rm', network)
        if built_image:
            run('image', 'rm', image)
        for kind, selector in [('ps', 'label=' + label), ('ps', 'label=com.docker.compose.project=' + project)]:
            if run(kind, '-aq', '--filter', selector).stdout.strip():
                raise AssertionError('container cleanup incomplete')
        for kind in ('network', 'volume'):
            for selector in ('label=' + label, 'label=com.docker.compose.project=' + project):
                if run(kind, 'ls', '-q', '--filter', selector).stdout.strip():
                    raise AssertionError(kind + ' cleanup incomplete')
        if built_image and run('image', 'inspect', image, check=False).returncode == 0:
            raise AssertionError('lab image tag remained')
        print('PASS scoped container/network/volume/image cleanup', flush=True)
    summary['cleanup_verified'] = True
    summary_path.write_text(json.dumps(summary, indent=2) + '\n')
    print(f'PASS lifecycle: {len(checks)} checks; summary in {summary_path}', flush=True)


if __name__ == '__main__':
    main()
