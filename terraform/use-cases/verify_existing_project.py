#!/usr/bin/env python3
"""Verify fresh-checkout handoff to the same owned local state; no cloud resources."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
ROOT = PROJECT.parent
ADDRESSES = {f'terraform_data.service["{name}"]' for name in ('api', 'worker')}


def main():
    with tempfile.TemporaryDirectory(prefix='terraform-handoff-') as temporary:
        sandbox = Path(temporary)
        shared = sandbox / 'shared-state/terraform.tfstate'
        shared.parent.mkdir()

        def checkout(name, backend_path):
            directory = sandbox / name
            directory.mkdir()
            for source in PROJECT.glob('*.tf'):
                shutil.copy(source, directory / source.name)
            shutil.copytree(PROJECT / 'examples', directory / 'examples')
            (directory / 'backend.tf').write_text('terraform {\n  backend "local" {}\n}\n')
            tf(directory, 'init', '-input=false', '-no-color', f'-backend-config=path={backend_path}')
            return directory

        def tf(directory, *arguments, expected=0):
            env = {**os.environ, 'TF_DATA_DIR': str(directory / '.terraform'),
                   'TF_WORKSPACE': 'default', 'TF_INPUT': '0', 'TF_IN_AUTOMATION': '1',
                   'CHECKPOINT_DISABLE': '1'}
            result = subprocess.run(['terraform', f'-chdir={directory}', *arguments],
                                    env=env, text=True, capture_output=True, timeout=90)
            if result.returncode != expected:
                raise RuntimeError(f'{directory.name} {arguments[0]}: expected {expected}, '
                                   f'got {result.returncode}\n{result.stdout}\n{result.stderr}')
            return result.stdout + result.stderr

        def plan(directory, name, profile, expected_changes, destroy=False):
            arguments = ['plan', '-input=false', '-no-color', '-lock-timeout=10s',
                         '-detailed-exitcode', f'-var-file=examples/{profile}.tfvars',
                         f'-out={name}.tfplan']
            if destroy:
                arguments.append('-destroy')
            tf(directory, *arguments, expected=2 if expected_changes else 0)
            proposal = json.loads(tf(directory, 'show', '-json', f'{name}.tfplan'))
            changes = proposal['resource_changes']
            assert {r['address'] for r in changes} == ADDRESSES
            assert all(r['provider_name'] == 'terraform.io/builtin/terraform' for r in changes)
            actual = {r['address']: r['change']['actions'] for r in changes
                      if r['change']['actions'] != ['no-op']}
            assert actual == expected_changes, (name, actual)
            print('PASS reviewed', directory.name, name, actual)

        def outputs(directory):
            return json.loads(tf(directory, 'output', '-json'))

        first = checkout('checkout-a', shared)
        version = json.loads(tf(first, 'version', '-json'))['terraform_version']
        additions = {address: ['create'] for address in ADDRESSES}
        plan(first, 'create', 'dev', additions)
        tf(first, 'apply', '-input=false', '-no-color', 'create.tfplan')
        initial = outputs(first)
        assert set(tf(first, 'state', 'list').splitlines()) == ADDRESSES
        assert shared.is_file()

        second = checkout('checkout-b', shared)
        assert outputs(second) == initial
        assert set(tf(second, 'state', 'list').splitlines()) == ADDRESSES
        plan(second, 'same-state', 'dev', {})

        wrong_path = sandbox / 'empty-state/terraform.tfstate'
        wrong_path.parent.mkdir()
        wrong = checkout('wrong-backend', wrong_path)
        missing = tf(wrong, 'state', 'list', expected=1)
        assert 'No state file was found!' in missing
        plan(wrong, 'misleading-create', 'dev', additions)
        # This branch is rejected by the scenario contract. Never apply its plan.
        assert not wrong_path.exists()
        assert outputs(second) == initial
        print('PASS empty-backend additions rejected before apply; correct state unchanged')

        plan(second, 'update', 'scaled', {'terraform_data.service["api"]': ['update']})
        tf(second, 'apply', '-input=false', '-no-color', 'update.tfplan')
        updated = outputs(second)
        assert updated['service_ids'] == initial['service_ids']
        assert updated['service_specs']['value']['api'] == {
            'name': 'dev-lab-api', 'port': 8080, 'replicas': 2}
        assert updated['service_specs']['value']['worker'] == initial['service_specs']['value']['worker']
        # Checkout A sees the same updated state without copying any state file.
        assert outputs(first) == updated
        plan(second, 'verified-update', 'scaled', {})
        plan(second, 'destroy', 'scaled', {a: ['delete'] for a in ADDRESSES}, destroy=True)
        tf(second, 'apply', '-input=false', '-no-color', 'destroy.tfplan')
        assert not tf(first, 'state', 'list').strip()
        assert not tf(second, 'state', 'list').strip()
        assert not wrong_path.exists()
    assert not sandbox.exists()
    summary = {
        'terraform_version': version, 'created_local_records': 2,
        'fresh_checkout_found_same_ids': True, 'no_change_plan_exit_codes': [0, 0],
        'wrong_backend_plan_additions': 2, 'wrong_backend_plan_applied': False,
        'missing_state_error_verified': True,
        'updated_records': 1, 'replaced_records': 0, 'both_checkouts_observed_update': True,
        'destroyed_local_records': 2, 'remaining_records': 0,
        'temporary_cleanup_verified': True, 'cloud_resources_created': False,
    }
    output = ROOT / '.lab-output/terraform/existing-project-summary.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, indent=2) + '\n')
    print('TERRAFORM_HANDOFF ' + json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    main()
