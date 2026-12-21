# Terraform fundamentals: local state and lifecycle

Learn Terraform using its built-in `terraform_data` resource. The lab stores
two service specifications in local state. It does not deploy servers,
containers, or Kubernetes workloads; `replicas` is metadata in this exercise.
No cloud account or external provider download is required.

Reference: [Terraform cheat sheet](../docs/quick-reference/terraform.md).
Choose between **[local CLI setup and existing-project operations](use-cases/README.md)**.
The [existing-project handoff](use-cases/03-existing-project.md) shows how a fresh
checkout finds the intended state before reviewing a change.
The [CLI installation guide](use-cases/01-cli-installation.md) explains workstation setup;
[Nginx/cloud-init](use-cases/02-nginx-cloud-init.md) demonstrates a Terraform-assisted
installation recipe. These bounded examples distinguish installing the Terraform CLI, bootstrapping a service
and managing an existing configuration.

Start the **[practice studio](exercises/README.md)** for 50 explained questions,
ten local command drills, installation use cases and separate personal charts.

## What the files teach

| File | Concept |
|---|---|
| `versions.tf` | Terraform CLI compatibility constraint |
| `variables.tf` | Typed inputs, defaults, and validation |
| `main.tf` | Locals, resource blocks, and stable `for_each` keys |
| `outputs.tf` | Read applied values and resource identities |
| `examples/dev.tfvars` | Explicit initial input values |
| `examples/scaled.tfvars` | Change only the API's desired replica metadata |

The `services` map in a variable file replaces that whole input value; it is
not deep-merged with the default map. Keep both service entries in overrides
when both records should remain managed.

## Manual exercise

Baseline Terraform **1.16.0**, also checked with **1.17.2** in CI; install through the
[official instructions](https://developer.hashicorp.com/terraform/install).
Run from this repository:

```bash
cd terraform
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -var-file=examples/dev.tfvars -out=create.tfplan
terraform show create.tfplan              # expect two additions
terraform apply create.tfplan
terraform output -json
terraform state list
terraform state show 'terraform_data.service["api"]'
terraform plan -var-file=examples/dev.tfvars -detailed-exitcode
```

The last command should exit **0** because nothing changed. With
`-detailed-exitcode`, **2** means a successful plan with changes, while **1**
means an error. Saved plans apply without another approval prompt; inspect
the exact saved file before applying it.

```bash
terraform plan -var-file=examples/scaled.tfvars -out=update.tfplan
terraform show update.tfplan              # one in-place update
terraform apply update.tfplan
terraform output -json                   # API replicas 2; worker still 1
terraform plan -destroy -var-file=examples/scaled.tfvars -out=destroy.tfplan
terraform show destroy.tfplan             # two deletions
terraform apply destroy.tfplan
terraform state list                     # no managed resource addresses remain
```

Compare `service_ids` before/after the update: IDs remain stable. Changing
`terraform_data.input` updates its stored value; replacement behavior is a
separate concept. Changing a `for_each` key changes the resource address and
can plan deletion/creation; always inspect the proposed actions.

## Repeatable verification

```bash
bash terraform/test_lifecycle.sh
cat .lab-output/terraform/summary.json
```

From the repository root, the script creates a fresh temporary copy, isolates
Terraform data/state there, then verifies formatting, init, validate, four
invalid inputs, create/apply, no-change plans, an in-place update with stable
IDs, destroy, and empty state. It checks planned addresses/provider/actions
before each apply. Your manually created state in `terraform` is
not used by this script.

Temporary state and saved plans are removed after success. On failure the
script attempts to destroy its temporary records; if that cleanup fails, it
keeps the temporary directory and prints its location. The CI workflow uses
the same script and retains only a nonsecret summary and this toy lab's log
for seven days. State files and binary/JSON plans are not uploaded.

## Observe and explain

1. Why does the second unchanged plan exit 0 rather than recreate records?
2. Which resource address changes when the API's replica metadata changes?
3. Why can an update preserve an ID, while changing a `for_each` key may not?
4. How do variable validation, `validate`, and `plan` catch different mistakes?
5. Why is deleting a state file different from destroying managed resources?

This is configuration/state practice. Real provider API refresh, remote
backend access, concurrent state locking, drift, and infrastructure imports
need their own later exercises. A useful next step is extracting this local
example into a reusable module before introducing a cloud provider.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [exercises/README.md](exercises/README.md) | Questions, bounded drills, capstone and personal progress |
| [use-cases/README.md](use-cases/README.md) | Compare local installation with existing-project management |
| [use-cases/01-cli-installation.md](use-cases/01-cli-installation.md) | Install/verify Terraform on macOS, Linux, Windows and CI |
| [use-cases/02-nginx-cloud-init.md](use-cases/02-nginx-cloud-init.md) | Render a guest Nginx recipe; separate actual VM integration reference |
| [use-cases/03-existing-project.md](use-cases/03-existing-project.md) | Adopt the correct state, review a plan and verify an authorized change |
| [use-cases/verify_existing_project.py](use-cases/verify_existing_project.py) | Fresh-checkout, shared local state and wrong-backend rejection lab |
| [main.tf](main.tf) | Built-in terraform_data service resources |
| [variables.tf](variables.tf) | Input types, defaults and validation |
| [outputs.tf](outputs.tf) | State-derived nonsecret outputs |
| [versions.tf](versions.tf) | Terraform version constraints |
| [examples/](examples) | Tracked nonsecret input profiles |
| [test_lifecycle.sh](test_lifecycle.sh) | Isolated plan/apply/update/destroy exercise |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
