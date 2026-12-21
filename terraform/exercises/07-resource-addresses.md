# 07 · for_each and stable addresses

[← Previous](06-state-and-outputs.md) · [Station map](README.md#station-map) · [Next →](08-modules-and-reuse.md)

> **Goal:** Predict address changes separately from value changes.

[Related lesson/code](../main.tf) · **5 questions / 10 points**

### TF-07.1 · Which part of terraform_data.service["api"] identifies the instance?

<details>
<summary>Reveal answer and reasoning</summary>

The for_each map key api. It participates in the state address; a display label inside input is a separate value.

</details>

### TF-07.2 · Does changing api.replicas necessarily replace this terraform_data resource?

<details>
<summary>Reveal answer and reasoning</summary>

No. Changing its input updates the stored value in place in this example. The verified lifecycle checks that its ID is preserved; other providers/resources can have different replacement rules.

</details>

### TF-07.3 · What can renaming a for_each key cause without migration metadata?

<details>
<summary>Reveal answer and reasoning</summary>

Terraform can treat the old address as removed and the new address as a new resource, planning delete/create. Review a moved block or other intentional migration when preserving an existing object.

</details>

### TF-07.4 · Why must for_each instance keys be known before resource operations?

<details>
<summary>Reveal answer and reasoning</summary>

Terraform needs stable instance identities to construct its graph and plan. Values that only become known after apply may not be suitable as instance keys.

</details>

### TF-07.5 · Is count always wrong compared with for_each?

<details>
<summary>Reveal answer and reasoning</summary>

No. Choose based on identity needs. Positional indices can shift when lists change; stable map keys often better express independently named objects.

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
terraform console <<'HCL'
keys(var.services)
HCL
terraform plan -input=false -no-color -var='services={frontend={port=8080,replicas=1}}' -out=renamed.tfplan >/dev/null
terraform show -json renamed.tfplan > renamed.json
python3 - <<'PY'
import json
from pathlib import Path
p=json.loads(Path('renamed.json').read_text())
assert [r['address'] for r in p['resource_changes']]==['terraform_data.service["frontend"]']
print('Fresh-state plan has only frontend; this is not a migration of existing api state.')
PY
)
```

<details>
<summary>Compare your observation</summary>

Default keys are api and worker, while the replacement map produces one frontend address in fresh state. The in-state rename/delete scenario is a reasoning question, not claimed as executed here.

</details>

## Tip / trick

Review addresses in the plan before changing map keys. A prettier name can be an infrastructure lifecycle change.

## Record and continue

Record scores for **TF-07.1–.5** in station **07**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](06-state-and-outputs.md) · [Next →](08-modules-and-reuse.md)
