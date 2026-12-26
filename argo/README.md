# Argo CD and Argo Workflows

Two Kubernetes-native tools, two different jobs: Argo CD continually reconciles
desired application state; Argo Workflows orchestrates finite container tasks.
[GitHub and GitHub Actions](../github-actions/README.md) now has its
own project. Existing quick-reference URLs remain available.

| Start here | Content |
| --- | --- |
| [Choose the right tool](docs/comparison.md) | CI, GitOps, DAGs and how the tools connect |
| [Argo CD guide](argocd/README.md) | Architecture, Application/AppProject, Helm, sync, health, drift and recovery |
| [Argo CD security](argocd/security.md) | Project boundaries, RBAC, repository identity and app-of-apps trust |
| [Argo CD runbook](argocd/lab-runbook.md) | Static validation and live acceptance checklist |
| [Live Argo CD Core lab](argocd/runtime/README.md) | Public Git, app-of-apps, HTTP, drift, real Git revert and cleanup |
| [Argo Workflows guide](workflows/README.md) | Workflow/WorkflowTemplate, parameters, DAG and artifacts |
| [Retries and operations](workflows/retries-and-operations.md) | Retry limits, failure gating, exit handlers, deadlines and diagnostics |
| [Workflows security](workflows/security-and-artifacts.md) | Minimal executor RBAC, pod identity, artifact repositories and resource controls |
| [Executable lab](lab/README.md) | Disposable kind, pinned downloads, assertions and cleanup |
| [Commands](docs/commands.md) | CD and Workflows cheat sheet / diagnosis tables |
| [Basic questions](exercises/README.md) | Twenty unscored questions with explained answers for Argo CD and Workflows |

```mermaid
flowchart LR
  Git[Source PR] --> CI[GitHub Actions tests and build]
  CI --> Image[Immutable image digest]
  Image --> Desired[Reviewed desired-state PR]
  Desired --> CD[Argo CD reconciliation]
  CD --> App[Kubernetes workload]
  Trigger[Explicit workflow submission] --> WF[Argo Workflows DAG]
  WF --> Tasks[Container tasks and outputs]
```

The diagram describes an integration pattern, not an already configured registry
or production deployment. Workflows can perform build/test/batch operations when
explicitly designed to do so; it does not automatically make an application GitOps.

## Separate evidence levels

| Lab | What it verifies | What it does not verify |
| --- | --- | --- |
| [Workflows + CD schema lab](lab/README.md) | Real Workflows DAG/retry/failure execution, executor RBAC, CD CRD/Helm/policy validation and cleanup | CD controller reconciliation or public Git access |
| [Live Argo CD Core lab](argocd/runtime/README.md) | Public Git source identity, parent/child sync, Service HTTP, manual drift, real project denial, controlled failure, Git-revert recovery and cleanup | API-server login/SSO, auto-prune/self-heal, production tenancy or data recovery |

See [verification boundaries](../docs/lab-evidence.md): runtime recipes are provided
but are not automatically enabled in the public copy. A schema check alone
cannot establish application reconciliation.

Reviewed 2026-11-06: Workflows v4.1.6, CD CRDs v3.6.1, kind v0.33.0 and Kubernetes
v1.35.8. These are the lab's selected versions, not a promise that `latest` is
compatible. Exact sources and hashes: [shared toolchain lock](lab/toolchain.json) and
[Core installer lock](argocd/runtime/core-lock.json).

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [docs/](docs) | Tool comparison and scoped command cheat sheet |
| [exercises/README.md](exercises/README.md) | Twenty unscored basic questions with explained answers |
| [argocd/README.md](argocd/README.md) | GitOps concepts, sync/recovery and project security |
| [argocd/examples/](argocd/examples) | Restricted AppProject/Application and Helm values examples |
| [argocd/runtime/README.md](argocd/runtime/README.md) | Public Git Core/app-of-apps/drift/Git-revert live lab |
| [workflows/README.md](workflows/README.md) | DAG/template/parameter concepts and executable examples |
| [lab/README.md](lab/README.md) | Workflows runtime plus separate CD schema/Helm checks |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
