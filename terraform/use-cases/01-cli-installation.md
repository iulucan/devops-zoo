# Use case 01 · install and verify Terraform CLI

[Choose a route](README.md) · [Project](../README.md) · [Installation questions](../exercises/01-installation.md) · [Next: existing project](03-existing-project.md)

> **Goal:** obtain the right executable, verify its version/platform and run a
> first isolated init/validate. Installing Terraform and installing software on
> a VM through Terraform are different operations.

## Pick a route

| Environment | Route | Version behavior |
| --- | --- | --- |
| macOS with Homebrew | Official HashiCorp tap below | Installs the tap's current selection |
| Ubuntu / Debian | Official signed APT repository | Repository candidate; inspect before installing |
| Windows | Official ZIP, extract and add its directory to user PATH | Choose an explicit release and architecture |
| Project-specific toolchain | Official binary in an owned directory | Explicit version, independent of global PATH |
| GitHub Actions | Pinned setup action + explicit CLI version | Repeatable version selection on a fresh runner |

This repository's baseline is **1.16.0**. The official download page lists
**1.17.2** as checked on **2026-11-22**. CI checks both; do not mistake a
compatibility constraint or provider lock file for a CLI installer.

## macOS · Homebrew

With Homebrew already installed, run on your own machine:

```bash
brew tap hashicorp/tap
brew install hashicorp/tap/terraform
type -a terraform
terraform version
```

If Terraform is already managed by another installer/version manager, inspect
its resolved path before choosing an upgrade route. A tap install does not
promise the project's exact baseline version. Use the explicit binary route
when you need that version. Native Apple Silicon uses `darwin_arm64`; Intel
uses `darwin_amd64`. Rosetta/emulation and PATH can affect what you actually run.

## Ubuntu / Debian · signed APT repository

These are administrative installation steps for an owned supported machine,
not commands executed by the local workbook. Start by obtaining and inspecting
the repository key:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg
key_file=$(mktemp)
curl --fail --show-error --location https://apt.releases.hashicorp.com/gpg --output "$key_file"
gpg --show-keys --fingerprint "$key_file"
```

Compare the displayed signing fingerprint with the current official HashiCorp
package-signing information before installing the key. Use the official
[installation tutorial](https://developer.hashicorp.com/terraform/tutorials/aws-get-started/install-cli)
and [release security information](https://www.hashicorp.com/en/trust/security).
Do not copy an unverified key ID or use deprecated `apt-key add` instructions.
After that verification, in the same Bash session:

```bash
gpg --dearmor --output "${key_file}.gpg" "$key_file"
sudo install -m 0644 "${key_file}.gpg" /usr/share/keyrings/hashicorp-archive-keyring.gpg
. /etc/os-release
repo_codename=${UBUNTU_CODENAME:-${VERSION_CODENAME:-}}
test -n "$repo_codename"
printf 'deb [arch=%s signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com %s main\n' \
  "$(dpkg --print-architecture)" "$repo_codename" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt-get update
apt-cache policy terraform
sudo apt-get install terraform
terraform version
rm -- "$key_file" "${key_file}.gpg"
```

Confirm the actual distribution codename is supported by the repository. A
derivative distribution can require its documented base codename; do not guess
one merely to suppress a repository error. Do not repurpose `VERSION_ID` as an
APT suite. Inspect available versions with `apt-cache madison terraform` when
selecting an exact package version; package version strings can include a suffix.

## Windows · explicit official ZIP

1. Choose Windows AMD64 or ARM64 for the intended execution environment on the
   [official download page](https://developer.hashicorp.com/terraform/install).
2. Verify the ZIP against the official checksum and signed-checksum procedure.
3. Extract `terraform.exe` to an owned directory such as a Terraform tool folder
   under your user profile. Add that **directory** to your user PATH through
   Windows environment settings, then open a new terminal.
4. Inspect the selected executable in PowerShell:

```powershell
Get-Command terraform -All
terraform version -json
```

The workstation CLI can run natively on Windows. The workbook's Bash snippets
require a suitable Bash environment; WSL needs the **Linux** executable inside
WSL, not a copied Windows binary. Guest Linux/cloud-init remains a separate
target environment from the workstation running Terraform.

## Exact version · isolated macOS/Linux binary

Use the official release archive and signed-checksum verification instructions
for the chosen version. This complete Bash block demonstrates **checksum
integrity over HTTPS**, not independent GPG signer authentication. For that
additional check, verify the signed manifest with a validated HashiCorp signing
key before trusting its digest. The [official install page](https://developer.hashicorp.com/terraform/install)
links the checksums, signature and verification tutorial.

```bash
(
set -eu
tf_release=1.16.0
case "$(uname -s)" in Darwin) tf_os=darwin ;; Linux) tf_os=linux ;; *) exit 1 ;; esac
case "$(uname -m)" in x86_64|amd64) tf_arch=amd64 ;; arm64|aarch64) tf_arch=arm64 ;; *) exit 1 ;; esac
download_dir=$(mktemp -d "${TMPDIR:-/tmp}/terraform-cli.XXXXXX")
trap 'rm -rf -- "$download_dir"' EXIT
archive="terraform_${tf_release}_${tf_os}_${tf_arch}.zip"
base_url="https://releases.hashicorp.com/terraform/$tf_release"
curl --fail --show-error --location "$base_url/$archive" --output "$download_dir/$archive"
curl --fail --show-error --location "$base_url/terraform_${tf_release}_SHA256SUMS" --output "$download_dir/SHA256SUMS"
python3 - "$download_dir" "$archive" <<'PY'
from hashlib import sha256
from pathlib import Path
import subprocess, sys, zipfile
folder, name = Path(sys.argv[1]), sys.argv[2]
entries = [line.split() for line in (folder/'SHA256SUMS').read_text().splitlines()]
matches = [digest for digest, filename in entries if filename.lstrip('*') == name]
assert len(matches) == 1
assert sha256((folder/name).read_bytes()).hexdigest() == matches[0]
with zipfile.ZipFile(folder/name) as archive:
    # Extract only the known executable, never arbitrary archive paths.
    binary = folder/'terraform'
    binary.write_bytes(archive.read('terraform'))
binary.chmod(0o755)
subprocess.run([str(binary), 'version', '-json'], check=True)
print('Verified bytes and ran the isolated executable; it is removed on exit.')
PY
)
```

This temporary route demonstrates obtaining/running an exact executable without
overwriting your global installation or editing shell startup files. To keep a
toolchain, deliberately copy the verified executable to a new owned versioned
directory and invoke its absolute path. Do not silently replace another manager's
binary. Downloads require internet access; this command is not part of the
offline workbook drills.

## Handoff · select the CLI for an existing project

After installation, read the project's `required_version`, CI version and team
tool-version convention before choosing an executable. An exact binary can be
invoked by its absolute path without replacing the global installation. Keep
using that same executable for init, plan and apply; mixing versions during a
change makes the resulting evidence harder to interpret.

The provider lock file selects external provider dependencies, not the CLI.
Re-running `init` or deleting `.terraform/` will not install a different Terraform
executable. A CLI upgrade and a provider upgrade are separate reviewed changes.

Continue with [existing-project operations](03-existing-project.md) to confirm
the state/backend/environment. First run the isolated smoke check below if you
only want to verify the workstation setup; it does not adopt any existing state.

## First project check

After installation, from repository root:

```bash
python3 terraform/exercises/verify_workbook.py --run-drills
```

The driver makes its own temporary configuration/state. `init` prepares that
directory and `validate` checks it. No login/cloud credentials are needed for
this built-in-provider project. For an external provider, init installs its
plugin; authentication and real API access remain separate requirements.

| Symptom | Check first |
| --- | --- |
| Command not found | Installation directory and current terminal PATH |
| Wrong version | `type -a terraform`, alias/shim and chosen executable |
| Bad CPU / executable format | OS/architecture versus downloaded archive |
| init cannot download a provider | Network, proxy, registry and provider constraints |
| Unsupported Terraform version | CLI versus required_version; choose a compatible toolchain |

CI uses the existing SHA-pinned setup action with explicit **1.16.0 / 1.17.2**
versions in [terraform.yml](../../github-actions/workflow-examples/terraform.yml). These runs
verify the CLI/lab on Ubuntu; they do not claim that Homebrew, APT and Windows
installation routes were executed on your workstation.
