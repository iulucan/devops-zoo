# 01 · Installation and toolchain

[← Workbook](README.md) · [Station map](README.md#station-map) · [Next →](02-iac-and-providers.md)

> **Goal:** Choose the correct executable and verify it before init.

[Related lesson/code](../use-cases/01-cli-installation.md) · **5 questions / 10 points**

### TF-01.1 · What is the difference between installing Terraform and running terraform init?

<details>
<summary>Reveal answer and reasoning</summary>

Installation makes the CLI executable available. init prepares a particular working directory: backend metadata, modules and provider dependencies as required. init does not install the Terraform CLI itself.

</details>

### TF-01.2 · Which archive should an Apple Silicon machine normally use?

<details>
<summary>Reveal answer and reasoning</summary>

The native macOS ARM64 archive. An Intel Mac normally uses Darwin AMD64. Compare the operating system and CPU architecture and inspect which executable PATH resolves; emulation can make those observations differ.

</details>

### TF-01.3 · Why might terraform version still show an old release after installation?

<details>
<summary>Reveal answer and reasoning</summary>

An earlier PATH entry, alias, shell command cache or version-manager shim may resolve first. Inspect type -a terraform and the executable path before reinstalling or deleting anything.

</details>

### TF-01.4 · Does required_version download the requested CLI?

<details>
<summary>Reveal answer and reasoning</summary>

No. It constrains which CLI may run the configuration. A package manager, explicit binary install or CI setup step must select and install the actual executable.

</details>

### TF-01.5 · Does a checksum downloaded beside an archive independently prove publisher identity?

<details>
<summary>Reveal answer and reasoning</summary>

A matching digest checks bytes against that manifest. Authenticity also depends on the trusted origin/signature verification. Follow the official signed-checksum procedure and verify the signing identity; do not blindly trust an arbitrary checksum.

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
command -v terraform
terraform version -json > version.json
python3 - <<'PY'
import json
from pathlib import Path
v=json.loads(Path('version.json').read_text())
assert v['terraform_version'] and v['platform']
print('Executable version:',v['terraform_version'],'platform:',v['platform'])
PY
terraform init -backend=false -input=false -no-color
terraform validate -no-color
)
```

<details>
<summary>Compare your observation</summary>

Record the actual CLI version/platform. init and validate succeed for a fresh copy of this built-in-only example. This drill checks an already installed CLI; the installation guide covers obtaining it.

</details>

## Tip / trick

Keep the project baseline distinct from the latest upstream release. Test an upgrade before changing the shared CI pin.

## Record and continue

Record scores for **TF-01.1–.5** in station **01**: `null` / `0` / `1` / `2`. Track actual practice separately as `not_run` / `observed` / `reproduced`. [Worksheet](progress-template.md) · [Terraform charts](../../docs/progress/terraform.md).

[Official reference](https://developer.hashicorp.com/terraform/install) · [Terraform cheat sheet](../../docs/quick-reference/terraform.md)

[← Workbook](README.md) · [Next →](02-iac-and-providers.md)
