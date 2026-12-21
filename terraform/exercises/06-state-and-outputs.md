# 06 · State, outputs and cleanup

[← Previous](05-plans-and-apply.md) · [Station map](README.md#station-map) · [Next →](07-resource-addresses.md)

> **Goal:** Observe stored identities and distinguish forgetting from destroying.

[Related lesson/code](../outputs.tf) · **5 questions / 10 points**

### TF-06.1 · Why does Terraform keep state?

<details>
<summary>Reveal answer and reasoning</summary>

It associates configuration addresses with managed objects and records values/metadata needed for subsequent operations. Protect state access and coordinate writers.

</details>

### TF-06.2 · Does deleting terraform.tfstate destroy real cloud resources?

<details>
<summary>Reveal answer and reasoning</summary>

No. It removes local tracking information and can leave resources orphaned. Use a reviewed destroy operation for intended resources and retain recovery options.

</details>

### TF-06.3 · What does terraform output -json make convenient?

<details>
<summary>Reveal answer and reasoning</summary>

Machine-readable applied output values. It can expose values hidden in normal CLI output, so avoid publishing complete output dumps from secret-bearing configurations.

</details>

### TF-06.4 · Does every backend support identical locking behavior?

<details>
<summary>Reveal answer and reasoning</summary>

No. Locking support and setup depend on the backend. Configure its documented mechanism and avoid concurrent writers rather than assuming a remote URL alone provides locking.

</details>

### TF-06.5 · What should remain after this toy lab's destroy?

<details>
<summary>Reveal answer and reasoning</summary>

No terraform_data resource addresses. A local state file may still exist with metadata/outputs; an empty resource list is different from requiring that no state file exists.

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
terraform plan -input=false -no-color -out=create.tfplan >/dev/null
terraform apply -input=false -no-color create.tfplan >/dev/null
terraform output -json > outputs.json
python3 - <<'PY'
import json
from pathlib import Path
v=json.loads(Path('outputs.json').read_text())
assert set(v['service_ids']['value'])=={'api','worker'}
assert v['service_specs']['value']['api']['replicas']==1
print('Two local record IDs and applied specification verified.')
PY
terraform plan -destroy -input=false -no-color -out=destroy.tfplan >/dev/null
terraform show -no-color destroy.tfplan
terraform apply -input=false -no-color destroy.tfplan >/dev/null
test -z "$(terraform state list)"
)
```

<details>
<summary>Compare your observation</summary>

Two metadata records are created, their outputs are checked, the local-only destroy plan is displayed and applied, and state list is empty. No running services existed to remove.

</details>

## Tip / trick

Back up and control access to real state; do not manually edit it to force an inconvenient plan to disappear.

## Record and continue

Record scores for **TF-06.1–.5** in station **06**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/state) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](05-plans-and-apply.md) · [Next →](07-resource-addresses.md)
