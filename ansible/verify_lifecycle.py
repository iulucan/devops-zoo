#!/usr/bin/env python3
"""Run the real local Ansible lifecycle and retain nonsecret outcome evidence."""
import configparser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PROJECT = Path(__file__).resolve().parent
OUTPUT = PROJECT.parent / '.lab-output' / 'ansible'
BIN = Path(sys.executable).parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sandbox = Path(tempfile.mkdtemp(prefix='devops-ansible.', dir='/tmp'))
    target = sandbox / 'service'
    variables = {'lab_root': str(target), 'lab_environment': 'dev',
                 'lab_port': 8080, 'lab_revision': 'v1'}
    env = dict(os.environ, ANSIBLE_CONFIG=str(PROJECT / 'ansible.cfg'),
               ANSIBLE_LOCAL_TEMP=str(sandbox / 'controller-tmp'),
               ANSIBLE_REMOTE_TEMP=str(sandbox / 'managed-tmp'),
               ANSIBLE_NOCOLOR='1')
    phases = {}

    def command(name, executable, arguments, expected=0):
        result = subprocess.run([str(BIN / executable), *arguments], cwd=PROJECT,
                                env=env, text=True, capture_output=True, timeout=120)
        (OUTPUT / f'{name}.log').write_text(result.stdout + result.stderr)
        if result.returncode != expected:
            raise AssertionError(f'{name}: exit {result.returncode}, expected {expected}\n'
                                 + result.stdout[-8000:] + result.stderr[-2000:])
        return result.stdout

    def play(name, *, check=False, cleanup=False, overrides=None, reject=None):
        inputs = variables | (overrides or {})
        input_file = sandbox / 'inputs.json'
        input_file.write_text(json.dumps(inputs))
        report = OUTPUT / 'reports' / f'{name}.json'
        report.unlink(missing_ok=True)
        env['ANSIBLE_LAB_REPORT'] = str(report)
        args = ['-i', str(PROJECT / 'inventory.yml'), '--limit', 'localhost',
                'cleanup.yml' if cleanup else 'site.yml', '-e', '@' + str(input_file)]
        if check:
            args += ['--check', '--diff']
        command(name, 'ansible-playbook', args, expected=2 if reject else 0)
        evidence = json.loads(report.read_text())
        require(set(evidence['hosts']) == {'localhost'}, f'{name}: unexpected host')
        stats = evidence['hosts']['localhost']
        require(stats['unreachable'] == 0, f'{name}: unreachable host')
        require(stats['failures'] == (1 if reject else 0), f'{name}: failures mismatch')
        if reject:
            require(any(e.get('guard') == reject for e in evidence['events']),
                    f'{name}: intended guard did not reject the request')
            require(stats['changed'] == 0, f'{name}: writes before input rejection')
        handlers = [e for e in evidence['events'] if e['handler']]
        phases[name] = {'changed': stats['changed'], 'failures': stats['failures'],
                        'handler_executions': len(handlers),
                        'handler_changes': sum(e['changed'] for e in handlers)}
        print(f'PASS {name}: {phases[name]}', flush=True)
        return phases[name]

    def snapshot():
        return {str(p.relative_to(target)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in target.rglob('*') if p.is_file()}

    def content(environment, port, revision):
        parsed = configparser.ConfigParser()
        parsed.read(target / 'app.conf')
        require(dict(parsed['service']) == {'environment': environment,
                    'port': str(port), 'revision': revision}, 'rendered config mismatch')
        require((target / 'reload-requested.txt').read_text() == f'revision={revision}\n',
                'reload marker mismatch')
        require((target / '.ansible-lab-owned').read_text() ==
                'devops-zoo:ansible-learning\n', 'ownership marker mismatch')
        for path, mode in [(target, 0o755), (target / '.ansible-lab-owned', 0o600),
                           (target / 'app.conf', 0o644),
                           (target / 'reload-requested.txt', 0o644)]:
            require(path.stat().st_mode & 0o777 == mode, f'permission mismatch: {path.name}')

    try:
        version = command('version', 'ansible', ['--version']).splitlines()[0]
        require('[core 2.21.5]' in version, 'install the pinned ansible-core version')
        inventory = json.loads(command('inventory', 'ansible-inventory', ['--list']))
        require(inventory['_meta']['hostvars']['localhost']['ansible_connection'] == 'local',
                'inventory must use local connection')
        for entry in ('site.yml', 'cleanup.yml'):
            command('syntax-' + entry, 'ansible-playbook', [entry, '--syntax-check'])
        command('connectivity', 'ansible', ['localhost', '-m', 'ansible.builtin.ping'])
        first = play('initial-apply')
        require(first['changed'] > 0 and first['handler_executions'] == 1, 'initial apply')
        content('dev', 8080, 'v1')
        before = snapshot()
        noop = play('initial-noop')
        require(noop['changed'] == 0 and noop['handler_executions'] == 0, 'initial idempotence')
        require(snapshot() == before, 'no-op changed bytes or modification times')
        variables.update(lab_environment='staging', lab_port=9090, lab_revision='v2')
        preview = play('update-preview', check=True)
        require(preview['changed'] > 0 and snapshot() == before, 'check mode wrote managed files')
        update = play('update-apply')
        require(update['changed'] > 0 and update['handler_executions'] == 1, 'update handler')
        content('staging', 9090, 'v2')
        before = snapshot()
        noop = play('update-noop')
        require(noop['changed'] == 0 and noop['handler_executions'] == 0, 'updated idempotence')
        require(snapshot() == before, 'updated no-op changed files')
        (target / 'app.conf').write_text('# intentional local drift\n')
        drifted = snapshot()
        drift = play('drift-preview', check=True)
        require(drift['changed'] > 0 and snapshot() == drifted, 'drift preview wrote files')
        repaired = play('drift-repair')
        require(repaired['changed'] > 0 and repaired['handler_executions'] == 1,
                'drift repair did not notify handler')
        require(repaired['handler_changes'] == 0,
                'existing v2 reload marker should be unchanged although handler executes')
        content('staging', 9090, 'v2')
        before = snapshot()
        for name, override in [('port', {'lab_port': 0}),
                               ('environment', {'lab_environment': 'qa'}),
                               ('revision', {'lab_revision': 'invalid'}),
                               ('path', {'lab_root': str(sandbox / 'disallowed')})]:
            play('reject-' + name, overrides=override, reject='LAB_INPUT_VALIDATION')
            require(snapshot() == before, f'{name}: rejected input changed files')
        require(not (sandbox / 'disallowed').exists(), 'invalid path was created')
        cleaned = play('cleanup', cleanup=True)
        require(cleaned['changed'] > 0 and not target.exists(), 'cleanup left target')
        repeat = play('cleanup-noop', cleanup=True)
        require(repeat['changed'] == 0 and not target.exists(), 'cleanup is not idempotent')
        # A plausible path with an existing unowned directory must also fail closed.
        target.mkdir()
        (target / 'unmanaged.txt').write_text('preserve me\n')
        before = snapshot()
        play('reject-unowned', cleanup=True, reject='LAB_OWNERSHIP_VALIDATION')
        require(snapshot() == before, 'cleanup modified an unowned directory')
        summary = {'ansible': version, 'phases': phases,
                   'check_mode_preserved_bytes_and_mtimes': True,
                   'noops_preserved_bytes_and_mtimes': True,
                   'rejected_inputs_preserved_files': True,
                   'unowned_directory_preserved': True}
        (OUTPUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print('PASS lifecycle: evidence in .lab-output/ansible', flush=True)
    finally:
        shutil.rmtree(sandbox)


if __name__ == '__main__':
    main()
