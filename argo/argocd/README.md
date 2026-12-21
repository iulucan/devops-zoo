# Argo CD: GitOps from desired state to live resources

Argo CD watches an Application's source and destination, renders manifests,
compares them with Kubernetes and performs permitted synchronization operations.
It does not build your image. Commit an immutable image digest through the review
process after CI verifies it.

For executable public Git/app-of-apps/drift/Git-revert practice, use the
[isolated Core runtime lab](runtime/README.md). The earlier schema-only lab
remains available and retains its narrower claims.

## Architecture and resources

| Component/resource | Responsibility |
| --- | --- |
| API server / UI / CLI | Authentication and user-facing operations |
| Repository server | Fetch and render Git/Helm/Kustomize inputs |
| Application controller | Compare desired/live resources, reconcile, assess health |
| Application | Source, revision/path, destination and sync policy |
| AppProject | Allowed sources, destinations, kinds and project roles |
| ApplicationSet | Generate Applications from generators/templates |
| Redis / identity integration | Cache and installation-specific supporting services |

A namespaced Application object still represents potentially powerful access to
its configured destination. Restrict its project rather than relying on the
broad `default` project for shared installations.

## Read the example before applying

[hello.yaml](examples/children/hello.yaml) selects this repository, the existing
`helm/hello-chart`, and a relative
[values profile](examples/values-lab.yaml). Helm supplies manifests; Argo CD owns
the application lifecycle. `helm list` is not the authoritative list of Argo
CD-rendered Helm applications; CD is not running a normal Helm release install.

The [workload project](examples/project.yaml) permits this one source and the
`argo-hello-lab` destination, with Deployment, Service and ConfigMap kinds. It
permits no cluster-scoped resources. Namespaces must be created separately by the
lab operator; `CreateNamespace=true` is intentionally absent.

`targetRevision: main` makes the learning example easy to follow. For a controlled
release, choose a reviewed immutable commit or an explicit promotion process.
An image tag can move independently of Git; pinning the source revision alone
does not make a mutable image tag immutable. The current profile is render/schema
validated, not runtime/image-pull tested by this Argo lab.

## First synchronization

1. Use an explicit disposable context and verified release installation.
2. Create the namespaces and restricted project.
3. Use this public repository URL; no Git credentials are needed.
4. Create the child Application, refresh, inspect diff and manually sync.
5. Wait for sync and health, then check rollout and HTTP behavior independently.
6. Make a small reviewed desired-state change, observe drift, sync, then revert
   the desired change and record the recovered workload response.

Follow the [full runbook](lab-runbook.md),
[sync/recovery guide](sync-and-recovery.md) and [security guide](security.md).
Record actual reconciliation and recovery evidence before claiming a runtime pass.

## App-of-apps and ApplicationSet

[The parent](examples/parent.yaml) renders only the `children` directory. Its
[bootstrap project](examples/bootstrap-project.yaml) permits Application CRs in
`argocd-lab`; the child belongs to the separate workload project. Create both
projects first. Parent sync creates/updates child Applications; it is not proof
that their workloads are ready. Inspect child health directly unless you have
explicitly configured/tested Application health propagation.

App-of-apps gives a bootstrap source considerable authority. Review changes to
child `spec.project`, sources and destinations. An ApplicationSet can reduce
repetitive per-environment definitions using list/Git/cluster generators, but
its template and input repositories need the same ownership discipline.

Sources: [architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/),
[Application specification](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/),
[Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/),
[cluster bootstrapping](https://argo-cd.readthedocs.io/en/stable/operator-manual/cluster-bootstrapping/).
