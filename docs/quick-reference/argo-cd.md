# Argo CD — quick reference

Canonical content moved to [Argo CD](../../argo/argocd/README.md).
This URL remains available for older links.

| Remember | Meaning |
| --- | --- |
| Application | Source/revision/path + destination + policy |
| AppProject | Allowed sources/destinations/kinds and project roles |
| Sync status | Desired/live comparison |
| Health | Operational readiness; Synced can still be Degraded |
| Self-heal | Reconcile live drift when enabled |
| Prune | Delete managed resources absent from desired state when enabled |
| App-of-apps | Parent manages child Applications; inspect child health separately |

```bash
# Requires CLI authentication to the intended disposable Argo CD instance.
argocd app get hello-lab --refresh
argocd app diff hello-lab
argocd app sync hello-lab
argocd app wait hello-lab --sync --health --timeout 180
argocd app history hello-lab
```

Use the canonical [restricted AppProject](../../argo/argocd/examples/project.yaml)
and [Helm child](../../argo/argocd/examples/children/hello.yaml),
not a second duplicate default-project manifest. The control namespace is
`argocd-lab`; create the workload namespace explicitly. This public source needs no Git credential. Follow the [runbook](../../argo/argocd/lab-runbook.md).

[Sync/recovery](../../argo/argocd/sync-and-recovery.md) ·
[security](../../argo/argocd/security.md) ·
[troubleshooting](../../argo/docs/commands.md).

CD schema/Helm validation is separate from live reconciliation. Use the
[live Core lab](../../argo/argocd/runtime/README.md) for
public Git, sync, drift and Git-revert/HTTP recovery. Its runtime recipe is opt-in.
Official: [Argo CD documentation](https://argo-cd.readthedocs.io/en/stable/).
