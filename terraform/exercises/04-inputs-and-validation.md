# 04 · Inputs, types and validation

[← Previous](03-hcl-and-expressions.md) · [Station map](README.md#station-map) · [Next →](05-plans-and-apply.md)

> **Goal:** Reject the wrong configuration before applying it.

[Related lesson/code](../variables.tf) · **5 questions / 10 points**

### TF-04.1 · Does a tfvars services map deep-merge with the default services map?

<details>
<summary>Reveal answer and reasoning</summary>

No. It replaces that input value. Include all intended service entries in the supplied map or omitted keys may no longer be desired.

</details>

### TF-04.2 · What does nullable = false prevent?

<details>
<summary>Reveal answer and reasoning</summary>

It disallows null as the variable's final value under its rules. Type constraints and custom validation still handle different invalid values and business conditions.

</details>

### TF-04.3 · Does terraform validate prove credentials, runtime inputs and remote APIs are correct?

<details>
<summary>Reveal answer and reasoning</summary>

No. It checks configuration consistency after initialization. A plan evaluates selected inputs and may contact providers/backends; apply and application health are additional boundaries.

</details>

### TF-04.4 · Why reject a replica count of 1.5 in this local example?

<details>
<summary>Reveal answer and reasoning</summary>

The desired specification requires an integer between one and five. Terraform's number type alone permits fractional values, so explicit validation enforces the intended domain.

</details>

### TF-04.5 · Should secret tokens be placed in tracked example tfvars?

<details>
<summary>Reveal answer and reasoning</summary>

No. Use a suitable runtime secret mechanism and protect any state or plan that contains values. Marking a value sensitive primarily controls display and is not encryption.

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
if terraform plan -input=false -no-color -var='environment=qa' > invalid.log 2>&1; then
  printf 'Unexpected accepted input\n' >&2; exit 1
else
  status=$?
fi
test "$status" -eq 1
grep -F 'Invalid value for variable' invalid.log
grep -F 'Environment must be dev, staging, or prod.' invalid.log
)
```

<details>
<summary>Compare your observation</summary>

The command exits 1 specifically because environment=qa violates the declared validation. A missing executable or unrelated provider failure would not satisfy both message checks.

</details>

## Tip / trick

Treat strings, numbers and booleans deliberately when crossing CLI/JSON/configuration boundaries.

## Record and continue

Record scores for **TF-04.1–.5** in station **04**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/values/variables) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](03-hcl-and-expressions.md) · [Next →](05-plans-and-apply.md)
