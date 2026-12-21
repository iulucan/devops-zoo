# Argo CD security and ownership

There are several independent authorization layers: Git source access, Argo CD
user/project RBAC, AppProject policy, and Kubernetes RBAC for destination clusters.
A valid CRD schema checks shape, not effective authorization by all these systems.

## Restricted examples

- Exact repository URL, not `*`, is allowed by the projects.
- Workloads target only `argo-hello-lab`; bootstrap Applications target `argocd-lab`.
- Cluster kinds are disallowed. Namespace kinds have an explicit allowlist.
- Automated sync/prune, namespace creation and deletion finalizers are absent.
- No passwords, GitHub token, private SSH key or kubeconfig are committed.

The local validator checks these teaching assumptions and rejects a forged
`kube-system` destination. API dry-run checks the upstream CRD schema. Neither
runs the CD controller's AppProject admission/reconciliation logic; inspect the
live controller error for a real denied sync when doing the full exercise.

## Private repository and cluster credentials

Configure a narrowly scoped read-only repository credential via the approved
secret manager or local lab procedure. Use the intended `iulucan` identity and
verify access to only this repository. Prefer short-lived/managed credentials
where supported; never put a token in repoURL, shell history or screenshots.
Validate SSH host keys / HTTPS certificates rather than disabling verification.

The controller's cluster credentials determine the ultimate Kubernetes authority.
Project restrictions do not repair an overly privileged controller identity or
an unrestricted administrator account. Separate read-only observers, sync
operators and bootstrap owners. Test actual permissions, not just role names.

## Bootstrap and deletion risks

A repository that may create Applications in the CD control namespace is a trust
boundary. Someone who can edit a child `spec.project` may try to select a more
powerful project. Restrict who can merge bootstrap changes, which projects exist,
and which users may create/update Applications. AppProject source/destination
limits alone are not a complete multi-tenant platform policy.

Adding `resources-finalizer.argocd.argoproj.io` changes deletion semantics and can
cascade deletion to managed resources. These examples omit it. Before deleting a
parent/child, inspect its actual finalizers and resource ownership; do not assume
that removing an Application always leaves its workloads behind.

Keep release notes/security advisories under review. Pin a reviewed version and
upgrade through an isolated lab; do not install arbitrary `stable` manifests in
an existing cluster during a documentation exercise.

Sources: [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/),
[RBAC](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/),
[private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/),
[application deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/).
