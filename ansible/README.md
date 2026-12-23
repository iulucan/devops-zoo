# Ansible: local configuration lifecycle

Learn inventory → playbook → role → template → notified handler, then prove
idempotence, preview an update, repair drift, and remove the lab files.
Everything targets `localhost` over a local connection with `become: false`.
The managed application is a configuration file; no daemon is started.

Check the concepts first or afterwards with the
[basic questions and answers](exercises/README.md); they are unscored.

## Concepts in this repository

| Concept | Concrete example |
| --- | --- |
| Controller | The Python virtual environment running `ansible-playbook` |
| Inventory / managed node | `inventory.yml`: one `localhost`, local connection |
| Playbook / play | `site.yml`: select the `lab` group and apply a role |
| Module / task | `ansible.builtin.file`, `copy`, `template`, `assert`, `stat` |
| Role | `roles/service_config`: defaults, validation, tasks, template, handler |
| Variables | Environment, integer port, revision and explicitly supplied target |
| Template | Jinja renders `app.conf` from desired values |
| Notification / handler | A changed template notifies `Record simulated reload` |
| Idempotence | Same inputs produce `changed=0` on the next apply |
| Drift | An edit outside Ansible is detected and repaired by the next apply |

The handler writes `reload-requested.txt`, a simulated reload receipt. Handler
execution and a changed result are different: after repairing config drift,
the handler executes but its existing receipt already matches revision v2.

## Run the complete verified exercise

Prerequisites: Git, Python **3.12 or newer supported by the pinned core** and a
virtual environment. The lab pins `ansible-core==2.21.5` and its dependencies
with hashes. CI uses Ubuntu 24.04's Python 3.12. No extra collections are needed.
From the repository root:

```bash
python3.12 -m venv .lab-output/ansible-venv
.lab-output/ansible-venv/bin/python -m pip install --require-hashes -r ansible/requirements.txt
.lab-output/ansible-venv/bin/python ansible/verify_lifecycle.py
```

Use your platform's supported Python executable if it has another name.
The driver creates a fresh `/tmp/devops-ansible.*/service` target, verifies
real outcomes, and removes only its temporary sandbox in `finally`.
It retains logs, per-phase JSON task outcomes and `summary.json` under the
ignored `.lab-output/ansible/` directory. Ansible needs permission to start
local worker/RPC subprocesses; a restricted execution sandbox can block this.

The driver verifies inventory, both playbook syntax checks and module `ping`
(local Python/module execution, **not ICMP**), followed by:

1. Initial apply: config, permissions and ownership marker match; handler runs.
2. Same-input apply: no changes, no handler, identical file bytes and mtimes.
3. `--check --diff`: predicts update without changing managed bytes or mtimes.
4. Apply staging/9090/v2, followed by another unchanged run.
5. Manually drift `app.conf`; preview detects it without writes, apply repairs it.
6. Reject invalid port, environment, revision and target path before changes.
7. Cleanup removes the owned target; repeated cleanup makes no changes.
8. Cleanup refuses an existing unowned directory and preserves its contents.

## Practice commands yourself

After installation, use the project directory so `ansible.cfg` is selected:

```bash
cd ansible
export PATH="$(cd ../.lab-output/ansible-venv/bin && pwd):$PATH"
sandbox=$(mktemp -d /tmp/devops-ansible.XXXXXX)
export ANSIBLE_LOCAL_TEMP="$sandbox/controller-tmp"
export ANSIBLE_REMOTE_TEMP="$sandbox/managed-tmp"
export ANSIBLE_LAB_ROOT="$sandbox/service"
python - <<'PY'
import json, os
from pathlib import Path
Path(os.environ['ANSIBLE_LAB_ROOT']).parent.joinpath('inputs.json').write_text(
    json.dumps({'lab_root': os.environ['ANSIBLE_LAB_ROOT'],
                'lab_environment': 'dev', 'lab_port': 8080, 'lab_revision': 'v1'}))
PY
ansible-inventory --graph
ansible localhost -m ansible.builtin.ping
ansible-playbook site.yml --syntax-check
ansible-playbook site.yml -e "@$sandbox/inputs.json"
ansible-playbook site.yml -e "@$sandbox/inputs.json"  # changed=0
ansible-playbook site.yml -e "@$sandbox/inputs.json" -e '{"lab_port":9090,"lab_revision":"v2"}' --check --diff
ansible-playbook site.yml -e "@$sandbox/inputs.json" -e '{"lab_port":9090,"lab_revision":"v2"}'
cat "$sandbox/service/app.conf"
ansible-playbook cleanup.yml -e "@$sandbox/inputs.json"
ansible-playbook cleanup.yml -e "@$sandbox/inputs.json"  # changed=0
```

Extra variables in the later JSON argument override the file. Use typed JSON
or YAML: `-e lab_port=9090` passes a string and this lab deliberately rejects it.
Keep your temporary parent until you finish; the cleanup playbook removes
`service` only. The parent also contains controller scratch files and inputs.

Preview **after the initial apply**. Check mode cannot create a missing parent
for later dependent tasks: it is a module-dependent simulation, not a saved
transactional plan or guarantee of a successful future apply. Review the diff,
apply, and verify actual file contents.

## Role design and practical habits

- Keep reusable tasks in a role. Defaults are easy to override; validate the
  resulting inputs before writes. Give tasks descriptive names and use fully
  qualified module names so module ownership is explicit.
- Prefer a module expressing desired state over `shell` or `command`. Those
  commands do not automatically know whether a change was needed; establish
  truthful `changed_when`/`failed_when` conditions when commands are necessary.
- Notify handlers on real changes. Multiple notifications coalesce; handlers
  normally run later in the play. Use `meta: flush_handlers` only when a later
  task really needs the handler's work completed first.
- Scope inventory and use `--limit`, inspect `--list-hosts`, then validate in a
  disposable environment. Adding SSH hosts is a separate exercise requiring
  explicit connection, host-key, privilege and secret decisions.
- Review variable precedence. Extra vars have high precedence; never assume a
  role default enforces a policy. This lab is a controlled learning exercise,
  not a security boundary against a user editing playbooks or overriding vars.
- File modes are explicit. Validation refuses a target symlink, invalid path,
  or existing target without the expected regular ownership marker. Use only
  a fresh private parent you created for this exercise.
- `--diff` can print secrets. These inputs contain no secrets. For real secrets,
  use an appropriate secret store or Vault; set `no_log: true` and `diff: false`
  where appropriate. Vault protects files at rest; secrets must still be
  handled carefully while tasks execute and when logs are retained.
- `tags: config` groups configuration work; input/ownership checks use `always`.
  Cleanup is explicit in `cleanup.yml`; Ansible has no universal destroy
  command that reverses arbitrary tasks.

## Ansible and Terraform

| Question | Terraform | Ansible |
| --- | --- | --- |
| Main model | Provider-managed resources and dependencies | Ordered plays/tasks invoking modules |
| Tracking | State maps configuration to managed resources | Modules inspect target state; no Terraform-style resource state file |
| Preview | Plan can be saved and applied | Check mode depends on module support and task data |
| Removal | Resource destroy semantics | Write explicit absent/uninstall/cleanup tasks |
| Typical collaboration | Provision network/compute and expose outputs | Configure those hosts and applications |
| This repository | Local `terraform_data` lifecycle | Local file configuration lifecycle |

Both can overlap in provisioning/configuration depending on providers/modules.
Use their actual resource behavior and ownership model to decide the boundary.
See [Terraform](../terraform/README.md) and the
[Ansible quick reference](../docs/quick-reference/ansible.md).

## Official references

- [Getting started](https://docs.ansible.com/projects/ansible/latest/getting_started/index.html)
- [Inventory](https://docs.ansible.com/projects/ansible/latest/inventory_guide/intro_inventory.html)
- [Variables and precedence](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html)
- [Roles](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html)
- [Handlers](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_handlers.html)
- [Check and diff modes](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)
- [Vault](https://docs.ansible.com/projects/ansible/latest/vault_guide/index.html)
- [Pinned core release](https://pypi.org/project/ansible-core/2.21.5/)

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [exercises/README.md](exercises/README.md) | Twenty unscored basic questions with explained answers |
| [roles/service_config/](roles/service_config) | Defaults, tasks, template, handlers and cleanup |
| [callback_plugins/](callback_plugins) | Nonsecret event/evidence callback |
| [inventory.yml](inventory.yml) | Localhost-only managed target |
| [site.yml](site.yml) | Role entry playbook; cleanup.yml removes owned files |
| [requirements.txt](requirements.txt) | Hash-locked controller dependencies |
| [verify_lifecycle.py](verify_lifecycle.py) | Real idempotence, check-mode, drift and cleanup exercise |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
