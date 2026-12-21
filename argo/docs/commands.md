# Argo cheat sheet and troubleshooting

Use an explicitly owned lab context (`LAB_CONTEXT`) and an Argo CD CLI session
connected to that same lab instance. Inspect diffs before sync/deletion.

## Argo CD

```bash
argocd app list
argocd app get hello-lab --refresh
argocd app diff hello-lab
argocd app sync hello-lab
argocd app wait hello-lab --sync --health --timeout 180
argocd app history hello-lab
kubectl --context "$LAB_CONTEXT" -n argocd-lab get applications,appprojects
kubectl --context "$LAB_CONTEXT" -n argo-hello-lab get deploy,pods,svc
kubectl --context "$LAB_CONTEXT" -n argo-hello-lab describe deployment argo-hello
```

| Symptom | First investigation |
| --- | --- |
| Repository inaccessible | Read-only credential scope, URL, cert/host key, network |
| Comparison/render error | Git revision/path, Helm values, renderer version |
| Destination/kind denied | AppProject exact server/namespace/kind rules |
| Synced but Degraded | Pod events, probes, image/config/resources |
| Parent Synced, child unhealthy | Inspect child; Application health propagation is separate |
| Manual hotfix disappears | Self-heal or later sync restores Git desired state |
| Removed resource persists | Prune policy and ownership/finalizers |

## Argo Workflows

After installing the controller/RBAC/template into the owned lab:

```bash
kubectl --context "$LAB_CONTEXT" -n argo apply -f argo/workflows/examples/rbac.yaml
kubectl --context "$LAB_CONTEXT" -n argo apply -f argo/workflows/examples/dag-template.yaml
kubectl --context "$LAB_CONTEXT" -n argo create -f argo/workflows/examples/dag-run.yaml
kubectl --context "$LAB_CONTEXT" -n argo get workflows
kubectl --context "$LAB_CONTEXT" -n argo get workflow dag-default -o yaml
kubectl --context "$LAB_CONTEXT" -n argo get pods -l workflows.argoproj.io/workflow=dag-default
# With the matching Argo CLI and correctly configured cluster/API access:
argo -n argo get dag-default
argo -n argo logs dag-default
argo -n argo watch dag-default
```

The optional CLI commands require its own correctly configured context/API mode;
this lab uses `kubectl` and does not install Argo CLI or Server. For repeated runs
use a new Workflow name; a completed fixed-name object is not a fresh execution.

| Symptom | First investigation |
| --- | --- |
| Workflow never schedules | Controller namespace/watch scope, entrypoint, template reference |
| Pod Pending | Events, resource availability, volume, image pull |
| Output missing | File path, permissions, executor logs and task-result RBAC |
| Error instead of Failed | Controller/executor issue versus application exit |
| Unexpected retry count | Initial attempt + retry limit, policy/expression |
| Downstream never runs | Dependency failure, `depends`, DAG fail-fast |
| Parameter executes as code | Fix shell interpolation: environment data plus quoting |

Do not blindly retry non-idempotent work. Capture phase, task exit status and
revision/toolchain first. Read [operations](../workflows/retries-and-operations.md).
References: [CD commands](https://argo-cd.readthedocs.io/en/stable/user-guide/commands/argocd/),
[Workflows CLI](https://argo-workflows.readthedocs.io/en/latest/cli/argo/).
