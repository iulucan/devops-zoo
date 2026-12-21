# 05 · Plans, apply and exit codes

[← Previous](04-inputs-and-validation.md) · [Station map](README.md#station-map) · [Next →](06-state-and-outputs.md)

> **Goal:** Review the exact proposal before mutating even local state.

[Related lesson/code](../README.md) · **5 questions / 10 points**

### TF-05.1 · What do plan -detailed-exitcode statuses 0, 1 and 2 mean?

<details>
<summary>Reveal answer and reasoning</summary>

Zero means a successful no-change plan, one an error, and two a successful plan with changes. A shell that treats every nonzero value as failure must handle status two explicitly.

</details>

### TF-05.2 · What is saved by terraform plan -out=create.tfplan?

<details>
<summary>Reveal answer and reasoning</summary>

An executable saved plan containing the proposed operation and associated configuration/state information. It can include sensitive data and should be protected rather than casually committed or uploaded.

</details>

### TF-05.3 · Does terraform apply create.tfplan ask you to approve it again?

<details>
<summary>Reveal answer and reasoning</summary>

No. Supplying a saved plan is treated as approval of that plan. Inspect that exact file and use deliberate pipeline authorization before applying it.

</details>

### TF-05.4 · Can a successful plan guarantee a later cloud apply succeeds?

<details>
<summary>Reveal answer and reasoning</summary>

No. Permissions, API availability, quotas and state may change. A saved plan can become stale; Terraform may reject it after intervening state changes.

</details>

### TF-05.5 · Why inspect provider, address and action before a scripted apply?

<details>
<summary>Reveal answer and reasoning</summary>

It helps ensure the proposal stays within the expected scope. A broad success exit alone cannot tell you whether a different account, resource or replacement was proposed.

</details>

## Mini challenge

Run this complete block from the repository root with Bash, Python 3.10+ and a supported Terraform CLI. It copies only this local built-in-provider fixture into a fresh workspace; it never uses your manually created project state.

```bash
(
set -eu
repo_root=$PWD
test -f "$repo_root/terraform/main.tf"
work=$(mktemp -d "${TMPDIR:-/tmp}/terraform-practice.XXXXXX")
trap 'cd /; rm -rf -- "$work"' EXIT
cp "$repo_root/terraform/"*.tf "$work/"
cd "$work"
export TF_DATA_DIR="$work/.terraform" TF_WORKSPACE=default TF_INPUT=0 TF_IN_AUTOMATION=1 CHECKPOINT_DISABLE=1
terraform init -backend=false -input=false -no-color
if terraform plan -input=false -no-color -detailed-exitcode -out=create.tfplan; then
  status=0
else
  status=$?
fi
test "$status" -eq 2
terraform show -json create.tfplan > plan.json
python3 - <<'PY'
import json
from pathlib import Path
p=json.loads(Path('plan.json').read_text())
changes=p['resource_changes']
assert {r['address'] for r in changes}=={'terraform_data.service["api"]','terraform_data.service["worker"]'}
assert all(r['provider_name']=='terraform.io/builtin/terraform' and r['change']['actions']==['create'] for r in changes)
print('Reviewed exactly two local record additions; no apply performed.')
PY
)
```

<details>
<summary>Compare your observation</summary>

The plan exits 2 with exactly two built-in local record additions. The block deliberately stops before apply and removes its own saved plan on exit.

</details>

## Tip / trick

Keep human-readable plan review and machine assertions consistent; never use a blanket || true around planning.

## Record and continue

Record scores for **TF-05.1–.5** in station **05**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/cli/commands/plan) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](04-inputs-and-validation.md) · [Next →](06-state-and-outputs.md)
