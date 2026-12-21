# Terraform practice studio

![Terraform practice studio: install, describe, review, verify](assets/practice-studio.svg)

[Project guide](../README.md) · [CLI installation](../use-cases/01-cli-installation.md) · [Nginx bootstrap](../use-cases/02-nginx-cloud-init.md) · [Quick recall](quick-check.md) · [Capstone](capstone.md) · [Worksheet](progress-template.md) · [My Learning Progress](../../docs/progress/terraform.md)

**10 stations · 50 explained questions · 10 bounded command drills · installation use cases**

Start by predicting the command or plan, reveal its explanation, then reproduce a
small experiment. Hidden answers, previous/next navigation and the station table
keep the workbook easy to scan. SVG charts have text alternatives and exact
scores remain available in Markdown tables.

## Choose a route

| Goal | Start here |
| --- | --- |
| First Terraform executable | [Install and verify the CLI](../use-cases/01-cli-installation.md) |
| Quick review | [Ten extra recall scenarios](quick-check.md) |
| Guided foundations | Follow the station map |
| Terraform-assisted software installation | [Nginx/cloud-init use case](../use-cases/02-nginx-cloud-init.md) |
| Predict, reject, repair | [Bootstrap recipe capstone](capstone.md) |
| Track independent repetition | [Worksheet](progress-template.md) and [personal charts](../../docs/progress/terraform.md) |

## Station map

| Station | Question page | Outcome |
| --- | --- | --- |
| 01 | [Installation and toolchain](01-installation.md) | Choose the correct executable and verify it before init. |
| 02 | [IaC, providers and resource boundaries](02-iac-and-providers.md) | Explain exactly what this configuration manages. |
| 03 | [HCL, locals and expressions](03-hcl-and-expressions.md) | Predict values without treating file order as execution order. |
| 04 | [Inputs, types and validation](04-inputs-and-validation.md) | Reject the wrong configuration before applying it. |
| 05 | [Plans, apply and exit codes](05-plans-and-apply.md) | Review the exact proposal before mutating even local state. |
| 06 | [State, outputs and cleanup](06-state-and-outputs.md) | Observe stored identities and distinguish forgetting from destroying. |
| 07 | [for_each and stable addresses](07-resource-addresses.md) | Predict address changes separately from value changes. |
| 08 | [Modules and interfaces](08-modules-and-reuse.md) | Keep reusable configuration explicit and small. |
| 09 | [Bootstrap and software installation](09-bootstrap-and-installation.md) | Place package installation in the correct execution environment. |
| 10 | [CI, security and troubleshooting](10-ci-and-troubleshooting.md) | Diagnose the earliest failure and retain only suitable evidence. |

## Shared execution rules

Questions require no tools. Drills target Bash, Python 3.10+ and Terraform within
the checked-in compatibility constraint. This project retains **1.16.0** as its
baseline; CI also checks **1.17.2**, the current official release checked on
**2026-11-22**. Latest and project baseline are different concepts.

Run complete blocks from the repository root. Each copies the known root .tf
fixture into a fresh temporary directory, isolates Terraform data/state and uses
only `terraform.io/builtin/terraform`. There are no cloud resources, credentials,
remote backends or external provider/module downloads. The state station applies
and destroys only local metadata. Other station plans are never applied.

Do not add real provider resources to these scratch drills. Their cleanup removes
only the owned directory; it is appropriate because the fixture has no external
objects. An uncatchable interruption can leave a directory; inspect its exact
owned path before removing it. Keep private inputs, state and saved plans out of
Git and shared artifacts.

```bash
python3 terraform/exercises/verify_workbook.py --run-drills
```

This executes the ten drills and the separate bootstrap capstone. CI additionally
runs the existing create/update/destroy driver. The retained summaries describe
implementation evidence; they do not award your personal question scores.

## Self-assessment

| Score / state | Meaning |
| --- | --- |
| `null` | Question not assessed |
| 0 | Needed the explanation |
| 1 | Main idea correct, but needed a hint or missed a condition |
| 2 | Predicted and explained independently |
| `not_run` / `observed` / `reproduced` | Separate mini-challenge and capstone practice status |

Each station has five questions, worth at most ten points; total **100 points**.
Quick-recall prompts are extra practice. Start a private draft with your actual
practice date:

```bash
python3 scripts/record_learning_session.py prepare \
  --project terraform --id terraform-first-pass --date YYYY-MM-DD
```

Replace the date, fill only assessed answers and follow the
[recording guide](../../docs/progress/automation.md#terraform-example).
Stable question IDs `TF-*` and topic key `terraform` are independent of folder
numbers. Existing Linux/Docker/Actions/Kubernetes assessments remain separate.

## Installation evidence boundary

The CLI guide explains obtaining Terraform. The Nginx use case renders and stores
a cloud-init installation recipe in local Terraform state. It does **not** create
a VM or install Nginx on your machine. Its VM integration steps and guest checks
show how to establish actual installation evidence on an owned cloud VM later.
Configuration management with [Ansible](../../ansible/README.md)
complements this first-boot approach for ongoing changes.
