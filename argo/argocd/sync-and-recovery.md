# Sync, health, drift, pruning and recovery

## Separate the signals

| State/signal | Meaning | Next check |
| --- | --- | --- |
| OutOfSync | Desired/live resources differ | Diff, selected revision, intentional ignored fields |
| Synced | Comparison matches desired manifests | Health and actual service behavior |
| Progressing | Readiness still converging | Rollout, probes, scheduling and events |
| Degraded | A resource is unhealthy | Pod logs/events, image, configuration, resources |
| Unknown / comparison error | Rendering or comparison is incomplete | Repository access, path, value types, project access |

A refreshed comparison is not a sync. A successful sync operation may still be
followed by a failed rollout. Avoid broad `ignoreDifferences` rules that hide real
configuration drift; document fields owned by another controller precisely.

## Start manual; opt in to automation separately

Examples in this project have no `syncPolicy.automated`. After observing manual
behavior, an explicit learning change could add:

```yaml
syncPolicy:
  automated:
    enabled: true
    prune: false
    selfHeal: true
```

This is an illustrative fragment, not the active example policy. `selfHeal`
addresses live drift; pruning removes resources absent from desired state when
enabled. Review deletion impact, ownership and any PVC/data retention first.
Do not enable `allowEmpty` to bypass an unexpectedly empty manifest set.
Manual `argocd app sync --prune` also deletes removed resources: review diff first.

## Ordering, hooks and readiness

Sync phases/hooks and the `argocd.argoproj.io/sync-wave` annotation can order
resources. A small wave number is not a universal service-readiness guarantee.
Hooks can run migrations; migrations need idempotency, locks and a compatible
rollback strategy. Hook deletion policy controls cleanup, not database rollback.
Use bounded deadlines and inspect failed hook pods before discarding evidence.

## Recovery drill

1. Record the selected Git SHA and current working image/configuration.
2. Introduce a controlled bad configuration through the desired-state review path.
3. Observe sync and health separately; capture rollout/event/HTTP failure evidence.
4. Revert the Git change, review and merge; sync or allow the configured policy
   to reconcile. Verify recovered readiness and HTTP with the new Git SHA.
5. Clean up only the namespaces/resources created for this exercise.

`argocd app history` helps identify past revisions. `argocd app rollback` is an
imperative recovery tool and has limitations with automated sync; persistent
recovery normally updates Git so reconciliation does not reintroduce the fault.
An image rollback cannot undo an incompatible database migration. Choose a
roll-forward or explicit data recovery procedure when schema changes require it.

Sources: [automated sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/),
[sync phases/waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/),
[resource health](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/),
[diff customization](https://argo-cd.readthedocs.io/en/stable/user-guide/diffing/).
