# 03 · HCL, locals and expressions

[← Previous](02-iac-and-providers.md) · [Station map](README.md#station-map) · [Next →](04-inputs-and-validation.md)

> **Goal:** Predict values without treating file order as execution order.

[Related lesson/code](../main.tf) · **5 questions / 10 points**

### TF-03.1 · Are .tf files in one module executed top to bottom by filename?

<details>
<summary>Reveal answer and reasoning</summary>

No. Terraform combines the module configuration and derives dependencies from references and explicit relationships. File splitting is an organization choice.

</details>

### TF-03.2 · What does local.name_prefix evaluate to with environment dev?

<details>
<summary>Reveal answer and reasoning</summary>

dev-lab in this project. Locals name expressions for reuse; they are not independently managed resources or user-supplied variable slots.

</details>

### TF-03.3 · How do a resource reference and a quoted lookalike differ?

<details>
<summary>Reveal answer and reasoning</summary>

terraform_data.service["api"].id references a managed attribute. A literal string containing that text is not an attribute lookup unless an appropriate interpolation/expression is used.

</details>

### TF-03.4 · When should depends_on be added?

<details>
<summary>Reveal answer and reasoning</summary>

For a real dependency that cannot be expressed through normal data references. It is not a general fix for every ordering problem and can make more values unknown during planning.

</details>

### TF-03.5 · Why use yamlencode or jsonencode when producing structured configuration?

<details>
<summary>Reveal answer and reasoning</summary>

They handle the target format's quoting and structure more reliably than hand-built concatenation. The encoded document still needs semantic/schema validation for the consuming tool.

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
test "$(terraform console <<'HCL'
local.name_prefix
HCL
)" = '"dev-lab"'
terraform console <<'HCL'
{ for name, service in var.services : name => service.port }
HCL
)
```

<details>
<summary>Compare your observation</summary>

The prefix is dev-lab and the map contains api:8080 and worker:9090. Console evaluates expressions; it does not deploy either service.

</details>

## Tip / trick

Use terraform console for small expression experiments; use validate and a reviewed plan for the whole configuration.

## Record and continue

Record scores for **TF-03.1–.5** in station **03**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/expressions) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](02-iac-and-providers.md) · [Next →](04-inputs-and-validation.md)
