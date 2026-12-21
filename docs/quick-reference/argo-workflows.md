# Argo Workflows — quick reference

Canonical content moved to [Argo Workflows](../../argo/workflows/README.md).
This URL remains available for older links.

| Remember | Meaning |
| --- | --- |
| Workflow | One execution |
| WorkflowTemplate | Reusable namespaced specification |
| CronWorkflow | Scheduled workflow generation |
| Steps / DAG | Ordered groups / explicit dependency graph |
| Parameter | Small textual input/output, observable in status |
| Artifact | File transferred through configured artifact storage |
| Retry limit 2 | Initial attempt plus at most two retries |
| onExit | Exit handler; does not turn a failed workflow into success |

Use the canonical [DAG template](../../argo/workflows/examples/dag-template.yaml),
[run](../../argo/workflows/examples/dag-run.yaml) and
[minimal executor RBAC](../../argo/workflows/examples/rbac.yaml).
Apply the template/RBAC before creating the run in the owned `argo` namespace.

```bash
kubectl --context "$LAB_CONTEXT" -n argo get workflows
kubectl --context "$LAB_CONTEXT" -n argo get workflow dag-default -o yaml
kubectl --context "$LAB_CONTEXT" -n argo get pods -l workflows.argoproj.io/workflow=dag-default
# Optional matching Argo CLI, configured to the intended lab:
argo -n argo get dag-default
argo -n argo logs dag-default
```

[Retry/failure guide](../../argo/workflows/retries-and-operations.md) ·
[security/artifacts](../../argo/workflows/security-and-artifacts.md) ·
[executable CI lab](../../argo/lab/README.md) ·
[tool comparison](../../argo/docs/comparison.md).

The lab verifies output receipts and expected failure phases in disposable kind.
No object-store artifact repository or Argo CD controller is created.
Official: [Argo Workflows documentation](https://argo-workflows.readthedocs.io/en/latest/).
