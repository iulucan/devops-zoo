# Project index

Stable topic names identify folders; the table records the suggested learning order.
For every tracked source file, use the [file index](docs/structure/file-index.md).
[Pipeline and learning path](DEVOPS_CICD_PIPELINE.md) · [Repository map](docs/structure/README.md) · [Cheat sheets](CHEATSHEET.md) · [Evidence](docs/lab-evidence.md)

| Step | Project | Summary | Verification scope |
| --- | --- | --- | --- |
| 01 | [Linux foundations and DevOps operations](linux/README.md) | Ubuntu/Debian commands, then release automation, health/recovery and diagnostics. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 02 | [Docker foundations](docker/README.md) | Docker foundations, CLI/Compose labs and Go multi-stage builds. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 03 | [GitHub and GitHub Actions](github-actions/README.md) | Git/PR collaboration, events, artifacts, reuse, outputs, security and failure diagnosis. | Go matrix, package, reusable verifier and returned SHA checked in CI |
| 04 | [Terraform fundamentals](terraform/README.md) | Built-in terraform_data resources, local state, saved plans, update and destroy. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 05 | [Ansible configuration management](ansible/README.md) | Local inventory, role/template/handler, idempotence, check mode and drift repair. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 06 | [Kubernetes fundamentals](kubernetes/README.md) | Object/selector references and a separate probes, scaling and self-healing operations lab. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 07 | [Helm charts](helm/README.md) | Values, schema, environments, ConfigMaps/Secrets, install, upgrade and rollback. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 08 | [Jenkins controller and agent](jenkins/README.md) | Authenticated controller, separate agent, Declarative pipeline, reports and recovery. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 09 | [Argo CD and Argo Workflows](argo/README.md) | GitOps reconciliation, app-of-apps, public Git/recovery, DAGs, retries and task RBAC. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 10 | [Prometheus and Grafana](monitoring/README.md) | Scrape metrics, query PromQL, provision dashboards and observe alert failure/recovery. | Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md |
| 11 | [DevOps hands-on scratchpad](devops-hands-on/README.md) | Exploratory practice notes on topics that come up, one folder per topic. | Scaffold only; notes are not verified labs |
| 12 | [Kubernetes certifications](k8s-certifications/README.md) | Pointer to the k8s-yaml-zoo certification practice repository. | Pointer only; no exam completion claims |

## Suggested starting routes

- Start with Linux, VM/networking vocabulary and the Git/GitHub introduction; see the pipeline guide for the bridge.
- Follow the ordered table for Docker, CI, infrastructure/configuration, Kubernetes/Helm, Jenkins, Argo and observation.
- Explore Go and multi-stage builds inside the Docker labs after the foundations.
- CI and Kubernetes labs reuse the supplied Go application from docker/labs/multi-stage-builds.

Runtime CI evidence applies to its named lab, not every reference manifest in a project.
Learner repetition is tracked separately in the [learning plan](docs/learning-plan.md).

## linux · Linux foundations and DevOps operations

Ubuntu/Debian commands, then release automation, health/recovery and diagnostics.

- Folder: [linux](linux/README.md)
- Prerequisites: Bash/Python; Linux containers for the fundamentals exercise.
- Practice: [devops/README.md](linux/devops/README.md)
- Questions and answers: [practice workbook](linux/exercises/README.md).
- Quick access: [reference](linux/reference/commands.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [linux-fundamentals.yml](github-actions/workflow-examples/linux-fundamentals.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## docker · Docker foundations

Docker foundations, CLI/Compose labs and Go multi-stage builds.

- Folder: [docker](docker/README.md)
- Prerequisites: Docker Engine + Compose; Python for local checks.
- Practice: [labs/README.md](docker/labs/README.md)
- Questions and answers: [practice workbook](docker/exercises/README.md).
- Quick access: [reference](docker/reference/commands.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [docker-foundations.yml](github-actions/workflow-examples/docker-foundations.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## github-actions · GitHub and GitHub Actions

Git/PR collaboration, events, artifacts, reuse, outputs, security and failure diagnosis.

- Folder: [github-actions](github-actions/README.md)
- Prerequisites: Git; GitHub CLI optional; Go/curl for local artifact exercises.
- Practice: [docs/actions-lab.md](github-actions/docs/actions-lab.md)
- Questions and answers: [practice workbook](github-actions/exercises/README.md).
- Quick access: [reference](github-actions/docs/commands.md).
- Verification: Go matrix, package, reusable verifier and returned SHA checked in CI.
- Workflow: [cicd-learning.yml](.github/workflows/cicd-learning.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## terraform · Terraform fundamentals

Built-in terraform_data resources, local state, saved plans, update and destroy.

- Folder: [terraform](terraform/README.md)
- Prerequisites: Terraform; Bash; Python; no cloud account required.
- Practice: [README.md](terraform/README.md)
- Questions and answers: [practice workbook](terraform/exercises/README.md).
- Quick access: [reference](terraform/../docs/quick-reference/terraform.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [terraform.yml](github-actions/workflow-examples/terraform.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## ansible · Ansible configuration management

Local inventory, role/template/handler, idempotence, check mode and drift repair.

- Folder: [ansible](ansible/README.md)
- Prerequisites: Python virtual environment; locked dependencies; no remote host required.
- Practice: [README.md](ansible/README.md)
- Questions and answers: [practice workbook](ansible/exercises/README.md).
- Quick access: [reference](ansible/../docs/quick-reference/ansible.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [ansible.yml](github-actions/workflow-examples/ansible.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## kubernetes · Kubernetes fundamentals

Object/selector references and a separate probes, scaling and self-healing operations lab.

- Folder: [kubernetes](kubernetes/README.md)
- Prerequisites: kubectl; a disposable cluster for manual exercises.
- Practice: [operations/README.md](kubernetes/operations/README.md)
- Questions and answers: [practice workbook](kubernetes/exercises/README.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [kubernetes-runtime.yml](github-actions/workflow-examples/kubernetes-runtime.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## helm · Helm charts

Values, schema, environments, ConfigMaps/Secrets, install, upgrade and rollback.

- Folder: [helm](helm/README.md)
- Prerequisites: Helm; Python/PyYAML; disposable Kubernetes for runtime.
- Practice: [docs/release-lifecycle.md](helm/docs/release-lifecycle.md)
- Questions and answers: [practice workbook](helm/exercises/README.md).
- Quick access: [reference](helm/docs/values-reference.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [helm-runtime.yml](github-actions/workflow-examples/helm-runtime.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## jenkins · Jenkins controller and agent

Authenticated controller, separate agent, Declarative pipeline, reports and recovery.

- Folder: [jenkins](jenkins/README.md)
- Prerequisites: Docker Engine + Compose; Python; disposable sample credentials.
- Practice: [README.md](jenkins/README.md)
- Questions and answers: [practice workbook](jenkins/exercises/README.md).
- Quick access: [reference](jenkins/../docs/quick-reference/jenkins.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [jenkins.yml](github-actions/workflow-examples/jenkins.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## argo · Argo CD and Argo Workflows

GitOps reconciliation, app-of-apps, public Git/recovery, DAGs, retries and task RBAC.

- Folder: [argo](argo/README.md)
- Prerequisites: Kubernetes concepts; Helm/Python for static checks; isolated CI for live labs.
- Practice: [argocd/runtime/README.md](argo/argocd/runtime/README.md)
- Questions and answers: [practice workbook](argo/exercises/README.md).
- Quick access: [reference](argo/docs/commands.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [argocd-live.yml](github-actions/workflow-examples/argocd-live.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## monitoring · Prometheus and Grafana

Scrape metrics, query PromQL, provision dashboards and observe alert failure/recovery.

- Folder: [monitoring](monitoring/README.md)
- Prerequisites: Docker Engine + Compose; curl; Python.
- Practice: [docs/promql-workbook.md](monitoring/docs/promql-workbook.md)
- Questions and answers: [practice workbook](monitoring/exercises/README.md).
- Quick access: [reference](monitoring/../docs/quick-reference/monitoring.md).
- Verification: Runtime recipe provided; not enabled in public CI. See docs/lab-evidence.md.
- Workflow: [monitoring.yml](github-actions/workflow-examples/monitoring.yml).
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## devops-hands-on · DevOps hands-on scratchpad

Exploratory practice notes on topics that come up, one folder per topic.

- Folder: [devops-hands-on](devops-hands-on/README.md)
- Prerequisites: Choose prerequisites per topic.
- Practice: [README.md](devops-hands-on/README.md)
- Verification: Scaffold only; notes are not verified labs.
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

## k8s-certifications · Kubernetes certifications

Pointer to the k8s-yaml-zoo certification practice repository.

- Folder: [k8s-certifications](k8s-certifications/README.md)
- Prerequisites: None; study happens in k8s-yaml-zoo.
- Practice: [README.md](k8s-certifications/README.md)
- Verification: Pointer only; no exam completion claims.
- Cleanup: follow the owning lab guide; remove only resources that exercise created.

Generated from [projects.json](docs/structure/projects.json).
After editing the catalogue, run `python3 scripts/repository_index.py --write`.
