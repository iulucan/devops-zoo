# GitHub Actions vs Argo CD vs Argo Workflows

| Question | GitHub Actions | Argo CD | Argo Workflows |
| --- | --- | --- | --- |
| Primary purpose | Repository/event-driven automation | Continuous application reconciliation | Container task orchestration |
| Main definition | Workflow YAML in `.github/workflows` | Application/AppProject and desired manifests | Workflow/WorkflowTemplate, steps or DAG |
| Execution location | Hosted or self-hosted runner | Kubernetes controllers | Kubernetes controllers and task pods |
| Typical trigger | PR, push, manual dispatch, schedule | Desired/live change, refresh, sync policy | Submit, CronWorkflow, external event integration |
| Lifetime | Bounded workflow run | Persistent desired-state loop | Bounded workflow execution |
| File transport | Artifacts/cache | Git/Helm/Kustomize sources | Parameters, artifacts, volumes |
| Recovery | Fix and re-run with source awareness | Correct Git state and reconcile | Retry/resubmit with side-effect awareness |
| Secret boundary | Job token/environment/OIDC | Repository/cluster credentials and RBAC | Submission identity, pod SA and artifact credentials |
| Best first exercise | Test → build → verify candidate | Manual sync + drift + Git revert | Parameter → fan-out → output receipt |

## Connect them deliberately

CI tests a proposed source change and publishes a candidate with immutable identity.
A reviewed desired-state change selects that identity. Argo CD pulls/render/applies
that desired state under a restricted project. Verify readiness and HTTP after
sync; GitOps reconciliation alone cannot prove business correctness.

Argo Workflows can run a data pipeline, fan-out test suite or an explicit release
task. An Argo CD-managed WorkflowTemplate is configuration; a separately submitted
Workflow is an execution. Continually reconciling a completed one-off Workflow
with aggressive pruning/recreation is usually the wrong scheduling mechanism.
Use CronWorkflow for scheduled task runs and design overlap/missed-run policy.
Argo Events is a separate event integration component, not included in this lab.

## Terms that often get mixed up

- **Workflow** means different resource types in GitHub and Argo. A GitHub job
  does not become an Argo pod just because both definitions use YAML.
- **Sync** compares/applies desired resources. **Health** assesses operational
  readiness. An app can be Synced and Degraded simultaneously.
- **Retry** repeats an execution. **Reconciliation** continually moves live state
  toward desired state. Both require safe side effects.
- **Argo Rollouts** is a separate progressive-delivery controller. Argo CD and
  Workflows do not automatically add canary analysis or blue/green orchestration.

Start with Actions if you need PR feedback, CD if you need controlled Kubernetes
GitOps, and Workflows if the problem is a container task graph. Using all three
is a design choice, not a prerequisite for every project.

Sources: [Actions](https://docs.github.com/en/actions/get-started/understand-github-actions),
[CD concepts](https://argo-cd.readthedocs.io/en/stable/core_concepts/),
[Workflows concepts](https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/),
[Rollouts](https://argo-rollouts.readthedocs.io/en/stable/).
