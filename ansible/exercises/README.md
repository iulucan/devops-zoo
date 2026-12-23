# Ansible · basic questions and answers

[Ansible lab](../README.md) · [Quick reference](../../docs/quick-reference/ansible.md) · [Terraform comparison](../README.md#ansible-and-terraform)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions check the concepts behind the [local lab](../README.md); you
do not need to run anything to use this page. They are not connected to the
[learning progress](../../docs/progress/README.md) records, so no score is
stored and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written for general, public Ansible documentation level. Where
an answer ends with **Checked locally**, the command was really run and the
result was observed. Answers without that line are explanations only; they
have not been demonstrated by this repository. See the
[verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--model-and-inventory) | Controller, managed nodes, inventory and variables |
| [02](#02--playbooks-tasks-and-modules) | Plays, tasks, modules and safe validation |
| [03](#03--idempotence-check-mode-and-handlers) | Results, repeated runs, previews and handlers |
| [04](#04--roles-precedence-secrets-and-boundaries) | Roles, precedence, tags, secrets and tool boundaries |

## 01 · Model and inventory

### ANS-01.1 · What does it mean that Ansible is "agentless"?

<details>
<summary>Reveal answer and reasoning</summary>

No permanent Ansible program has to run on the managed machine. The controller
connects (usually over SSH), sends a small module to run, collects the result
and moves on. Most modules still need a suitable Python interpreter on the
target. This repository's lab uses a local connection to `localhost` instead of SSH.

</details>

### ANS-01.2 · What is the difference between the controller and a managed node?

<details>
<summary>Reveal answer and reasoning</summary>

The controller is where `ansible-playbook` is installed and run. Managed nodes
are the machines the tasks act on. They can be the same machine, as in the
local lab, but in normal use they are separate and need a working connection
and credentials that the controller is allowed to use.

</details>

### ANS-01.3 · What is an inventory, and which groups always exist?

<details>
<summary>Reveal answer and reasoning</summary>

An inventory lists the hosts Ansible may act on and puts them into groups, so
that a play can target a group such as `web` instead of naming every host. Two
groups are implicit: `all` contains every host, and `ungrouped` contains hosts
that belong to no other group.

**Checked locally:** `ansible-inventory --graph` on the lab inventory showed the
group `lab` with `localhost`, and an empty `ungrouped`. ansible-core 2.22.1,
2026-12-23.

</details>

### ANS-01.4 · A variable is set for `all`, for a group and for one host. Which value does the host get?

<details>
<summary>Reveal answer and reasoning</summary>

The more specific definition wins: host variables override group variables, and
a group's variables override those inherited from `all`. A host in none of the
more specific places keeps the broader value. This is only a small part of the
full precedence list, where extra variables passed with `-e` are among the
strongest.

**Checked locally:** with a small invented inventory (`all` sets a port, group
`web` overrides it, and one web host overrides it again),
`ansible-inventory --host <name>` returned the host value for the host, the
group value for the other web host and the `all` value for a host outside
`web`. ansible-core 2.22.1, 2026-12-23.

</details>

### ANS-01.5 · How can you see which hosts a run would touch before running anything?

<details>
<summary>Reveal answer and reasoning</summary>

Use `ansible-playbook <playbook> --list-hosts` to see the hosts each play
selects, and add `--limit` to narrow them. `ansible-inventory --graph` shows the
group structure. `ansible-inventory --list` prints resolved variables as well,
so treat its output as potentially sensitive.

**Checked locally:** `--list-hosts` with `--limit` on one host listed only that
host in the invented inventory. ansible-core 2.22.1, 2026-12-23.

</details>

## 02 · Playbooks, tasks and modules

### ANS-02.1 · What are a playbook, a play, a task and a module?

<details>
<summary>Reveal answer and reasoning</summary>

A playbook is a file containing one or more plays. A play connects a set of
hosts to the tasks (or roles) to run on them. A task calls one module with
arguments. A module is the unit that does the actual work, such as copying a
file or rendering a template.

</details>

### ANS-02.2 · Why write `ansible.builtin.copy` instead of just `copy`?

<details>
<summary>Reveal answer and reasoning</summary>

The fully qualified collection name says exactly which module is meant. Short
names can be ambiguous when collections provide modules with the same name, and
a fully qualified name makes it clear where a module comes from when reading a
playbook.

</details>

### ANS-02.3 · Why prefer a dedicated module over `shell` or `command`?

<details>
<summary>Reveal answer and reasoning</summary>

A module for a resource describes the state you want (a directory exists, a
file has these contents) and checks whether a change is needed. `command` and
`shell` run whatever you give them and normally report a change every time. If
you must use them, add a guard such as `creates`/`removes` or a truthful
`changed_when`, so repeated runs report correctly.

</details>

### ANS-02.4 · Why can `-e port=9090` be rejected by a task that checks for an integer?

<details>
<summary>Reveal answer and reasoning</summary>

The `key=value` form passes the value as a string. To pass a number or another
typed value, give extra variables as JSON or YAML, for example
`-e '{"port": 9090}'`, or load them from a file with `-e @file.json`.

**Checked locally:** the lab's `site.yml` with `-e lab_port=9090 --check` failed
at its input validation with `LAB_INPUT_VALIDATION` because the value was a string,
and nothing was changed. ansible-core 2.22.1, 2026-12-23.

</details>

### ANS-02.5 · What does `--syntax-check` prove, and what does it not prove?

<details>
<summary>Reveal answer and reasoning</summary>

It parses the playbook and reports structural errors, without connecting to any
host or running tasks. It does not evaluate variable values or prove that the
tasks will work. Treat it as a first, quick filter, followed by a preview and a
run in a disposable environment.

**Checked locally:** a small invented playbook with an invalid task keyword
failed `--syntax-check` with exit code 4. Another playbook that used an
undefined variable and notified a handler that does not exist still passed
`--syntax-check` with exit code 0. ansible-core 2.22.1, 2026-12-23.

</details>

## 03 · Idempotence, check mode and handlers

### ANS-03.1 · What is idempotence, and how do you test it?

<details>
<summary>Reveal answer and reasoning</summary>

Running the same playbook again with the same inputs leaves the system in the
same state and reports no changes. Test it by applying twice in a disposable
environment and checking that the second recap shows `changed=0`. Modules that
describe state are usually idempotent; unguarded `command` or `shell` tasks are
not.

</details>

### ANS-03.2 · What do `ok`, `changed`, `skipped`, `failed` and `unreachable` mean?

<details>
<summary>Reveal answer and reasoning</summary>

`ok` means the task ran and made no change. `changed` means it changed something
(or, in check mode, would). `skipped` means a condition excluded the task, which
says nothing about the configuration it covers. `failed` means the task failed.
`unreachable` means Ansible could not connect to or execute on the host; do not
hide either of the last two with a broad `ignore_errors`.

</details>

### ANS-03.3 · What do `--check` and `--diff` do, and where are they unreliable?

<details>
<summary>Reveal answer and reasoning</summary>

`--check` asks modules to report what they would change without changing it;
`--diff` shows the before and after of files and templates. The preview depends
on each module supporting check mode, and tasks that depend on the result of an
earlier change can predict poorly. It is a review aid, not a guarantee that the
real run will succeed. A diff can also print secrets.

**Checked locally:** the lab's `site.yml` with `--check --diff` against a target
path that did not exist reported the directory, marker file, template and
handler as changes with their diffs, and no `/tmp/devops-ansible.*` directory
existed afterwards. ansible-core 2.22.1, 2026-12-23.

</details>

### ANS-03.4 · When does a handler run, and how often?

<details>
<summary>Reveal answer and reasoning</summary>

A handler runs only if a task that notifies it reports a change. Several
notifications of the same handler are coalesced into one run, and handlers
normally run after the tasks of the play. `meta: flush_handlers` runs the
pending handlers earlier, and is only needed when a later task depends on
them. The name in `notify` must match the handler name exactly.

</details>

### ANS-03.5 · A playbook reports `changed` on every run. What are the usual causes?

<details>
<summary>Reveal answer and reasoning</summary>

Common causes are a `command` or `shell` task without `changed_when` or
`creates`/`removes`, and a template that includes a value that differs every
run, such as a timestamp. Find the first task that reports a change on the
second run and ask what makes its result different.

</details>

## 04 · Roles, precedence, secrets and boundaries

### ANS-04.1 · What is a role, and which folders can it contain?

<details>
<summary>Reveal answer and reasoning</summary>

A role packages reusable automation in a standard layout. Typical folders are
`tasks`, `defaults`, `vars`, `handlers`, `templates`, `files` and `meta`. Only
the parts you need have to exist. The lab's role `service_config` uses
`defaults`, `tasks`, `templates` and `handlers`.

</details>

### ANS-04.2 · Why are role defaults a poor place to enforce a rule?

<details>
<summary>Reveal answer and reasoning</summary>

Defaults have the lowest precedence on purpose, so almost any other variable
source can override them, including extra variables. If a value must be
valid, check it with a task such as `ansible.builtin.assert` before making
changes, as the lab's role does for its port and revision.

</details>

### ANS-04.3 · What are tags for, and what does the `always` tag mean?

<details>
<summary>Reveal answer and reasoning</summary>

Tags let you run or skip chosen tasks with `--tags` and `--skip-tags`. A task
tagged `always` runs even when you select other tags, unless you explicitly
skip `always`. Use `--list-tags` and `--list-tasks` to see what a selection
would run.

**Checked locally:** `--list-tags` on the lab playbook showed `always` and
`config`, and `--list-tasks` showed the input checks tagged `always`.
ansible-core 2.22.1, 2026-12-23.

</details>

### ANS-04.4 · How should secrets be handled in a playbook?

<details>
<summary>Reveal answer and reasoning</summary>

Keep them out of plain text in Git. Ansible Vault encrypts data at rest, but
decrypted values can still appear in task output and logs. Use
`no_log: true` on tasks that handle secrets, `diff: false` where a diff would
print them, and be careful with verbose output and retained logs.

</details>

### ANS-04.5 · How does Ansible differ from Terraform, and can they be used together?

<details>
<summary>Reveal answer and reasoning</summary>

Terraform keeps a state that maps configuration to the resources it manages and
can save a plan before applying it. Ansible runs ordered tasks whose modules
inspect the target and has no comparable state file. A common split is to
create infrastructure with Terraform and configure hosts and applications with
Ansible, but their areas overlap, so decide the boundary by how each tool
actually manages the resource.

</details>

## What was checked

The **Checked locally** notes come from `ansible-core 2.22.1` run on macOS
on 2026-12-23. The lab's own pinned version is `2.21.5`, so behavior and
message text may differ slightly on yours. Only commands that do not change the
host were run: `--version`, `--syntax-check`, `--list-hosts`, `--list-tasks`,
`--list-tags`, `--check`, `--diff` and `ansible-inventory`. The apply,
repeated-apply, drift and cleanup steps of the [lab](../README.md) were not run
for this page, so the idempotence and handler answers are explanations.

Sources:
[Getting started](https://docs.ansible.com/projects/ansible/latest/getting_started/index.html),
[Inventory](https://docs.ansible.com/projects/ansible/latest/inventory_guide/intro_inventory.html),
[Variables and precedence](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html),
[Roles](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html),
[Handlers](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_handlers.html),
[Check and diff modes](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html),
[Vault](https://docs.ansible.com/projects/ansible/latest/vault_guide/index.html).
Reference review: **2026-12-23**; use documentation matching your installed version.

[Ansible lab](../README.md) · [Quick reference](../../docs/quick-reference/ansible.md)
