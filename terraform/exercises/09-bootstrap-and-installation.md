# 09 · Bootstrap and software installation

[← Previous](08-modules-and-reuse.md) · [Station map](README.md#station-map) · [Next →](10-ci-and-troubleshooting.md)

> **Goal:** Place package installation in the correct execution environment.

[Related lesson/code](../use-cases/02-nginx-cloud-init.md) · **5 questions / 10 points**

### TF-09.1 · Who installs Nginx in the cloud-init use case?

<details>
<summary>Reveal answer and reasoning</summary>

The guest cloud-init package module would install it inside a booted VM. Terraform renders/passes the configuration and a cloud provider creates the VM; local terraform_data stores only the recipe.

</details>

### TF-09.2 · Does local-exec run on the newly provisioned VM?

<details>
<summary>Reveal answer and reasoning</summary>

No. It runs on the machine executing Terraform. A local apt install could modify the controller instead of the intended guest.

</details>

### TF-09.3 · When should remote-exec provisioners be a default choice?

<details>
<summary>Reveal answer and reasoning</summary>

They should not be the default. Prefer provider-native capabilities, image building or guest bootstrap/configuration tools where appropriate; provisioners are a last resort with additional failure/credential concerns.

</details>

### TF-09.4 · Does terraform apply success prove cloud-init finished and HTTP is healthy?

<details>
<summary>Reveal answer and reasoning</summary>

No. VM creation and bootstrap completion are separate from application health. Check cloud-init status/logs and a bounded request to the intended endpoint.

</details>

### TF-09.5 · When would Ansible complement the first-boot recipe?

<details>
<summary>Reveal answer and reasoning</summary>

For ongoing configuration, idempotent changes, drift repair and controlled updates. First-boot user data is not automatically an ongoing configuration management loop.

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
yamlencode({ packages = ["nginx"], package_update = true })
HCL
printf 'Rendered package metadata only; no package installation occurred.\n'
)
```

<details>
<summary>Compare your observation</summary>

The console emits a YAML string describing package intent. Continue with the installation capstone to apply and inspect the complete state-backed recipe; a VM boot remains a separate step.

</details>

## Tip / trick

Keep credentials out of user data and Terraform state where possible. Fetch runtime secrets through the platform's workload identity and secret system.

## Record and continue

Record scores for **TF-09.1–.5** in station **09**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/provisioners) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](08-modules-and-reuse.md) · [Next →](10-ci-and-troubleshooting.md)
