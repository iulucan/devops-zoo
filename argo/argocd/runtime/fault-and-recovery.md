# Controlled Git fault and recovery

[revisions.json](revisions.json) pins three real commits created in this public
repository. The `lab/argocd-recovery-v1` tag retains their reachable history.
No private-source SHA or historical path is needed.

| Revision | Expected state |
| --- | --- |
| `healthy` | ConfigMap RELEASE and Deployment annotation are `v1` |
| `broken` | Both become `broken`; the container deliberately exits 42 |
| `reverted` | Actual `git revert` restores the healthy desired files |

Read the exact commit values from the JSON before inspecting history:

```bash
git show HEALTHY_SHA:argo/argocd/runtime/desired/configmap.yaml
git diff HEALTHY_SHA BROKEN_SHA -- argo/argocd/runtime/desired
git diff HEALTHY_SHA REVERTED_SHA -- argo/argocd/runtime/desired
```

The final diff must be empty. The revert commit message identifies the broken
commit. This checks recovery through Git history rather than an untracked live edit.

## Runtime expectations

1. Sync the healthy child and verify Service HTTP returns `v1`.
2. Change replicas live; manual policy detects OutOfSync without repairing automatically.
3. Sync deliberately and verify the replica count returns to one.
4. Select the broken commit through the parent chart, then sync the child.
5. Observe exit 42, a Degraded rollout and no ready Service endpoints.
6. Select the revert commit, sync and verify Healthy/Synced plus restored HTTP.

`Recreate` makes the controlled outage observable. ConfigMap environment changes
need replacement Pods; an unchanged running process does not reload its environment.
This is a stateless demonstration, not a database or production rollback strategy.
Offline contracts verify fixtures; runtime outcomes require a real disposable run.
