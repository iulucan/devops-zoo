# Use case 02 · Terraform prepares an Nginx installation

[Project](../README.md) · [Install Terraform CLI first](01-cli-installation.md) · [Questions](../exercises/09-bootstrap-and-installation.md) · [Capstone](../exercises/capstone.md)

> **Goal:** describe how an Ubuntu/Debian cloud VM installs and starts Nginx,
> generate its first-boot recipe with Terraform and verify the local contract.

```mermaid
flowchart LR
    TF[Terraform CLI + reviewed configuration] --> R[Rendered cloud-init user data]
    R --> V[Cloud provider creates an owned VM]
    V --> C[Guest cloud-init installs Nginx]
    C --> H[Guest status + service + HTTP checks]
    TF --> L[Local lab: store and inspect recipe only]
```

The executable lab follows the **local recipe** branch. There is no configured
cloud provider, billable instance, SSH connection, host package change or Nginx
process. `terraform_data.bootstrap` stores configuration in state; it does not
execute that configuration. The VM branch below is a separate integration
reference that requires a real reviewed cloud environment.

## Recipe and responsibility

[bootstrap/main.tf](bootstrap/main.tf) uses `yamlencode` rather than string-built
YAML and prefixes the result with `#cloud-config`. Its contract is:

| Field | Intended action inside a compatible VM |
| --- | --- |
| `package_update: true` | Refresh guest package indexes |
| `packages: [nginx]` | Install the distribution's Nginx package |
| `write_files` | Write the nonsecret training page, owned by root with mode 0644 |
| `defer: true` | Defer the page write until the later cloud-init stage after packages |
| `runcmd` | Check `nginx -t`, then enable/start Nginx with systemd |

The input title has a restricted character/length validation. This protects the
example's content contract; it is not a general HTML sanitization library.
There are no secrets in this recipe. A normal Terraform output/state and VM
user-data service can retain content, so keep credentials out of them.

## Run the no-cloud implementation

From repository root, with Terraform and Python installed:

```bash
python3 terraform/use-cases/verify_bootstrap.py
cat .lab-output/terraform/bootstrap-summary.json
```

The driver creates a fresh temporary directory, rejects an invalid title with
the exact validation message, reviews one built-in resource addition, applies
that local record and checks the YAML round trip and complete recipe object.
It verifies an unchanged plan, updates the title with a stable record ID,
verifies another unchanged plan, reviews/applies destroy and checks empty state.
It removes the owned directory before reporting cleanup. On an unexpected error,
its temporary data is also removed because this fixture has no external objects.
Do not reuse that cleanup strategy for real provider-managed infrastructure.

The summary deliberately reports **`vm_created: false`** and
**`nginx_installed: false`**. Structural recipe checks do not replace cloud-init
schema validation or a real guest boot. Only allowlisted summary fields are
retained; state and plans remain temporary.

## Inspect the rendered recipe yourself

Run this complete block from repository root. The rendered file is temporary:

```bash
(
set -eu
repo_root=$PWD
work=$(mktemp -d "${TMPDIR:-/tmp}/terraform-nginx.XXXXXX")
trap 'cd /; rm -rf -- "$work"' EXIT
cp "$repo_root/terraform/use-cases/bootstrap/main.tf" "$work/"
export TF_DATA_DIR="$work/.terraform" TF_WORKSPACE=default TF_INPUT=0 CHECKPOINT_DISABLE=1
terraform -chdir="$work" init -backend=false -input=false
terraform -chdir="$work" plan -out="$work/create.tfplan"
terraform -chdir="$work" show "$work/create.tfplan"
terraform -chdir="$work" apply "$work/create.tfplan"
terraform -chdir="$work" output -raw cloud_config > "$work/cloud-init.yaml"
cat "$work/cloud-init.yaml"
# If cloud-init is installed in this environment, validate against its schema:
if command -v cloud-init >/dev/null; then
  cloud-init schema --config-file "$work/cloud-init.yaml"
fi
terraform -chdir="$work" plan -destroy -out="$work/destroy.tfplan"
terraform -chdir="$work" show "$work/destroy.tfplan"
terraform -chdir="$work" apply "$work/destroy.tfplan"
test -z "$(terraform -chdir="$work" state list)"
)
```

The optional schema check is not silently claimed as having run when cloud-init
is absent. Inspect the exact installed cloud-init version/schema on your chosen
image, especially deferred writes and package-manager behavior.

## VM integration reference · not applied by this repository

In an **existing reviewed AWS root module** with a configured/locked AWS provider,
an owned account, supported Ubuntu/Debian cloud image, suitable subnet/security
groups and an explicit budget, the handoff looks like this:

```hcl
# Integration fragment, not a standalone runnable cloud configuration.
# Adjust source to the actual relative location in your existing root module.
module "nginx_bootstrap" {
  source     = "./bootstrap"
  site_title = "DevOps training"
}

resource "aws_instance" "training_web" {
  ami                    = var.approved_cloud_init_ami_id
  instance_type          = var.instance_type
  subnet_id              = var.owned_subnet_id
  vpc_security_group_ids = var.reviewed_security_group_ids

  user_data                   = module.nginx_bootstrap.cloud_config
  user_data_replace_on_change = true

  tags = { Name = "owned-devops-training-web" }
}
```

Declare those inputs and select real environment-specific values in that root;
this fragment supplies no AMI, network or credentials. The guest needs package
repository access; a private subnet may require an appropriate egress path.
Keep administrative access restricted rather than opening SSH to the internet.
Review the plan, including the instance replacement caused by changed user data
under the shown setting. A provider apply is **not** a wait-for-Nginx check.

On that owned VM, after it boots, inspect:

```bash
cloud-init status --wait
cloud-init status --long
systemctl is-active nginx
curl --fail --show-error --max-time 5 http://127.0.0.1/
```

Use appropriate guest privileges to inspect `/var/log/cloud-init-output.log`
and `journalctl -u nginx` if needed. The HTTP body should contain your title.
This local-loopback check does not prove remote access, public DNS or TLS.
Record guest/bootstrap/HTTP evidence, then review and apply a destroy plan for
the exact owned cloud resources when the practice is complete. Never delete
state as a substitute for cloud cleanup.

## Choose the right installation tool

| Need | Appropriate role |
| --- | --- |
| VM/network and resource lifecycle | Terraform provider |
| First boot package/setup | Cloud-init / platform bootstrap |
| Reusable preinstalled image | Packer or another image pipeline |
| Ongoing configuration and drift repair | Ansible |
| App release on Kubernetes | Helm / Argo CD according to ownership |

Avoid turning `local-exec` into an implicit host package installer: it runs on
the controller. `remote-exec` brings reachability, credential and recovery
concerns; [HashiCorp recommends other mechanisms when possible](https://developer.hashicorp.com/terraform/language/provisioners).

References: [Terraform/cloud-init tutorial](https://developer.hashicorp.com/terraform/tutorials/provision/cloud-init),
[cloud-init configuration examples](https://docs.cloud-init.io/en/latest/reference/examples.html),
[AWS instance user data](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance#user_data).
Reviewed **2026-11-22**; package versions come from the guest repository and are
not pinned by merely writing `nginx` in this example.
