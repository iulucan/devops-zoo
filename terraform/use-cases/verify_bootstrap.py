#!/usr/bin/env python3
"""Verify a local Terraform/cloud-init recipe; never create a VM or install packages."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADDRESS = 'terraform_data.bootstrap'


def verify_recipe(outputs, title):
    assert outputs['cloud_config']['value'].startswith('#cloud-config\n')
    recipe = outputs['recipe']['value']
    assert recipe == {
        'package_update': True,
        'packages': ['nginx'],
        'write_files': [{
            'path': '/var/www/html/index.html', 'owner': 'root:root',
            'permissions': '0644', 'defer': True,
            'content': f'<!doctype html><html><body><h1>{title}</h1></body></html>\n',
        }],
        'runcmd': [['nginx', '-t'], ['systemctl', 'enable', '--now', 'nginx']],
    }, recipe
    assert outputs['record_id']['value']


def main():
    with tempfile.TemporaryDirectory(prefix='terraform-bootstrap-') as temporary:
        work = Path(temporary)
        shutil.copy(HERE / 'bootstrap/main.tf', work / 'main.tf')
        env = {**os.environ, 'TF_DATA_DIR': str(work / '.terraform'), 'TF_WORKSPACE': 'default',
               'TF_IN_AUTOMATION': '1', 'TF_INPUT': '0', 'CHECKPOINT_DISABLE': '1'}

        def tf(*arguments, expected=0):
            result = subprocess.run(['terraform', f'-chdir={work}', *arguments],
                                    env=env, text=True, capture_output=True, timeout=90)
            if result.returncode != expected:
                raise RuntimeError(f'Terraform {arguments[0]}: expected {expected}, got '
                                   f'{result.returncode}\n{result.stdout}\n{result.stderr}')
            return result.stdout + result.stderr

        def plan(name, title, actions, destroy=False):
            arguments = ['plan', '-input=false', '-no-color', '-detailed-exitcode',
                         f'-var=site_title={title}', f'-out={name}.tfplan']
            if destroy:
                arguments.append('-destroy')
            tf(*arguments, expected=2)
            proposal = json.loads(tf('show', '-json', f'{name}.tfplan'))
            changes = proposal['resource_changes']
            assert len(changes) == 1
            resource = changes[0]
            assert resource['address'] == ADDRESS
            assert resource['provider_name'] == 'terraform.io/builtin/terraform'
            assert resource['change']['actions'] == actions
            print('PASS reviewed', name, ADDRESS, actions)

        version = json.loads(tf('version', '-json'))['terraform_version']
        tf('init', '-backend=false', '-input=false', '-no-color')
        tf('validate', '-no-color')
        invalid = tf('plan', '-input=false', '-no-color', '-var=site_title=bad<title>', expected=1)
        assert 'Invalid value for variable' in invalid
        assert 'Site title must use 1-60' in invalid
        print('PASS invalid title rejected by the intended validation')
        plan('create', 'DevOps training', ['create'])
        tf('apply', '-input=false', '-no-color', 'create.tfplan')
        before = json.loads(tf('output', '-json'))
        verify_recipe(before, 'DevOps training')
        tf('plan', '-input=false', '-no-color', '-detailed-exitcode',
           '-var=site_title=DevOps training')
        plan('update', 'DevOps updated', ['update'])
        tf('apply', '-input=false', '-no-color', 'update.tfplan')
        after = json.loads(tf('output', '-json'))
        verify_recipe(after, 'DevOps updated')
        assert before['record_id']['value'] == after['record_id']['value']
        tf('plan', '-input=false', '-no-color', '-detailed-exitcode',
           '-var=site_title=DevOps updated')
        plan('destroy', 'DevOps updated', ['delete'], destroy=True)
        tf('apply', '-input=false', '-no-color', 'destroy.tfplan')
        assert not tf('state', 'list').strip()
        print('PASS rendered recipe, no-change plans, stable update identity and empty state')
    assert not work.exists()
    summary = {
        'terraform_version': version, 'created_local_records': 1,
        'invalid_title_rejected': True, 'recipe_package': 'nginx',
        'yaml_roundtrip_verified': True, 'deferred_file_write': True,
        'no_change_plan_exit_codes': [0, 0], 'updated_in_place': True,
        'destroyed_local_records': 1, 'remaining_records': 0,
        'temporary_cleanup_verified': True, 'vm_created': False, 'nginx_installed': False,
    }
    output = ROOT / '.lab-output/terraform/bootstrap-summary.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, indent=2) + '\n')
    print('TERRAFORM_BOOTSTRAP ' + json.dumps(summary, sort_keys=True))
    print('Only a recipe was rendered; no VM was created and no Nginx package was installed.')


if __name__ == '__main__':
    main()
