# Argo CD lab runbook

Start with [the runtime guide](runtime/README.md). Its runtime workflow is a
review-before-enabling recipe, not an automatically executed public check.

## Prepare

- Use disposable Linux amd64 infrastructure and a local Docker endpoint.
- Read the pinned toolchain, download checks and owned-resource cleanup.
- Fetch full Git history and `lab/argocd-recovery-v1`.
- Use only the public `devops-zoo` source; no Git credential is needed.
- Review raw diagnostics and artifact publication before activating the recipe.

## Execute and explain

Follow [the fault/recovery sequence](runtime/fault-and-recovery.md). Explain why
Synced differs from Healthy, why manual drift remains until sync, and why a Git
revert creates a new immutable desired revision.
Inspect the typed project denial without expanding source/destination permissions.

## Clean up

Remove the owned Applications, workload namespace, listeners and kind cluster.
Do not delete an existing cluster or change a real kubeconfig context. The helper
uses an isolated kubeconfig and verifies owned node-container removal.

A source-contract pass is not a controller/runtime pass or evidence of personal mastery.
