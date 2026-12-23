# Ansible quick reference

[Runnable local lab](../../ansible/README.md) ·
[Basic questions](../../ansible/exercises/README.md) ·
[Terraform](terraform.md) · [Jenkins](jenkins.md)

## The small mental model

**Inventory** selects hosts and connection variables. A **playbook** contains
plays targeting host groups. **Tasks** call modules. A **role** groups reusable
tasks, defaults, templates and handlers. Jinja templates combine source text
and variables. A task reporting a change can **notify** a handler.

```yaml
- name: Render config
  ansible.builtin.template:
    src: app.conf.j2
    dest: "{{ lab_root }}/app.conf"
    mode: '0644'
  notify: Record simulated reload
```

The lab's handler writes a receipt; it does not restart a real service.
Notifications coalesce; a handler can execute and still report `changed=false`.

## Commands to reach for

Run from `ansible` after following its setup and creating the input
file. `$sandbox` is the fresh temporary parent from the lab guide.

| Need | Command |
| --- | --- |
| Selected configuration | `ansible-config dump --only-changed` |
| Inventory structure | `ansible-inventory --graph` |
| Resolved inventory | `ansible-inventory --list` (can expose variables) |
| Target inspection | `ansible-playbook site.yml --list-hosts` |
| Local module connectivity | `ansible localhost -m ansible.builtin.ping` |
| Syntax | `ansible-playbook site.yml --syntax-check` |
| Task / tag list | `ansible-playbook site.yml --list-tasks` / `--list-tags` |
| Apply | `ansible-playbook site.yml -e "@$sandbox/inputs.json"` |
| Preview existing target | Add `--check --diff` |
| Integer override | Add `-e '{"lab_port":9090}'` |
| Limit hosts | Add `--limit localhost` |
| Explicit removal | `ansible-playbook cleanup.yml -e "@$sandbox/inputs.json"` |
| Module documentation | `ansible-doc ansible.builtin.template` |

## Read the result correctly

- `ok`: task succeeded without a reported change; `changed`: module reports it
  changed something, or would change it in check mode. Inspect actual effects.
- `failed`: task failed; `unreachable`: connection/execution transport failed.
  Do not hide either with broad `ignore_errors`.
- `skipped`: condition excluded the task. A skipped task proves no configuration.
- Idempotence: second run with unchanged inputs should report no changes for
  these modules, with no handler execution. It is a property you test.
- `register` captures a task result; `when` gates a task. Use `block`/`rescue`/
  `always` for explicit recovery and finalization, not suppressed failures.
- `gather_facts: false` is deliberate for this file-only lab; ordinary host
  playbooks often need facts. Facts, variables and secrets may appear in logs.

## Common fixes and useful habits

| Symptom | Inspect / change |
| --- | --- |
| Inventory empty | Current directory, `ANSIBLE_CONFIG`, inventory path and group name |
| Port guard rejects 9090 | Use JSON/YAML integer; `-e key=value` creates strings |
| Role not found | `roles_path`, role name, directory structure |
| Handler missing | Exact notify name and whether notifying task actually changed |
| Check mode fails on new target | Apply in a disposable target first; dependent files may be absent |
| Every run changes | Unstable template values, unconditional commands, incorrect changed conditions |
| Existing target refused | Use a new lab parent; never add a marker to adopt unknown data |
| Remote node unreachable | This lab only allows localhost/local; SSH is a separate exercise |

Keep modules explicit, file permissions quoted, inputs validated and credentials
outside Git. Vault encrypts at rest; it does not automatically redact task
output. `--diff` and verbose logs can disclose sensitive material. Use
`no_log: true`/`diff: false` where appropriate and restrict retained artifacts.

[Official playbook guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/index.html)
· [Check mode](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)
· [Handlers](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_handlers.html)
