# 10 · CI, security and troubleshooting

[← Previous](09-bootstrap-and-installation.md) · [Station map](README.md#station-map) · [Capstone →](capstone.md)

> **Goal:** Diagnose the earliest failure and retain only suitable evidence.

[Related lesson/code](../README.md) · **5 questions / 10 points**

### TF-10.1 · Why can set -e terminate a perfectly valid Terraform planning step?

<details>
<summary>Reveal answer and reasoning</summary>

A changed plan exits two when detailed-exitcode is enabled. Capture and distinguish 0/1/2 explicitly rather than treating two as an error or masking all failures.

</details>

### TF-10.2 · What does sensitive = true do for a normal persisted value?

<details>
<summary>Reveal answer and reasoning</summary>

It suppresses selected presentation of the value. It does not encrypt the state or saved plan. Ephemeral and write-only features have separate version/provider constraints; do not assume them for every attribute.

</details>

### TF-10.3 · Should a CI job blindly apply every PR plan with production credentials?

<details>
<summary>Reveal answer and reasoning</summary>

No. Separate untrusted verification from authorized apply, use scoped credentials and a reviewed candidate, and coordinate backend/state access.

</details>

### TF-10.4 · What should you inspect when init or plan fails?

<details>
<summary>Reveal answer and reasoning</summary>

First identify the exact command and error: incompatible CLI, invalid configuration/input, unavailable provider/backend, authentication, permissions or locking. Do not delete state or disable locks as a generic repair.

</details>

### TF-10.5 · Does a passing local bootstrap recipe test prove a real Nginx deployment?

<details>
<summary>Reveal answer and reasoning</summary>

No. It proves configuration/state behavior and the inspected recipe contract. A cloud account, supported image, network access, successful guest bootstrap and actual HTTP evidence are still needed.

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
terraform validate -no-color
if terraform plan -input=false -no-color -detailed-exitcode > checked-plan.log; then
  result=0
else
  result=$?
fi
case "$result" in
  0) printf 'No changes\n' ;;
  2) printf 'Successful plan with changes; review before apply\n' ;;
  *) cat checked-plan.log; exit "$result" ;;
esac
test "$result" -eq 2
)
```

<details>
<summary>Compare your observation</summary>

A fresh-state plan succeeds with changes and is correctly classified as exit 2. No apply occurs; normal errors remain failures.

</details>

## Tip / trick

Upload small allowlisted summaries. Real state, plan JSON, binary plans and broad debug logs can contain secrets.

## Record and continue

Record scores for **TF-10.1–.5** in station **10**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](09-bootstrap-and-installation.md) · [Capstone →](capstone.md)
