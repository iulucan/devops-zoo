# Progression after GitHub Actions

1. Explain the current event → matrix → package → reusable verification → receipt
   graph without reading YAML. Trace the binary and source SHA across runners.
2. Repeat the existing [failure/recovery drill](failure-diagnosis.md), then change
   a reusable input on a scratch branch and inspect skipped dependants.
3. Add a dependency only when needed, enable lockfile-based cache and demonstrate
   a cache miss still passes. Do not add a dependency just to show a cache hit.
4. Design publication around an immutable image digest, least-privilege token and
   an explicit target environment. Add real publication/rollout evidence before
   describing that design as an implemented delivery pipeline.
5. Continue in [Argo CD and Argo Workflows](../../argo/README.md).
   Learn continuous reconciliation separately from finite DAG execution.

Argo guides and executable examples now have a dedicated home. Existing quick
references stay available at [Argo CD](../../docs/quick-reference/argo-cd.md) and
[Argo Workflows](../../docs/quick-reference/argo-workflows.md). The separate [Core lab](../../argo/argocd/runtime/README.md) covers public Git,
sync, drift and Git-revert recovery. Its runtime recipe is opt-in; those outcomes
are distinct from manifest/schema validation and Workflows task execution.
