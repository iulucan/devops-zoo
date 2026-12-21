# Terraform use cases · choose the right starting point

[Project](../README.md) · [Practice studio](../exercises/README.md)

![Two Terraform routes: install the local CLI, or adopt an existing project with the correct state](assets/install-or-operate.svg)

Installing an executable and operating an existing Terraform project solve
different problems. A new laptop can need **both**, in that order.

| Question | A · local CLI setup | B · existing-project operations |
| --- | --- | --- |
| Goal | Run the intended Terraform executable | Safely manage the intended configuration and state |
| Start with | OS, CPU architecture, installation route and version | Repository revision, root module, team runbook and access |
| Main command | Package/binary installation, then `terraform version` | Correct backend initialization, state inspection and plan |
| Version source | Project requirement and team/CI selection | `required_version`, CI/tool-version convention, provider lock file |
| State needed? | No | Yes, the correct existing state/environment |
| Completion evidence | Resolved executable, version/platform and isolated smoke check | Expected addresses, understood plan, authorized change and post-apply check |
| Guide | [01 · install and verify the CLI](01-cli-installation.md) | [03 · adopt and manage an existing project](03-existing-project.md) |

```mermaid
flowchart TD
    Start[Start working with Terraform] --> CLI{Compatible local CLI available?}
    CLI -->|No| Install[Route A: obtain and verify executable]
    CLI -->|Yes| Repo[Route B: inspect the existing project]
    Install --> Repo
    Repo --> Identity[Confirm backend, environment, workspace and inputs]
    Identity --> Init[Initialize with reviewed dependency selections]
    Init --> Inspect[Inspect expected state addresses and plan]
    Inspect --> Expected{Does the proposal match the intended change?}
    Expected -->|No| Investigate[Stop and investigate identity, inputs and drift]
    Expected -->|Yes| Review[Review exact saved plan and apply authorization]
    Review --> Verify[Apply when authorized and verify the result]
```

`terraform init` prepares a working directory; it does not install the CLI or
prove that the selected backend/workspace represents the right environment.
Likewise, a successfully installed CLI does not grant backend or cloud access.

## Hands-on: a fresh checkout must find the same state

```bash
python3 terraform/use-cases/verify_existing_project.py
cat .lab-output/terraform/existing-project-summary.json
```

Run from repository root. The driver uses two fresh copies of the known local
fixture and one explicitly shared **local** state path. The second checkout
finds the existing records and produces a no-change plan. A third deliberately
empty backend proposes new records; the driver rejects that proposal before
apply. It then makes a reviewed metadata update through the correct checkout
and verifies cleanup. No workstation installation or cloud resources change.

The shared local file models handoff on one machine. It is not a production
remote backend, team-access design or concurrent-locking test.

## Related scenario: install software on a VM

[02 · Nginx/cloud-init](02-nginx-cloud-init.md) answers a third question: how
Terraform can pass a software installation recipe to a guest. Its local lab
renders the recipe; actual guest bootstrap and HTTP checks remain separate.

## Keep the right files in Git

| Track after review | Keep private / generated |
| --- | --- |
| `.tf`, nonsecret examples, documentation and CI changes | State, state backups, saved plans and private variable files |
| `.terraform.lock.hcl` when external providers are selected | `.terraform/` cache and backend initialization metadata |
| Explicitly reviewed CLI/provider/module upgrade decisions | Credentials, backend tokens and broad environment/debug dumps |

This repository's built-in-only fixture has no external provider selections;
that does not mean a real provider lock file should be deleted. Make focused
commits for installation guidance, project operations and verified behavior.
Local scratch records are not personal learning scores or cloud deployment evidence.
