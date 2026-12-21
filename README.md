# DevOps Zoo

<p align="center">
  <a href="docs/assets/devops-zoo-bw-doodle.gif" title="Open full-size animation"><img src="docs/assets/devops-zoo-bw-doodle.gif" alt="DevOps Zoo ship moving through commit, build, test, deploy and monitor stages" width="420" /></a>
  <a href="docs/assets/devops-zoo-bw-containers.gif" title="Open full-size animation"><img src="docs/assets/devops-zoo-bw-containers.gif" alt="DevOps Zoo ship carrying Docker, CI/CD, Vault, Ansible and Helm illustrations" width="420" /></a>
</p>

Hands-on DevOps learning with concise guides, reproducible labs and exercises.
Start with a topic's README, choose one lab and follow its verification and cleanup steps.

[Project catalogue](PROJECT_INDEX.md) · [Cheat sheets](CHEATSHEET.md) ·
[Pipeline guide](DEVOPS_CICD_PIPELINE.md) · [Learning progress](docs/progress/README.md)

## Learning path

Folder names stay stable. This table gives a suggested order, not a requirement
to start every service or complete every lab at once.

<!-- learning-order:start -->

| Step | Topic | What you will find |
| --- | --- | --- | --- |
| 01 | [Linux foundations and DevOps operations](linux/README.md) | Ubuntu/Debian commands, then release automation, health/recovery and diagnostics. |
| 02 | [Docker foundations](docker/README.md) | Docker foundations, CLI/Compose labs and Go multi-stage builds. |
| 03 | [GitHub and GitHub Actions](github-actions/README.md) | Git/PR collaboration, events, artifacts, reuse, outputs, security and failure diagnosis. |
| 04 | [Terraform fundamentals](terraform/README.md) | Built-in terraform_data resources, local state, saved plans, update and destroy. |
| 05 | [Ansible configuration management](ansible/README.md) | Local inventory, role/template/handler, idempotence, check mode and drift repair. |
| 06 | [Kubernetes fundamentals](kubernetes/README.md) | Object/selector references and a separate probes, scaling and self-healing operations lab. |
| 07 | [Helm charts](helm/README.md) | Values, schema, environments, ConfigMaps/Secrets, install, upgrade and rollback. |
| 08 | [Jenkins controller and agent](jenkins/README.md) | Authenticated controller, separate agent, Declarative pipeline, reports and recovery. |
| 09 | [Argo CD and Argo Workflows](argo/README.md) | GitOps reconciliation, app-of-apps, public Git/recovery, DAGs, retries and task RBAC. |
| 10 | [Prometheus and Grafana](monitoring/README.md) | Scrape metrics, query PromQL, provision dashboards and observe alert failure/recovery. |
| 11 | [Kubernetes freestyle practice](k8s/README.md) | A separate space for future experiments and study notes. |
| 12 | [Kubernetes certification preparation](k8s-certifications/README.md) | CKA, CKAD and CKS study scaffolds for later development. |

<!-- learning-order:end -->

## Practice spaces

- [Docker multi-stage builds](docker/labs/multi-stage-builds/README.md): Go service, Dockerfiles and runtime checks.
- [Kubernetes](kubernetes/README.md): structured guides and verified labs.
- [k8s](k8s/README.md): a separate freestyle practice space.
- [Kubernetes certifications](k8s-certifications/README.md): CKA, CKAD and CKS study scaffolds.
- [k8s-yaml-zoo](https://github.com/iulucan/k8s-yaml-zoo): dedicated certification and practice companion.

## Repository map

```text
devops-zoo/
├── .github/workflows/
├── scripts/
├── docs/{assets,quick-reference,progress}/
├── linux/
├── docker/labs/multi-stage-builds/
├── github-actions/
├── terraform/
├── ansible/
├── kubernetes/
├── helm/
├── jenkins/
├── argo/
├── monitoring/
├── k8s/
└── k8s-certifications/{CKA,CKAD,CKS}/
```

[Every tracked file](docs/structure/file-index.md) · [Folder conventions](docs/structure/README.md) ·
[Verification scope](docs/lab-evidence.md)

Repository content is in English. Personal assessments, implemented lab checks
and deployed-system evidence are separate; [progress charts](docs/progress/README.md)
only change when an actual assessment is recorded.

Runtime workflow recipes are preserved as [review-before-enabling examples](github-actions/workflow-examples/README.md).

Read [CONTRIBUTING.md](CONTRIBUTING.md) for the change workflow and
[SECURITY.md](SECURITY.md) for content/privacy reporting and publication checks.
