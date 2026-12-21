# 08 · Modules and interfaces

[← Previous](07-resource-addresses.md) · [Station map](README.md#station-map) · [Next →](09-bootstrap-and-installation.md)

> **Goal:** Keep reusable configuration explicit and small.

[Related lesson/code](../README.md) · **5 questions / 10 points**

### TF-08.1 · What is the root module?

<details>
<summary>Reveal answer and reasoning</summary>

The configuration directory where Terraform is run. Child modules are called through module blocks with their own variables, resources and outputs.

</details>

### TF-08.2 · Do child modules automatically inherit arbitrary root variables?

<details>
<summary>Reveal answer and reasoning</summary>

No. Pass declared input values through module arguments. Provider inheritance has its own rules and is distinct from arbitrary variable visibility.

</details>

### TF-08.3 · What belongs in a reusable module's public interface?

<details>
<summary>Reveal answer and reasoning</summary>

Typed inputs with meaningful validation/defaults and useful outputs. Keep internal implementation details out unless callers need them to make decisions.

</details>

### TF-08.4 · Does the provider dependency lock file pin a remote module version?

<details>
<summary>Reveal answer and reasoning</summary>

Not generally. Declare and review appropriate module source/version constraints separately. Local source modules are versioned with their containing repository.

</details>

### TF-08.5 · Does extracting code into a module guarantee safe state addresses?

<details>
<summary>Reveal answer and reasoning</summary>

No. Resource addresses can change when moving resources into a child module. Plan and migrate intentionally so a refactor does not unexpectedly recreate objects.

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
mkdir -p modules/naming
cat > modules/naming/main.tf <<'HCL'
variable "environment" {
  type = string
}
output "label" {
  value = "${var.environment}-web"
}
HCL
cat > module-demo.tf <<'HCL'
module "naming" {
  source      = "./modules/naming"
  environment = var.environment
}
HCL
terraform init -backend=false -input=false -no-color
terraform validate -no-color
test "$(terraform console <<'HCL'
module.naming.label
HCL
)" = '"dev-web"'
)
```

<details>
<summary>Compare your observation</summary>

A local child module receives dev explicitly and returns dev-web. It defines no resource and performs no remote module/provider download.

</details>

## Tip / trick

Document the contract and lifecycle implications of module changes; reuse alone does not provide isolation or ownership.

## Record and continue

Record scores for **TF-08.1–.5** in station **08**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/modules) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](07-resource-addresses.md) · [Next →](09-bootstrap-and-installation.md)
