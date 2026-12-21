# Disposable Argo CI lab

Entry point: [argo-learning.yml](../../github-actions/workflow-examples/argo-learning.yml).
Run evidence is retained for seven days as `argo-learning-evidence`. A successful
summary is written only after cluster and node-container removal is verified.

## What runs

1. Verify Linux/amd64, explicit opt-in and a local Unix Docker endpoint.
2. Download kind/kubectl and upstream manifests using the exact SHA256 lock.
3. Use a new run/attempt-specific cluster and a dedicated temporary kubeconfig.
4. Install only the namespaced Workflows controller and CRDs, excluding Argo Server.
5. Install only Argo CD Application/AppProject CRDs; dry-run CD/Helm examples and
   reject an invalid field type. No CD Application is persisted or reconciled.
6. Check executor allowed/denied RBAC operations.
7. Execute default/custom DAG receipts; check task phases and dependency order.
8. Execute recovered/exhausted retries, then failed-dependency and exit-handler cases.
9. Remove only the owned cluster, assert its nodes are gone and retain a summary.

The exact version/download hashes are in [toolchain.json](toolchain.json). BusyBox
is pinned by image digest in the examples. Controller images follow the verified
upstream release manifest tags; those are version tags, not independently pinned
image digests. Helm is supplied by the CI runner and is not locked by this file.
Dependency/tool pinning has these stated limits; update and retest deliberately.

## Local static check

```bash
python3 -m venv /tmp/argo-learning-venv
/tmp/argo-learning-venv/bin/pip install -r argo/lab/requirements.txt
/tmp/argo-learning-venv/bin/python argo/lab/validate_examples.py
```

The runtime driver is designed for an isolated Linux/amd64 CI runner with Docker,
curl, Helm and network access. It does not start Docker Desktop or select a user's
local cluster. `ARGO_DISPOSABLE_LAB=yes` is the explicit runtime opt-in; CI sets it.
Never point it at a remote/shared Docker endpoint. Do not reuse an existing kind
cluster name or pass a personal kubeconfig. The driver sets its own kubeconfig and
uses an explicit context for every Kubernetes operation.

On failure, retain bounded controller logs/events and controlled workflow node
outcomes; no Secrets or kubeconfigs are exported. Expected Failed Workflows are
asserted outcomes, not a reason to mark the CI job failed. Cleanup failure does
fail the job. Cancellation/runner loss can interrupt cleanup, which is why this
lab belongs on disposable runners.

For real CD reconciliation, use the separate [Core runtime lab](../argocd/runtime/README.md)
and [CD runbook](../argocd/lab-runbook.md). This Workflows/schema lab deliberately
retains its narrower scope and does not install the CD controller.
