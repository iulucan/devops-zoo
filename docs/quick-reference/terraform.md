# Terraform — quick reference

Terraform uses configuration, provider APIs, and state to plan and apply
resource changes. Its reconciliation runs when commands execute. Argo CD's
continuous Kubernetes reconciliation is a separate workflow.

Start with the [local-only lifecycle lab](../../terraform/README.md).
It uses built-in `terraform_data` records rather than cloud infrastructure.

## Vocabulary

| Term | Meaning |
|---|---|
| HCL | Configuration syntax used in `.tf` files |
| Provider | Resource/data-source integration, e.g. a cloud API or built-in Terraform provider |
| Resource | A managed object with a lifecycle and address |
| Data source | Read information through a provider |
| Variable | Input with a type, default, and optional validation |
| Local | Named expression for reuse inside the module |
| Output | Expose a module's result values |
| Module | A configuration directory; child modules provide reuse |
| Backend | Where state is stored and how supported operations are coordinated |
| Plan | Proposed actions based on configuration, inputs, state, and provider reads |

Files in one module directory are loaded together; `main.tf` is a convention,
not a required filename. `for_each` uses stable map keys/set members; `count`
uses numeric instances. Choose addresses that remain meaningful when the
collection changes.

## Commands to reach for

Run in the intended module directory:

```bash
terraform version
terraform init                       # initialize backend/provider dependencies
terraform fmt -check -recursive       # check formatting; omit -check to rewrite
terraform validate                   # configuration consistency, not a full deployment test
terraform plan -var-file=examples/dev.tfvars -out=create.tfplan
terraform show create.tfplan          # review the saved proposal
terraform apply create.tfplan         # apply that saved plan, without another prompt
terraform output -json
terraform state list
terraform state show 'terraform_data.service["api"]'
terraform console                    # inspect expressions interactively
terraform plan -detailed-exitcode     # 0 no change; 1 error; 2 changes
```

The last command uses default inputs unless a variable file is passed. Use
the same intended inputs when assessing whether an environment is unchanged.
Normal `plan` exit behavior differs: the 0/1/2 distinction requires
`-detailed-exitcode`. Do not let CI treat exit 2 as an execution failure.

Useful expressions for `terraform console` in this lab:

```hcl
var.services["api"].port
keys(var.services)
{ for name, service in var.services : name => service.replicas }
```

## State, lock files, and locking

| Item | Purpose | Git habit |
|---|---|---|
| `terraform.tfstate` | Resource bindings and recorded values | Do not commit |
| Saved plan | Exact proposed operation; may contain sensitive values | Do not commit |
| `.terraform/` | Working/provider/backend initialization data | Do not commit |
| `.terraform.lock.hcl` | External provider version selections and checksums | Normally commit/review |
| State locking | Prevent overlapping state writers where supported | Backend operation; separate from the dependency lock file |

This repo ignores state, saved `.tfplan` files, and private variable inputs;
the lab's nonsecret example `.tfvars` files are explicitly included. Its
built-in provider has no external provider package to lock. When adding
external providers later, review/commit the dependency lock file and use
`init -upgrade` deliberately.

Marking a value `sensitive` hides it in some CLI output; it does not encrypt
state or saved plans. Use a suitably secured backend and access controls for
real environments. Do not upload real state/plan JSON indiscriminately as CI
artifacts or paste them into issues.

## Tips and failure diagnosis

- Separate input validation from planning: `validate` alone does not prove
  that real provider credentials, permissions, or infrastructure will work.
- Inspect `+` create, `~` update, `-` delete, and replacement actions before
  apply; changes to names/keys can have different consequences by provider.
- Keep plan and apply inputs/identity consistent. A saved plan can become
  stale if state changes; create a fresh reviewed plan in that case.
- Avoid manual state-file edits. Removing a binding with `state rm` does not
  delete the actual remote object. Import/moved blocks need a separate lab.
- A state-lock error can mean another operation is active. Investigate before
  considering force-unlock; bypassing a valid lock can corrupt coordination.
- Use modules for reuse and explicit backend/environment isolation for real
  deployments. CLI workspaces alone are not a security boundary.

Official: [language](https://developer.hashicorp.com/terraform/language),
[terraform_data](https://developer.hashicorp.com/terraform/language/resources/terraform-data),
[plan](https://developer.hashicorp.com/terraform/cli/commands/plan),
[state](https://developer.hashicorp.com/terraform/language/state),
[dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock).
