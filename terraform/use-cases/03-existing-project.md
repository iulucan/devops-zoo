# Use case 03 · adopt and manage an existing Terraform project

[Choose a route](README.md) · [Install/select the CLI](01-cli-installation.md) · [Project](../README.md)

> **Scenario:** the repository and infrastructure already exist. You are using
> a new checkout or joining the project. Your first task is to identify and
> understand the existing environment before proposing a change.

## 1 · Read the project contract before init

Start from the repository root:

```bash
git status --short --branch
git log -5 --oneline
cat terraform/versions.tf
cat github-actions/workflow-examples/terraform.yml
```

Confirm the root module, intended source revision and the team's installation,
backend and apply instructions. A repository can contain several independent
root modules; running from the wrong directory can target different state.

For this project, the baseline CLI is **1.16.0** and CI also checks **1.17.2**.
Select an appropriate executable using [route A](01-cli-installation.md).
The root lab uses only built-in `terraform_data`: no real infrastructure exists
behind its service metadata. Do not confuse this fixture with a cloud project.

| Identity to confirm | Why it matters |
| --- | --- |
| CLI / `required_version` | The selected executable must understand the configuration |
| Provider lock selections | A normal onboarding should retain reviewed dependency versions |
| Backend location and state key | Same source with another state can look like a new deployment |
| Workspace / environment mapping | An empty/new workspace can produce misleading additions |
| Input files and variables | Different inputs can propose legitimate but unintended changes |
| Backend and provider identities | State access and cloud/API authorization are separate capabilities |

## 2 · Initialize the intended working directory

For a real team project, use its documented backend configuration and access
method. Do not invent a state key or create a new workspace to make init succeed.
With a reviewed external-provider lock file, a typical initialization is:

```bash
# Run inside the intended root module after obtaining its documented access/config.
terraform version
terraform init -lockfile=readonly
terraform workspace show
terraform providers
terraform validate
```

This is a command pattern, not an instruction to connect this local fixture to
an unspecified production backend. Supply the project's approved partial backend
configuration when needed. Avoid credentials in command-line/backend files:
initialization metadata and plans can retain backend configuration values.

`-lockfile=readonly` prevents writing dependency selections; it does not make
initialization globally read-only. A missing/incompatible provider selection is
a reason to investigate or make a reviewed dependency change. Do not add
`init -upgrade`, `-reconfigure` or `-migrate-state` as generic onboarding fixes.
The latter options have distinct backend reconfiguration/migration purposes.

## 3 · Inspect before changing anything

After the backend/environment is confirmed:

```bash
terraform state list
terraform fmt -check -recursive
terraform validate
```

Compare expected addresses with the team runbook. An empty list or a missing-state
error in an established environment deserves investigation. It could be the wrong root, state location,
workspace or credentials, or a genuinely empty project. Do not apply a create
plan merely because it exits successfully.

For **this repository's local fixture only**, after it has been applied with the
dev inputs, expected addresses are:

```text
terraform_data.service["api"]
terraform_data.service["worker"]
```

Reading raw state/output can reveal sensitive values in real projects. Inspect
only what the task needs; keep full dumps out of PRs and shared artifacts.

## 4 · Propose one focused change

Work on a feature branch. Keep formatting/refactoring, provider upgrades and
infrastructure behavior changes separately reviewable when possible.

In this toy project, `examples/dev.tfvars` describes the baseline and
`examples/scaled.tfvars` changes API replica **metadata** from one to two.
The [verified handoff](#repeatable-local-handoff) below makes and inspects that
change against existing state. It does not scale a real service.

For a real project use its chosen input file, not these toy values. Plan in a
dedicated Bash session, with approved inputs and a private plan path:

```bash
: "${TEAM_INPUT_FILE:?Set the approved input file for this root/environment}"
: "${PRIVATE_PLAN_FILE:?Set a private saved-plan path outside tracked content}"
if terraform plan -input=false -lock-timeout=30s \
  -var-file="$TEAM_INPUT_FILE" -detailed-exitcode -out="$PRIVATE_PLAN_FILE"; then
  plan_status=0
else
  plan_status=$?
fi
case "$plan_status" in
  0) printf 'No changes: confirm this matches your intent.\n' ;;
  2) printf 'Changes proposed: inspect the exact saved plan before approval.\n' ;;
  *) printf 'Plan failed with status %s\n' "$plan_status" >&2; exit "$plan_status" ;;
esac
terraform show "$PRIVATE_PLAN_FILE"
```

Inspect the intended provider/account/environment, address set, additions,
updates, replacements, deletions and output changes. Check how the project's
backend coordinates writers. A successful plan is not apply authorization, and
a backend's locking mechanism is not a substitute for team coordination.

## 5 · Review, apply and verify through the project process

Open the focused PR with the intended behavior and suitable nonsecret evidence.
Commit source and reviewed lock-file changes; keep the saved plan and state
private. Apply through the project's authorized CI/operator process. A saved
plan is treated as approval when supplied to apply and does not ask for another
interactive confirmation.

When authorized for that exact saved plan, the operation is:

```bash
: "${PRIVATE_PLAN_FILE:?Use the exact reviewed plan}"
terraform apply "$PRIVATE_PLAN_FILE"
```

If state changed since planning, generate and review a fresh plan instead of
forcing a stale one. Verify the actual result and a fresh plan using the same
inputs; a surprising residual diff needs explanation. Application health has
its own checks beyond provider success.

Do not destroy an existing shared environment as a routine end-of-session step.
The toy driver below destroys only the two local records it created in its own
temporary state. Rollback is a new deliberate change/plan, not a reason to remove
state or replay an old plan blindly.

## Repeatable local handoff

```bash
python3 terraform/use-cases/verify_existing_project.py
cat .lab-output/terraform/existing-project-summary.json
```

The built-in-only driver performs these actual operations:

| Phase | Verified result |
| --- | --- |
| Checkout A | Init a new owned local backend; review/apply two record additions |
| Checkout B | Fresh init points to that same state; both addresses/IDs are found |
| Baseline | Same dev inputs produce detailed plan exit 0 |
| Wrong-backend demonstration | Missing-state error is confirmed; another empty path proposes two additions, rejected before apply |
| Focused update | Correct checkout proposes only API update, preserves both IDs and worker metadata |
| Verification | Same scaled inputs now produce plan exit 0 |
| Owned cleanup | Review/apply two deletions, verify empty state and remove temporary directories |

The local backend path is generated inside the driver's new temporary directory.
It is never the root lab's manual state. The wrong-backend fixture remains
unapplied. On failure only this local-only sandbox is removed; do not generalize
that strategy to cloud resources. Retained evidence is a small allowlisted
summary, not state or saved plans.

This demonstrates handoff across fresh directories on one machine. It does not
test remote credentials, cloud API refresh, multi-user concurrency or backend
locking contention. Those require a separate owned environment.

References: [init behavior](https://developer.hashicorp.com/terraform/cli/commands/init),
[provider dependency selections](https://developer.hashicorp.com/terraform/language/files/dependency-lock),
[local backend](https://developer.hashicorp.com/terraform/language/backend/local),
[plan options and exit codes](https://developer.hashicorp.com/terraform/cli/commands/plan).
Reviewed **2026-11-22**.
