# 02 · IaC, providers and resource boundaries

[← Previous](01-installation.md) · [Station map](README.md#station-map) · [Next →](03-hcl-and-expressions.md)

> **Goal:** Explain exactly what this configuration manages.

[Related lesson/code](../README.md) · **5 questions / 10 points**

### TF-02.1 · What does Terraform manage in the existing local lab?

<details>
<summary>Reveal answer and reasoning</summary>

Two terraform_data service specifications in local state. Their ports and replica counts are metadata; no server, container or replica is actually deployed.

</details>

### TF-02.2 · What does a provider normally contribute?

<details>
<summary>Reveal answer and reasoning</summary>

Resource/data-source schemas and operations for a target API or system. The built-in Terraform provider supplies terraform_data without a separate plugin download.

</details>

### TF-02.3 · Does declaring a cloud provider authenticate you or grant cloud permissions?

<details>
<summary>Reveal answer and reasoning</summary>

No. Provider configuration, credentials and API authorization are distinct. Use appropriately scoped short-lived access and review the intended account/project before a real plan or apply.

</details>

### TF-02.4 · Why does .terraform.lock.hcl differ from required_version?

<details>
<summary>Reveal answer and reasoning</summary>

The lock file records selected external provider versions and checksums; required_version constrains the CLI. The lock file does not pin the Terraform executable or generally lock remote module versions.

</details>

### TF-02.5 · Does Terraform automatically become a package manager because a resource contains package names?

<details>
<summary>Reveal answer and reasoning</summary>

No. A provider or a guest bootstrap/configuration tool must perform installation. In the Nginx example Terraform renders user data, and cloud-init would run the package operation inside an actual VM.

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
terraform providers > providers.txt
cat providers.txt
grep -F 'terraform.io/builtin/terraform' providers.txt
test ! -e .terraform.lock.hcl
)
```

<details>
<summary>Compare your observation</summary>

The configuration uses terraform.io/builtin/terraform. A fresh built-in-only directory needs no external provider selections in a lock file. This is specific to this fixture, not advice to delete a real project lock file.

</details>

## Tip / trick

Review provider sources and locked dependency updates in Git. Keep .terraform caches and state out of commits.

## Record and continue

Record scores for **TF-02.1–.5** in station **02**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/language/files/dependency-lock) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Previous](01-installation.md) · [Next →](03-hcl-and-expressions.md)
