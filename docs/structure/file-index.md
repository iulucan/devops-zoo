# Complete tracked-file index

Every versioned file is listed below, including CI, topic guides and shared assets.
Local `.git/`, `.lab-output/`, ignored caches and credentials are excluded.
Total tracked files: **402**.

[Project catalogue](../../PROJECT_INDEX.md) · [Structure conventions](README.md) · [Verification scope](../lab-evidence.md)

## .github

| File | Purpose |
| --- | --- |
| [PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) | Markdown documentation |
| [workflows/ci.yml](../../.github/workflows/ci.yml) | CI workflow: CI |
| [workflows/cicd-learning.yml](../../.github/workflows/cicd-learning.yml) | CI workflow: CI/CD learning lab |
| [workflows/learning-progress.yml](../../.github/workflows/learning-progress.yml) | CI workflow: Personal learning progress |
| [workflows/repository-structure.yml](../../.github/workflows/repository-structure.yml) | CI workflow: Repository structure and indexes |
| [workflows/reusable-artifact-verify.yml](../../.github/workflows/reusable-artifact-verify.yml) | CI workflow: Reusable downloaded-artifact verifier |

## Root files

| File | Purpose |
| --- | --- |
| [.gitignore](../../.gitignore) | Ignored generated state, caches and local evidence |
| [.gitleaks.toml](../../.gitleaks.toml) | Project configuration, fixture or supporting source |
| [CHEATSHEET.md](../../CHEATSHEET.md) | DevOps Cheat Sheet |
| [CONTRIBUTING.md](../../CONTRIBUTING.md) | Contributing to DevOps Zoo |
| [DEVOPS_CICD_PIPELINE.md](../../DEVOPS_CICD_PIPELINE.md) | Our DevOps CI/CD pipeline and learning path |
| [PROJECT_INDEX.md](../../PROJECT_INDEX.md) | Generated project catalogue and learning entry points |
| [README.md](../../README.md) | DevOps Zoo |
| [SECURITY.md](../../SECURITY.md) | Security and public-content policy |

## ansible

| File | Purpose |
| --- | --- |
| [README.md](../../ansible/README.md) | Ansible: local configuration lifecycle |
| [ansible.cfg](../../ansible/ansible.cfg) | Project configuration, fixture or supporting source |
| [callback_plugins/lab_evidence.py](../../ansible/callback_plugins/lab_evidence.py) | Collect task outcomes without recording variables, results or module arguments. |
| [cleanup.yml](../../ansible/cleanup.yml) | Ansible inventory, playbook, role or handler configuration |
| [exercises/README.md](../../ansible/exercises/README.md) | Ansible · basic questions and answers |
| [inventory.yml](../../ansible/inventory.yml) | Ansible inventory, playbook, role or handler configuration |
| [requirements.in](../../ansible/requirements.in) | Python dependency requirements or lock |
| [requirements.txt](../../ansible/requirements.txt) | Python dependency requirements or lock |
| [roles/service_config/defaults/main.yml](../../ansible/roles/service_config/defaults/main.yml) | Ansible inventory, playbook, role or handler configuration |
| [roles/service_config/handlers/main.yml](../../ansible/roles/service_config/handlers/main.yml) | Ansible inventory, playbook, role or handler configuration |
| [roles/service_config/tasks/cleanup.yml](../../ansible/roles/service_config/tasks/cleanup.yml) | Ansible inventory, playbook, role or handler configuration |
| [roles/service_config/tasks/main.yml](../../ansible/roles/service_config/tasks/main.yml) | Ansible inventory, playbook, role or handler configuration |
| [roles/service_config/tasks/validate.yml](../../ansible/roles/service_config/tasks/validate.yml) | Ansible inventory, playbook, role or handler configuration |
| [roles/service_config/templates/service.conf.j2](../../ansible/roles/service_config/templates/service.conf.j2) | Ansible-rendered application configuration template |
| [site.yml](../../ansible/site.yml) | Ansible inventory, playbook, role or handler configuration |
| [verify_lifecycle.py](../../ansible/verify_lifecycle.py) | Run the real local Ansible lifecycle and retain nonsecret outcome evidence. |

## argo

| File | Purpose |
| --- | --- |
| [README.md](../../argo/README.md) | Argo CD and Argo Workflows |
| [argocd/README.md](../../argo/argocd/README.md) | Argo CD: GitOps from desired state to live resources |
| [argocd/examples/bootstrap-project.yaml](../../argo/argocd/examples/bootstrap-project.yaml) | Kubernetes resource: AppProject |
| [argocd/examples/children/hello.yaml](../../argo/argocd/examples/children/hello.yaml) | Kubernetes resource: Application |
| [argocd/examples/parent.yaml](../../argo/argocd/examples/parent.yaml) | Kubernetes resource: Application |
| [argocd/examples/project.yaml](../../argo/argocd/examples/project.yaml) | Kubernetes resource: AppProject |
| [argocd/examples/values-lab.yaml](../../argo/argocd/examples/values-lab.yaml) | YAML configuration or environment values |
| [argocd/lab-runbook.md](../../argo/argocd/lab-runbook.md) | Argo CD lab runbook |
| [argocd/runtime/README.md](../../argo/argocd/runtime/README.md) | Argo CD Core runtime lab |
| [argocd/runtime/bootstrap-chart/Chart.yaml](../../argo/argocd/runtime/bootstrap-chart/Chart.yaml) | YAML configuration or environment values |
| [argocd/runtime/bootstrap-chart/templates/child.yaml](../../argo/argocd/runtime/bootstrap-chart/templates/child.yaml) | Kubernetes resource: Application |
| [argocd/runtime/bootstrap-chart/values.schema.json](../../argo/argocd/runtime/bootstrap-chart/values.schema.json) | JSON Schema for configuration validation |
| [argocd/runtime/bootstrap-chart/values.yaml](../../argo/argocd/runtime/bootstrap-chart/values.yaml) | YAML configuration or environment values |
| [argocd/runtime/core-lock.json](../../argo/argocd/runtime/core-lock.json) | Structured configuration, source revisions or toolchain lock |
| [argocd/runtime/desired/configmap.yaml](../../argo/argocd/runtime/desired/configmap.yaml) | Kubernetes resource: ConfigMap |
| [argocd/runtime/desired/deployment.yaml](../../argo/argocd/runtime/desired/deployment.yaml) | Kubernetes resource: Deployment |
| [argocd/runtime/desired/service.yaml](../../argo/argocd/runtime/desired/service.yaml) | Kubernetes resource: Service |
| [argocd/runtime/fault-and-recovery.md](../../argo/argocd/runtime/fault-and-recovery.md) | Controlled Git fault and recovery |
| [argocd/runtime/parent.yaml](../../argo/argocd/runtime/parent.yaml) | Kubernetes resource: Application |
| [argocd/runtime/public-git-and-core.md](../../argo/argocd/runtime/public-git-and-core.md) | Core, public Git and credential boundaries |
| [argocd/runtime/revisions.json](../../argo/argocd/runtime/revisions.json) | Structured configuration, source revisions or toolchain lock |
| [argocd/runtime/support.py](../../argo/argocd/runtime/support.py) | Owned-cluster helpers for public, credential-free Git reconciliation. |
| [argocd/runtime/test_source_contracts.py](../../argo/argocd/runtime/test_source_contracts.py) | Git history and Helm schema checks that require no cluster or credentials. |
| [argocd/runtime/troubleshooting.md](../../argo/argocd/runtime/troubleshooting.md) | Troubleshooting the GitOps lab |
| [argocd/runtime/verify_live.py](../../argo/argocd/runtime/verify_live.py) | Public-Git reconciliation, drift, denial and Git-revert recovery. |
| [argocd/security.md](../../argo/argocd/security.md) | Argo CD security and ownership |
| [argocd/sync-and-recovery.md](../../argo/argocd/sync-and-recovery.md) | Sync, health, drift, pruning and recovery |
| [docs/commands.md](../../argo/docs/commands.md) | Argo cheat sheet and troubleshooting |
| [docs/comparison.md](../../argo/docs/comparison.md) | GitHub Actions vs Argo CD vs Argo Workflows |
| [exercises/README.md](../../argo/exercises/README.md) | Argo CD and Argo Workflows · basic questions and answers |
| [lab/README.md](../../argo/lab/README.md) | Disposable Argo CI lab |
| [lab/requirements.txt](../../argo/lab/requirements.txt) | Python dependency requirements or lock |
| [lab/run_lab.py](../../argo/lab/run_lab.py) | Disposable Linux/amd64 CI lab. Never reads or switches the user's kubeconfig. |
| [lab/toolchain.json](../../argo/lab/toolchain.json) | Structured configuration, source revisions or toolchain lock |
| [lab/validate_examples.py](../../argo/lab/validate_examples.py) | Validate the teaching policy and Helm profile; not Argo CD reconciliation. |
| [workflows/README.md](../../argo/workflows/README.md) | Argo Workflows: container tasks with explicit data flow |
| [workflows/examples/dag-run.yaml](../../argo/workflows/examples/dag-run.yaml) | Kubernetes resource: Workflow |
| [workflows/examples/dag-template.yaml](../../argo/workflows/examples/dag-template.yaml) | Kubernetes resource: WorkflowTemplate |
| [workflows/examples/failure-gate.yaml](../../argo/workflows/examples/failure-gate.yaml) | Kubernetes resource: Workflow |
| [workflows/examples/rbac.yaml](../../argo/workflows/examples/rbac.yaml) | Kubernetes resource: ServiceAccount, Role, RoleBinding |
| [workflows/examples/retry-demo.yaml](../../argo/workflows/examples/retry-demo.yaml) | Kubernetes resource: Workflow |
| [workflows/retries-and-operations.md](../../argo/workflows/retries-and-operations.md) | Retries, failed dependencies and operational control |
| [workflows/security-and-artifacts.md](../../argo/workflows/security-and-artifacts.md) | Workflows security, artifacts and platform boundaries |

## devops-hands-on

| File | Purpose |
| --- | --- |
| [README.md](../../devops-hands-on/README.md) | DevOps hands-on |

## docker

| File | Purpose |
| --- | --- |
| [README.md](../../docker/README.md) | Docker foundations |
| [concepts/architecture.md](../../docker/concepts/architecture.md) | Architecture and vocabulary |
| [concepts/images-and-builds.md](../../docker/concepts/images-and-builds.md) | Images, Dockerfiles and builds |
| [concepts/networking-and-storage.md](../../docker/concepts/networking-and-storage.md) | Networking and storage |
| [concepts/registries-and-hub.md](../../docker/concepts/registries-and-hub.md) | Docker Hub and registries |
| [exercises/01-architecture.md](../../docker/exercises/01-architecture.md) | 01 · Architecture and vocabulary |
| [exercises/02-lifecycle.md](../../docker/exercises/02-lifecycle.md) | 02 · Container lifecycle |
| [exercises/03-images-and-cache.md](../../docker/exercises/03-images-and-cache.md) | 03 · Images, identity and cache |
| [exercises/04-dockerfiles.md](../../docker/exercises/04-dockerfiles.md) | 04 · Dockerfile reasoning |
| [exercises/05-networking.md](../../docker/exercises/05-networking.md) | 05 · Ports and Docker DNS |
| [exercises/06-storage.md](../../docker/exercises/06-storage.md) | 06 · Writable layers, volumes and mounts |
| [exercises/07-compose.md](../../docker/exercises/07-compose.md) | 07 · Compose services and readiness |
| [exercises/08-registries.md](../../docker/exercises/08-registries.md) | 08 · Registries, tags and distribution |
| [exercises/09-security.md](../../docker/exercises/09-security.md) | 09 · Runtime restrictions and secrets |
| [exercises/10-troubleshooting.md](../../docker/exercises/10-troubleshooting.md) | 10 · Diagnosis and compatibility |
| [exercises/README.md](../../docker/exercises/README.md) | Docker practice studio |
| [exercises/assets/practice-studio.svg](../../docker/exercises/assets/practice-studio.svg) | Repo-native SVG learning illustration |
| [exercises/capstone.md](../../docker/exercises/capstone.md) | Capstone · healthy inside, broken outside |
| [exercises/extra-basics.md](../../docker/exercises/extra-basics.md) | Docker · extra basic questions and answers |
| [exercises/progress-template.md](../../docker/exercises/progress-template.md) | Docker practice · personal progress sheet |
| [exercises/quick-check.md](../../docker/exercises/quick-check.md) | Quick round · ten scenarios |
| [labs/README.md](../../docker/labs/README.md) | CLI and Compose hands-on |
| [labs/compose.yaml](../../docker/labs/compose.yaml) | Compose service, network and storage definition |
| [labs/fixtures/message.txt](../../docker/labs/fixtures/message.txt) | Project configuration, fixture or supporting source |
| [labs/multi-stage-builds/.dockerignore](../../docker/labs/multi-stage-builds/.dockerignore) | Container build-context exclusions |
| [labs/multi-stage-builds/Dockerfile](../../docker/labs/multi-stage-builds/Dockerfile) | Container build recipe |
| [labs/multi-stage-builds/Dockerfile.single](../../docker/labs/multi-stage-builds/Dockerfile.single) | Container build recipe |
| [labs/multi-stage-builds/README.md](../../docker/labs/multi-stage-builds/README.md) | Multi-stage Docker build practice |
| [labs/multi-stage-builds/basics/.dockerignore](../../docker/labs/multi-stage-builds/basics/.dockerignore) | Container build-context exclusions |
| [labs/multi-stage-builds/basics/Dockerfile](../../docker/labs/multi-stage-builds/basics/Dockerfile) | Container build recipe |
| [labs/multi-stage-builds/basics/index.html](../../docker/labs/multi-stage-builds/basics/index.html) | Project configuration, fixture or supporting source |
| [labs/multi-stage-builds/basics/test_runtime.sh](../../docker/labs/multi-stage-builds/basics/test_runtime.sh) | Shell lab runner or owned-resource helper |
| [labs/multi-stage-builds/docs/dockerfile-basics.md](../../docker/labs/multi-stage-builds/docs/dockerfile-basics.md) | Dockerfile basics and image structure |
| [labs/multi-stage-builds/docs/tested-runtime.md](../../docker/labs/multi-stage-builds/docs/tested-runtime.md) | Tested multi-stage builds and container runtime |
| [labs/multi-stage-builds/go.mod](../../docker/labs/multi-stage-builds/go.mod) | Go module and toolchain declaration |
| [labs/multi-stage-builds/main.go](../../docker/labs/multi-stage-builds/main.go) | Go HTTP service implementation |
| [labs/multi-stage-builds/main_test.go](../../docker/labs/multi-stage-builds/main_test.go) | Go HTTP service tests |
| [labs/multi-stage-builds/test_runtime.sh](../../docker/labs/multi-stage-builds/test_runtime.sh) | Build and exercise only disposable containers created by this script. |
| [labs/verify_runtime.py](../../docker/labs/verify_runtime.py) | Real Docker CLI and Compose checks; only this run's resources are removed. |
| [labs/web/.dockerignore](../../docker/labs/web/.dockerignore) | Container build-context exclusions |
| [labs/web/Dockerfile](../../docker/labs/web/Dockerfile) | Container build recipe |
| [labs/web/app.py](../../docker/labs/web/app.py) | Small dependency-free HTTP fixture, not a production application server. |
| [labs/web/test_app.py](../../docker/labs/web/test_app.py) | Check real HTTP behavior and persistence reads without requiring Docker. |
| [reference/commands.md](../../docker/reference/commands.md) | Command cheat sheet and troubleshooting |
| [reference/current-status.md](../../docker/reference/current-status.md) | Current status and older tutorials |
| [reference/daemon-operations.md](../../docker/reference/daemon-operations.md) | Docker daemon and Desktop operations |
| [reference/security.md](../../docker/reference/security.md) | Security and practical habits |

## docs

| File | Purpose |
| --- | --- |
| [README.md](../../docs/README.md) | Documentation |
| [assets/README.md](../../docs/assets/README.md) | Pipeline animation |
| [assets/devops-cicd-pipeline.gif](../../docs/assets/devops-cicd-pipeline.gif) | Animated learning illustration; binary asset |
| [assets/devops-cicd-pipeline.svg](../../docs/assets/devops-cicd-pipeline.svg) | Repo-native SVG learning illustration |
| [assets/devops-infinity-loop.gif](../../docs/assets/devops-infinity-loop.gif) | Animated learning illustration; binary asset |
| [assets/devops-zoo-bw-containers.gif](../../docs/assets/devops-zoo-bw-containers.gif) | Animated learning illustration; binary asset |
| [assets/devops-zoo-bw-doodle.gif](../../docs/assets/devops-zoo-bw-doodle.gif) | Animated learning illustration; binary asset |
| [assets/h2o-devops-workflow.gif](../../docs/assets/h2o-devops-workflow.gif) | Animated learning illustration; binary asset |
| [assets/k8s-zoo-sea.gif](../../docs/assets/k8s-zoo-sea.gif) | Animated learning illustration; binary asset |
| [glossary.md](../../docs/glossary.md) | Glossary |
| [helm-basics.md](../../docs/helm-basics.md) | Helm Basics |
| [lab-evidence.md](../../docs/lab-evidence.md) | Verification boundaries |
| [learning-plan.md](../../docs/learning-plan.md) | Hands-on learning plan |
| [progress/README.md](../../docs/progress/README.md) | My Learning Progress |
| [progress/assets/github-actions-history.svg](../../docs/progress/assets/github-actions-history.svg) | Repo-native SVG learning illustration |
| [progress/assets/github-actions-overview.svg](../../docs/progress/assets/github-actions-overview.svg) | Repo-native SVG learning illustration |
| [progress/assets/github-actions-topics.svg](../../docs/progress/assets/github-actions-topics.svg) | Repo-native SVG learning illustration |
| [progress/assets/history.svg](../../docs/progress/assets/history.svg) | Repo-native SVG learning illustration |
| [progress/assets/kubernetes-history.svg](../../docs/progress/assets/kubernetes-history.svg) | Repo-native SVG learning illustration |
| [progress/assets/kubernetes-overview.svg](../../docs/progress/assets/kubernetes-overview.svg) | Repo-native SVG learning illustration |
| [progress/assets/kubernetes-topics.svg](../../docs/progress/assets/kubernetes-topics.svg) | Repo-native SVG learning illustration |
| [progress/assets/linux-history.svg](../../docs/progress/assets/linux-history.svg) | Repo-native SVG learning illustration |
| [progress/assets/linux-overview.svg](../../docs/progress/assets/linux-overview.svg) | Repo-native SVG learning illustration |
| [progress/assets/linux-topics.svg](../../docs/progress/assets/linux-topics.svg) | Repo-native SVG learning illustration |
| [progress/assets/overview.svg](../../docs/progress/assets/overview.svg) | Repo-native SVG learning illustration |
| [progress/assets/terraform-history.svg](../../docs/progress/assets/terraform-history.svg) | Repo-native SVG learning illustration |
| [progress/assets/terraform-overview.svg](../../docs/progress/assets/terraform-overview.svg) | Repo-native SVG learning illustration |
| [progress/assets/terraform-topics.svg](../../docs/progress/assets/terraform-topics.svg) | Repo-native SVG learning illustration |
| [progress/assets/topics.svg](../../docs/progress/assets/topics.svg) | Repo-native SVG learning illustration |
| [progress/automation.md](../../docs/progress/automation.md) | Updating and verifying your dashboard |
| [progress/docker.md](../../docs/progress/docker.md) | Docker · My Learning Progress |
| [progress/github-actions.md](../../docs/progress/github-actions.md) | GitHub + Actions · My Learning Progress |
| [progress/kubernetes.md](../../docs/progress/kubernetes.md) | Kubernetes · My Learning Progress |
| [progress/linux.md](../../docs/progress/linux.md) | Linux · My Learning Progress |
| [progress/recording.md](../../docs/progress/recording.md) | Recording a personal learning snapshot |
| [progress/sessions.json](../../docs/progress/sessions.json) | Structured configuration, source revisions or toolchain lock |
| [progress/templates/docker-session.json](../../docs/progress/templates/docker-session.json) | Structured configuration, source revisions or toolchain lock |
| [progress/templates/github-actions-session.json](../../docs/progress/templates/github-actions-session.json) | Structured configuration, source revisions or toolchain lock |
| [progress/templates/kubernetes-session.json](../../docs/progress/templates/kubernetes-session.json) | Structured configuration, source revisions or toolchain lock |
| [progress/templates/linux-session.json](../../docs/progress/templates/linux-session.json) | Structured configuration, source revisions or toolchain lock |
| [progress/templates/terraform-session.json](../../docs/progress/templates/terraform-session.json) | Structured configuration, source revisions or toolchain lock |
| [progress/terraform.md](../../docs/progress/terraform.md) | Terraform · My Learning Progress |
| [quick-reference/README.md](../../docs/quick-reference/README.md) | Quick-reference index |
| [quick-reference/ansible.md](../../docs/quick-reference/ansible.md) | Ansible quick reference |
| [quick-reference/argo-cd.md](../../docs/quick-reference/argo-cd.md) | Argo CD — quick reference |
| [quick-reference/argo-workflows.md](../../docs/quick-reference/argo-workflows.md) | Argo Workflows — quick reference |
| [quick-reference/centreon.md](../../docs/quick-reference/centreon.md) | Centreon — quick reference |
| [quick-reference/go.md](../../docs/quick-reference/go.md) | Go for DevOps — quick reference |
| [quick-reference/grafana-dashboards.md](../../docs/quick-reference/grafana-dashboards.md) | Grafana dashboards — find, import, and adapt |
| [quick-reference/jenkins.md](../../docs/quick-reference/jenkins.md) | Jenkins — quick reference |
| [quick-reference/monitoring.md](../../docs/quick-reference/monitoring.md) | Prometheus + Grafana — quick reference |
| [quick-reference/promql.md](../../docs/quick-reference/promql.md) | PromQL — practical query reference |
| [quick-reference/terraform.md](../../docs/quick-reference/terraform.md) | Terraform — quick reference |
| [resources.md](../../docs/resources.md) | Resources |
| [security/ip-policy.json](../../docs/security/ip-policy.json) | Structured configuration, source revisions or toolchain lock |
| [structure/README.md](../../docs/structure/README.md) | Repository structure |
| [structure/file-index.md](../../docs/structure/file-index.md) | Generated complete tracked-file catalogue |
| [structure/projects.json](../../docs/structure/projects.json) | Canonical project metadata used by the index builder |

## github-actions

| File | Purpose |
| --- | --- |
| [README.md](../../github-actions/README.md) | GitHub and GitHub Actions |
| [docs/actions-lab.md](../../github-actions/docs/actions-lab.md) | Hands-on: test, package, and verify an artifact |
| [docs/commands.md](../../github-actions/docs/commands.md) | GitHub and Actions cheat sheet |
| [docs/concepts.md](../../github-actions/docs/concepts.md) | CI/CD concepts you can point to in this repo |
| [docs/failed-job-evidence.md](../../github-actions/docs/failed-job-evidence.md) | A failed matrix and skipped dependencies |
| [docs/failure-diagnosis.md](../../github-actions/docs/failure-diagnosis.md) | Diagnose a test failure and prove recovery |
| [docs/git-and-repository-basics.md](../../github-actions/docs/git-and-repository-basics.md) | Git and repository essentials for day-to-day DevOps |
| [docs/github-collaboration.md](../../github-actions/docs/github-collaboration.md) | GitHub collaboration for a DevOps repository |
| [docs/next-steps.md](../../github-actions/docs/next-steps.md) | Progression after GitHub Actions |
| [docs/pipeline-design.md](../../github-actions/docs/pipeline-design.md) | Efficient and dependable pipeline design |
| [docs/reusable-workflows.md](../../github-actions/docs/reusable-workflows.md) | Reusable workflows: an actual input/output contract |
| [docs/security-and-delivery.md](../../github-actions/docs/security-and-delivery.md) | Security and the delivery boundary |
| [docs/workflow-mechanics.md](../../github-actions/docs/workflow-mechanics.md) | Workflow mechanics: events → jobs → steps → outputs |
| [exercises/01-git-and-staging.md](../../github-actions/exercises/01-git-and-staging.md) | 01 · Git snapshots and staging |
| [exercises/02-branches-and-recovery.md](../../github-actions/exercises/02-branches-and-recovery.md) | 02 · Branches, merges and recovery |
| [exercises/03-pull-requests.md](../../github-actions/exercises/03-pull-requests.md) | 03 · Issues, PRs and review |
| [exercises/04-jobs-and-dependencies.md](../../github-actions/exercises/04-jobs-and-dependencies.md) | 04 · CI concepts and job dependencies |
| [exercises/05-events-and-contexts.md](../../github-actions/exercises/05-events-and-contexts.md) | 05 · Events, contexts and expressions |
| [exercises/06-matrix-and-design.md](../../github-actions/exercises/06-matrix-and-design.md) | 06 · Matrices, timeouts and concurrency |
| [exercises/07-outputs-and-reuse.md](../../github-actions/exercises/07-outputs-and-reuse.md) | 07 · Outputs and reusable workflows |
| [exercises/08-artifacts-and-cache.md](../../github-actions/exercises/08-artifacts-and-cache.md) | 08 · Artifacts, checksums and caches |
| [exercises/09-security.md](../../github-actions/exercises/09-security.md) | 09 · Permissions and untrusted inputs |
| [exercises/10-diagnosis-and-delivery.md](../../github-actions/exercises/10-diagnosis-and-delivery.md) | 10 · Failure diagnosis and delivery boundaries |
| [exercises/README.md](../../github-actions/exercises/README.md) | GitHub + Actions practice studio |
| [exercises/assets/practice-studio.svg](../../github-actions/exercises/assets/practice-studio.svg) | Repo-native SVG learning illustration |
| [exercises/capstone.md](../../github-actions/exercises/capstone.md) | Capstone · valid checksum, wrong source |
| [exercises/capstone.py](../../github-actions/exercises/capstone.py) | Prove separate artifact integrity/source gates in an owned temporary workspace. |
| [exercises/extra-basics.md](../../github-actions/exercises/extra-basics.md) | GitHub and GitHub Actions · extra basic questions and answers |
| [exercises/progress-template.md](../../github-actions/exercises/progress-template.md) | My GitHub + Actions practice worksheet |
| [exercises/quick-check.md](../../github-actions/exercises/quick-check.md) | GitHub + Actions · quick recall |
| [exercises/verify_workbook.py](../../github-actions/exercises/verify_workbook.py) | Validate workbook identities/syntax and optionally execute its bounded local drills. |
| [failure_recovery.sh](../../github-actions/failure_recovery.sh) | Exercise an assertion failure in a temporary module; tracked source stays intact. |
| [smoke.sh](../../github-actions/smoke.sh) | Run from the repository root with a binary built for the current OS/CPU. |
| [workflow-examples/README.md](../../github-actions/workflow-examples/README.md) | Runtime workflow recipes |
| [workflow-examples/ansible.yml](../../github-actions/workflow-examples/ansible.yml) | YAML configuration or environment values |
| [workflow-examples/argo-learning.yml](../../github-actions/workflow-examples/argo-learning.yml) | YAML configuration or environment values |
| [workflow-examples/argocd-live.yml](../../github-actions/workflow-examples/argocd-live.yml) | YAML configuration or environment values |
| [workflow-examples/docker-foundations.yml](../../github-actions/workflow-examples/docker-foundations.yml) | YAML configuration or environment values |
| [workflow-examples/helm-runtime.yml](../../github-actions/workflow-examples/helm-runtime.yml) | YAML configuration or environment values |
| [workflow-examples/jenkins.yml](../../github-actions/workflow-examples/jenkins.yml) | YAML configuration or environment values |
| [workflow-examples/kubernetes-runtime.yml](../../github-actions/workflow-examples/kubernetes-runtime.yml) | YAML configuration or environment values |
| [workflow-examples/linux-devops.yml](../../github-actions/workflow-examples/linux-devops.yml) | YAML configuration or environment values |
| [workflow-examples/linux-fundamentals.yml](../../github-actions/workflow-examples/linux-fundamentals.yml) | YAML configuration or environment values |
| [workflow-examples/monitoring.yml](../../github-actions/workflow-examples/monitoring.yml) | YAML configuration or environment values |
| [workflow-examples/terraform.yml](../../github-actions/workflow-examples/terraform.yml) | YAML configuration or environment values |

## helm

| File | Purpose |
| --- | --- |
| [README.md](../../helm/README.md) | Hello Helm chart |
| [docs/configuration-and-secrets.md](../../helm/docs/configuration-and-secrets.md) | ConfigMaps, Secret references, and rollout checksums |
| [docs/environment-values.md](../../helm/docs/environment-values.md) | Environment values and precedence |
| [docs/release-lifecycle.md](../../helm/docs/release-lifecycle.md) | Install, test, upgrade, and rollback |
| [docs/values-reference.md](../../helm/docs/values-reference.md) | hello-chart values reference |
| [environments/dev.yaml](../../helm/environments/dev.yaml) | YAML configuration or environment values |
| [environments/prod.yaml](../../helm/environments/prod.yaml) | YAML configuration or environment values |
| [environments/staging.yaml](../../helm/environments/staging.yaml) | YAML configuration or environment values |
| [exercises/README.md](../../helm/exercises/README.md) | Helm · basic questions and answers |
| [hello-chart/.helmignore](../../helm/hello-chart/.helmignore) | Helm packaging exclusions |
| [hello-chart/Chart.yaml](../../helm/hello-chart/Chart.yaml) | YAML configuration or environment values |
| [hello-chart/templates/NOTES.txt](../../helm/hello-chart/templates/NOTES.txt) | Project configuration, fixture or supporting source |
| [hello-chart/templates/_helpers.tpl](../../helm/hello-chart/templates/_helpers.tpl) | Helm naming and reusable template helpers |
| [hello-chart/templates/configmap.yaml](../../helm/hello-chart/templates/configmap.yaml) | Kubernetes resource: ConfigMap |
| [hello-chart/templates/deployment.yaml](../../helm/hello-chart/templates/deployment.yaml) | Kubernetes resource: Deployment |
| [hello-chart/templates/service.yaml](../../helm/hello-chart/templates/service.yaml) | Kubernetes resource: Service |
| [hello-chart/templates/tests/test-connection.yaml](../../helm/hello-chart/templates/tests/test-connection.yaml) | Kubernetes resource: Pod |
| [hello-chart/values.schema.json](../../helm/hello-chart/values.schema.json) | JSON Schema for configuration validation |
| [hello-chart/values.yaml](../../helm/hello-chart/values.yaml) | YAML configuration or environment values |
| [requirements-test.txt](../../helm/requirements-test.txt) | Python dependency requirements or lock |
| [scripts/test_release_lifecycle.sh](../../helm/scripts/test_release_lifecycle.sh) | Disposable kind lab. Run from any directory with an explicit context. |
| [tests/test_chart_hook.py](../../helm/tests/test_chart_hook.py) | Check that helm test requests the Service's configured port. |
| [tests/test_configuration.py](../../helm/tests/test_configuration.py) | Test conditional resources, Secret references, and configuration rollouts. |
| [tests/test_environment_values.py](../../helm/tests/test_environment_values.py) | Verify values precedence and the Kubernetes resources produced by each profile. |
| [tests/test_port_values.py](../../helm/tests/test_port_values.py) | Exercise port schema validation through Helm without a Kubernetes cluster. |

## jenkins

| File | Purpose |
| --- | --- |
| [.dockerignore](../../jenkins/.dockerignore) | Container build-context exclusions |
| [Dockerfile](../../jenkins/Dockerfile) | Container build recipe |
| [Jenkinsfile](../../jenkins/Jenkinsfile) | Declarative Jenkins build, test and evidence pipeline |
| [README.md](../../jenkins/README.md) | Jenkins: controller, agent, pipeline, and recovery |
| [app/app.py](../../jenkins/app/app.py) | Small dependency-free application packaged by the Jenkins learning pipeline. |
| [app/run_tests.py](../../jenkins/app/run_tests.py) | Run unittest and emit JUnit XML without adding Python dependencies. |
| [app/test_app.py](../../jenkins/app/test_app.py) | Python regression tests |
| [bootstrap.groovy](../../jenkins/bootstrap.groovy) | Jenkins controller bootstrap configuration |
| [compose.yaml](../../jenkins/compose.yaml) | Compose service, network and storage definition |
| [exercises/README.md](../../jenkins/exercises/README.md) | Jenkins · basic questions and answers |
| [plugins.txt](../../jenkins/plugins.txt) | Jenkins plugin versions |
| [start-agent.sh](../../jenkins/start-agent.sh) | Shell lab runner or owned-resource helper |
| [test_runtime.sh](../../jenkins/test_runtime.sh) | Shell lab runner or owned-resource helper |
| [verify_runtime.py](../../jenkins/verify_runtime.py) | Verify this lab through authenticated Jenkins APIs; never print credentials. |

## k8s-certifications

| File | Purpose |
| --- | --- |
| [README.md](../../k8s-certifications/README.md) | Kubernetes certifications |

## kubernetes

| File | Purpose |
| --- | --- |
| [README.md](../../kubernetes/README.md) | Kubernetes fundamentals practice |
| [deployments/deployment.yaml](../../kubernetes/deployments/deployment.yaml) | Kubernetes resource: Deployment |
| [exercises/01-architecture.md](../../kubernetes/exercises/01-architecture.md) | 01 · Architecture and API thinking |
| [exercises/02-pods.md](../../kubernetes/exercises/02-pods.md) | 02 · Pods and lifecycle |
| [exercises/03-controllers.md](../../kubernetes/exercises/03-controllers.md) | 03 · Deployments and reconciliation |
| [exercises/04-services.md](../../kubernetes/exercises/04-services.md) | 04 · Services, DNS and EndpointSlices |
| [exercises/05-namespaces.md](../../kubernetes/exercises/05-namespaces.md) | 05 · Namespaces, labels and scope |
| [exercises/06-configuration.md](../../kubernetes/exercises/06-configuration.md) | 06 · ConfigMaps, Secrets and environment |
| [exercises/07-storage.md](../../kubernetes/exercises/07-storage.md) | 07 · Volumes, PVCs and data lifetime |
| [exercises/08-health-and-resources.md](../../kubernetes/exercises/08-health-and-resources.md) | 08 · Probes, requests and limits |
| [exercises/09-security.md](../../kubernetes/exercises/09-security.md) | 09 · RBAC and workload security |
| [exercises/10-troubleshooting.md](../../kubernetes/exercises/10-troubleshooting.md) | 10 · Diagnosis and current APIs |
| [exercises/README.md](../../kubernetes/exercises/README.md) | Kubernetes practice studio |
| [exercises/assets/practice-studio.svg](../../kubernetes/exercises/assets/practice-studio.svg) | Repo-native SVG learning illustration |
| [exercises/capstone.md](../../kubernetes/exercises/capstone.md) | Capstone · healthy Pods, broken Service |
| [exercises/progress-template.md](../../kubernetes/exercises/progress-template.md) | Kubernetes practice · personal progress sheet |
| [exercises/quick-check.md](../../kubernetes/exercises/quick-check.md) | Kubernetes · quick recall |
| [exercises/verify_capstone.py](../../kubernetes/exercises/verify_capstone.py) | Verify Service selector/targetPort failure and recovery in one owned kind namespace. |
| [namespaces/dev-namespace.yaml](../../kubernetes/namespaces/dev-namespace.yaml) | Kubernetes resource: Namespace |
| [namespaces/staging-namespace.yaml](../../kubernetes/namespaces/staging-namespace.yaml) | Kubernetes resource: Namespace |
| [operations/README.md](../../kubernetes/operations/README.md) | Probes, scaling, self-healing, and namespaces |
| [operations/deployment.yaml](../../kubernetes/operations/deployment.yaml) | Kubernetes resource: Deployment |
| [operations/requirements-test.txt](../../kubernetes/operations/requirements-test.txt) | Python dependency requirements or lock |
| [operations/service.yaml](../../kubernetes/operations/service.yaml) | Kubernetes resource: Service |
| [operations/test_manifests.py](../../kubernetes/operations/test_manifests.py) | Check cross-resource contracts before running the operations lab. |
| [operations/test_runtime.sh](../../kubernetes/operations/test_runtime.sh) | Verify only disposable namespaces created in the explicitly selected kind cluster. |
| [pods/nginx-frontend.yaml](../../kubernetes/pods/nginx-frontend.yaml) | Kubernetes resource: Pod |
| [pods/nginx-myapp.yaml](../../kubernetes/pods/nginx-myapp.yaml) | Kubernetes resource: Pod |
| [pods/postgres-reference.yaml](../../kubernetes/pods/postgres-reference.yaml) | Kubernetes resource: Pod |
| [replicasets/replicaset.yaml](../../kubernetes/replicasets/replicaset.yaml) | Kubernetes resource: ReplicaSet |
| [services/service-definition.yaml](../../kubernetes/services/service-definition.yaml) | Kubernetes resource: Service |

## linux

| File | Purpose |
| --- | --- |
| [README.md](../../linux/README.md) | Linux fundamentals |
| [devops/README.md](../../linux/devops/README.md) | Linux for DevOps: operations block |
| [devops/examples/linux-devops-fixture.service](../../linux/devops/examples/linux-devops-fixture.service) | Offline systemd service example |
| [devops/examples/linux-devops-fixture.timer](../../linux/devops/examples/linux-devops-fixture.timer) | Offline systemd timer example |
| [devops/examples/ssh_config](../../linux/devops/examples/ssh_config) | Offline SSH client policy example |
| [devops/guides/automation.md](../../linux/devops/guides/automation.md) | Reliable Bash for operational work |
| [devops/guides/diagnostics.md](../../linux/devops/guides/diagnostics.md) | Layered operational diagnostics |
| [devops/guides/releases.md](../../linux/devops/guides/releases.md) | Local release publication and rollback |
| [devops/guides/runbook.md](../../linux/devops/guides/runbook.md) | Operational runbook and quick reference |
| [devops/guides/services.md](../../linux/devops/guides/services.md) | Services, logs and schedules |
| [devops/guides/ssh.md](../../linux/devops/guides/ssh.md) | SSH for operational work |
| [devops/lab/app.py](../../linux/devops/lab/app.py) | Loopback-only HTTP fixture; VERSION belongs to this immutable release. |
| [devops/lab/verify_operations.py](../../linux/devops/lab/verify_operations.py) | Verify real local operations; never connect SSH or start system services. |
| [devops/scripts/probe.py](../../linux/devops/scripts/probe.py) | Bounded, proxy-free, redirect-free readiness probe for local teaching fixtures. |
| [devops/scripts/release.sh](../../linux/devops/scripts/release.sh) | Local teaching publisher: immutable fixture releases, no real service management. |
| [exercises/01-distributions.md](../../linux/exercises/01-distributions.md) | 01 · Kernel and distributions |
| [exercises/02-terminal-and-paths.md](../../linux/exercises/02-terminal-and-paths.md) | 02 · Terminal, paths and quoting |
| [exercises/03-files-and-links.md](../../linux/exercises/03-files-and-links.md) | 03 · Files, search and links |
| [exercises/04-text-and-pipelines.md](../../linux/exercises/04-text-and-pipelines.md) | 04 · Text, streams and exit codes |
| [exercises/05-permissions.md](../../linux/exercises/05-permissions.md) | 05 · Users, permissions and umask |
| [exercises/06-processes.md](../../linux/exercises/06-processes.md) | 06 · Processes, signals and jobs |
| [exercises/07-packages.md](../../linux/exercises/07-packages.md) | 07 · Packages and updates |
| [exercises/08-networking.md](../../linux/exercises/08-networking.md) | 08 · Network inspection |
| [exercises/09-storage.md](../../linux/exercises/09-storage.md) | 09 · Storage, archives and checksums |
| [exercises/10-services-and-logs.md](../../linux/exercises/10-services-and-logs.md) | 10 · Services, logs and diagnosis |
| [exercises/README.md](../../linux/exercises/README.md) | Linux practice studio |
| [exercises/assets/practice-studio.svg](../../linux/exercises/assets/practice-studio.svg) | Repo-native SVG learning illustration |
| [exercises/capstone.md](../../linux/exercises/capstone.md) | Capstone · recover a release report |
| [exercises/capstone.sh](../../linux/exercises/capstone.sh) | Disposable fixture: predict a failure, repair the owned file, verify recovery. |
| [exercises/extra-basics.md](../../linux/exercises/extra-basics.md) | Linux · extra basic questions and answers |
| [exercises/progress-template.md](../../linux/exercises/progress-template.md) | My Linux practice worksheet |
| [exercises/quick-check.md](../../linux/exercises/quick-check.md) | Linux · quick recall |
| [exercises/verify_workbook.py](../../linux/exercises/verify_workbook.py) | Check question identities and Bash syntax; optionally run bounded Linux drills. |
| [labs/README.md](../../linux/labs/README.md) | General Linux practice lab |
| [labs/fundamentals.sh](../../linux/labs/fundamentals.sh) | Bounded Ubuntu/Debian exercise: no sudo, installations, external hosts or services. |
| [reference/commands.md](../../linux/reference/commands.md) | Linux command quick reference |
| [topics/01-distributions.md](../../linux/topics/01-distributions.md) | Kernel, distributions, Ubuntu and Debian |
| [topics/02-terminal-and-paths.md](../../linux/topics/02-terminal-and-paths.md) | Terminal, help, paths and quoting |
| [topics/03-files-and-search.md](../../linux/topics/03-files-and-search.md) | Files, directories, search and links |
| [topics/04-text-and-pipelines.md](../../linux/topics/04-text-and-pipelines.md) | Text, streams, redirection and pipelines |
| [topics/05-users-and-permissions.md](../../linux/topics/05-users-and-permissions.md) | Users, groups, permissions and umask |
| [topics/06-processes-and-jobs.md](../../linux/topics/06-processes-and-jobs.md) | Processes, signals and shell jobs |
| [topics/07-package-management.md](../../linux/topics/07-package-management.md) | Packages and updates |
| [topics/08-networking.md](../../linux/topics/08-networking.md) | Basic network inspection |
| [topics/09-storage-and-archives.md](../../linux/topics/09-storage-and-archives.md) | Storage, archives and checksums |
| [topics/10-services-and-logs.md](../../linux/topics/10-services-and-logs.md) | Service and log inspection |

## monitoring

| File | Purpose |
| --- | --- |
| [README.md](../../monitoring/README.md) | Prometheus + Grafana monitoring lab |
| [compose.yaml](../../monitoring/compose.yaml) | Compose service, network and storage definition |
| [docs/promql-workbook.md](../../monitoring/docs/promql-workbook.md) | Live PromQL workbook |
| [exercises/README.md](../../monitoring/exercises/README.md) | Prometheus and Grafana · basic questions and answers |
| [grafana/dashboards/basics.json](../../monitoring/grafana/dashboards/basics.json) | Provisioned Grafana dashboard |
| [grafana/provisioning/dashboards/default.yml](../../monitoring/grafana/provisioning/dashboards/default.yml) | Grafana dashboard/datasource provisioning |
| [grafana/provisioning/datasources/prometheus.yml](../../monitoring/grafana/provisioning/datasources/prometheus.yml) | Grafana dashboard/datasource provisioning |
| [prometheus/alerts.test.yml](../../monitoring/prometheus/alerts.test.yml) | Prometheus scrape, alert or rule-test configuration |
| [prometheus/alerts.yml](../../monitoring/prometheus/alerts.yml) | Prometheus scrape, alert or rule-test configuration |
| [prometheus/prometheus.yml](../../monitoring/prometheus/prometheus.yml) | Prometheus scrape, alert or rule-test configuration |
| [test_runtime.sh](../../monitoring/test_runtime.sh) | Shell lab runner or owned-resource helper |
| [verify_queries.py](../../monitoring/verify_queries.py) | Read-only PromQL workbook for this repository's two-target Compose lab. |

## scripts

| File | Purpose |
| --- | --- |
| [check_public_content.py](../../scripts/check_public_content.py) | Check tracked source for unapproved address literals and high-confidence credential markers. |
| [check_repository.py](../../scripts/check_repository.py) | Check tracked-file targets, project coverage, generated indexes and source syntax. |
| [learning_progress.py](../../scripts/learning_progress.py) | Validate personal learning snapshots and calculate explicitly measured scores. |
| [record_learning_session.py](../../scripts/record_learning_session.py) | Prepare a private assessment draft or record a filled session and refresh charts. |
| [render_learning_progress.py](../../scripts/render_learning_progress.py) | Render deterministic, accessible personal progress charts and a GitHub dashboard. |
| [render_pipeline_animation.py](../../scripts/render_pipeline_animation.py) | Render the CI/CD learning diagram as a motion-free SVG and a looping GIF. |
| [repository_index.py](../../scripts/repository_index.py) | Build the project catalogue and complete tracked-file index deterministically. |
| [requirements-visuals.txt](../../scripts/requirements-visuals.txt) | Python dependency requirements or lock |
| [tests/test_actions_progress.py](../../scripts/tests/test_actions_progress.py) | Protect topic isolation, CLI recording and precise candidate rejection reasons. |
| [tests/test_learning_progress.py](../../scripts/tests/test_learning_progress.py) | Regression cases for truthful personal assessment records. |
| [tests/test_linux_progress.py](../../scripts/tests/test_linux_progress.py) | Protect historical topic records when adding the Linux learning path. |
| [tests/test_multi_project_progress.py](../../scripts/tests/test_multi_project_progress.py) | Protect per-project assessment history, draft copying and workbook integration. |
| [tests/test_public_content.py](../../scripts/tests/test_public_content.py) | Guard the sourced-address policy without publishing private example literals. |
| [tests/test_record_learning_session.py](../../scripts/tests/test_record_learning_session.py) | Verify draft privacy, explicit carry-over and no mutations from invalid assessments. |
| [tests/test_render_learning_progress.py](../../scripts/tests/test_render_learning_progress.py) | Check chart accessibility, honest empty/partial states and reproducible generation. |
| [tests/test_repository_layout.py](../../scripts/tests/test_repository_layout.py) | Public catalogue, self-contained GitOps fixtures and assessment identity contracts. |
| [tests/test_terraform_progress.py](../../scripts/tests/test_terraform_progress.py) | Protect independent Terraform assessments without requiring a Terraform CLI here. |

## terraform

| File | Purpose |
| --- | --- |
| [README.md](../../terraform/README.md) | Terraform fundamentals: local state and lifecycle |
| [examples/dev.tfvars](../../terraform/examples/dev.tfvars) | Nonsecret example Terraform inputs |
| [examples/scaled.tfvars](../../terraform/examples/scaled.tfvars) | Nonsecret example Terraform inputs |
| [exercises/01-installation.md](../../terraform/exercises/01-installation.md) | 01 · Installation and toolchain |
| [exercises/02-iac-and-providers.md](../../terraform/exercises/02-iac-and-providers.md) | 02 · IaC, providers and resource boundaries |
| [exercises/03-hcl-and-expressions.md](../../terraform/exercises/03-hcl-and-expressions.md) | 03 · HCL, locals and expressions |
| [exercises/04-inputs-and-validation.md](../../terraform/exercises/04-inputs-and-validation.md) | 04 · Inputs, types and validation |
| [exercises/05-plans-and-apply.md](../../terraform/exercises/05-plans-and-apply.md) | 05 · Plans, apply and exit codes |
| [exercises/06-state-and-outputs.md](../../terraform/exercises/06-state-and-outputs.md) | 06 · State, outputs and cleanup |
| [exercises/07-resource-addresses.md](../../terraform/exercises/07-resource-addresses.md) | 07 · for_each and stable addresses |
| [exercises/08-modules-and-reuse.md](../../terraform/exercises/08-modules-and-reuse.md) | 08 · Modules and interfaces |
| [exercises/09-bootstrap-and-installation.md](../../terraform/exercises/09-bootstrap-and-installation.md) | 09 · Bootstrap and software installation |
| [exercises/10-ci-and-troubleshooting.md](../../terraform/exercises/10-ci-and-troubleshooting.md) | 10 · CI, security and troubleshooting |
| [exercises/README.md](../../terraform/exercises/README.md) | Terraform practice studio |
| [exercises/assets/practice-studio.svg](../../terraform/exercises/assets/practice-studio.svg) | Repo-native SVG learning illustration |
| [exercises/capstone.md](../../terraform/exercises/capstone.md) | Capstone · a successful recipe is not a running website |
| [exercises/progress-template.md](../../terraform/exercises/progress-template.md) | My Terraform practice worksheet |
| [exercises/quick-check.md](../../terraform/exercises/quick-check.md) | Terraform · quick recall |
| [exercises/verify_workbook.py](../../terraform/exercises/verify_workbook.py) | Validate fifty question identities/Bash syntax and optionally execute local Terraform drills. |
| [main.tf](../../terraform/main.tf) | Terraform configuration: main |
| [outputs.tf](../../terraform/outputs.tf) | Terraform configuration: outputs |
| [test_lifecycle.sh](../../terraform/test_lifecycle.sh) | All apply/destroy operations target a fresh temporary copy of this local-only lab. |
| [use-cases/01-cli-installation.md](../../terraform/use-cases/01-cli-installation.md) | Use case 01 · install and verify Terraform CLI |
| [use-cases/02-nginx-cloud-init.md](../../terraform/use-cases/02-nginx-cloud-init.md) | Use case 02 · Terraform prepares an Nginx installation |
| [use-cases/03-existing-project.md](../../terraform/use-cases/03-existing-project.md) | Use case 03 · adopt and manage an existing Terraform project |
| [use-cases/README.md](../../terraform/use-cases/README.md) | Terraform use cases · choose the right starting point |
| [use-cases/assets/install-or-operate.svg](../../terraform/use-cases/assets/install-or-operate.svg) | Repo-native SVG learning illustration |
| [use-cases/bootstrap/main.tf](../../terraform/use-cases/bootstrap/main.tf) | Terraform configuration: main |
| [use-cases/verify_bootstrap.py](../../terraform/use-cases/verify_bootstrap.py) | Verify a local Terraform/cloud-init recipe; never create a VM or install packages. |
| [use-cases/verify_existing_project.py](../../terraform/use-cases/verify_existing_project.py) | Verify fresh-checkout handoff to the same owned local state; no cloud resources. |
| [variables.tf](../../terraform/variables.tf) | Terraform configuration: variables |
| [versions.tf](../../terraform/versions.tf) | Terraform configuration: versions |

Generated by `python3 scripts/repository_index.py --write` from the Git index.
Stage new files before generating; run `--check` in CI to detect stale indexes.
