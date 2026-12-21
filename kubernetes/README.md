# Kubernetes fundamentals practice

Small manifests for the core Kubernetes objects: pods, replicasets,
deployments, services and namespaces.

For a tested end-to-end exercise using the sample Docker image, see the
[operations lab](operations/README.md). It adds HTTP probes, ClusterIP access,
scaling, Pod replacement, and disposable namespace checks in CI.

**[Question-and-answer practice studio](exercises/README.md)** — 50 explained questions,
ten topic stations, mini challenges and a quick recall round. Track your own
assessment in [Kubernetes learning progress](../docs/progress/kubernetes.md).

## Content index and verification scope

| Folder / example | Purpose | Scope |
| --- | --- | --- |
| `pods/nginx-frontend.yaml` | Bare Pod with frontend labels | Object-shape/label reference |
| `pods/nginx-myapp.yaml` | Bare Pod matching `app: myapp` | Selector reference |
| `pods/postgres-reference.yaml` | Minimal database Pod shape | Incomplete startup configuration; reference only |
| `replicasets/` | Replica ownership and selector matching | Reference manifests |
| `deployments/` + `services/` | Three replicas behind a NodePort | Manual namespace exercise below |
| `namespaces/` | Explicit dev/staging boundaries | Manual exercise |
| [operations](operations/README.md) | Probes, Service HTTP, scaling and replacement | Dedicated runtime CI |

The introductory manifests retain floating image tags and the Postgres shape
omits initialization credentials. They are not a fully configured application
bundle. Use the operations lab for a tested flow. Do not apply the whole project
recursively: bare Pods, ReplicaSets and Deployments reuse selectors and can overlap.
Choose one exercise in an owned disposable namespace.

## Prerequisites and cleanup

Run manual examples from this project folder with `LAB_CONTEXT` set to an owned
disposable cluster. Inspect existing `dev`/`staging` namespaces before creating
or deleting them; use fresh namespace names if either is already in use.

## Namespace isolation exercise

The same deployment and service manifests are applied to two namespaces.
Identical resource names do not collide because each namespace has its own
scope.

```bash
: "${LAB_CONTEXT:?Set the explicit disposable lab context}"
kubectl --context "$LAB_CONTEXT" apply -f namespaces/
kubectl --context "$LAB_CONTEXT" apply -n dev -f deployments/deployment.yaml -f services/service-definition.yaml
kubectl --context "$LAB_CONTEXT" apply -n staging -f deployments/deployment.yaml
```

Observe the isolation:

```bash
kubectl --context "$LAB_CONTEXT" get pods -n dev          # 3 myapp pods
kubectl --context "$LAB_CONTEXT" get pods -n staging      # separate set of 3 myapp pods
kubectl --context "$LAB_CONTEXT" get svc -n dev           # myapp-service exists here
kubectl --context "$LAB_CONTEXT" get svc -n staging       # no service: namespaces are independent
kubectl --context "$LAB_CONTEXT" delete ns staging        # removes everything inside it, dev is untouched
```

Note: the service uses a fixed `nodePort` (30004). NodePorts are cluster-wide,
so the same service cannot be applied to two namespaces at once.

After the exercise, remove the remaining `dev` namespace only if this exercise
created it. The operations lab has its own scoped cleanup; do not reuse these
manual cleanup commands against unrelated namespaces.

[Project catalogue](../PROJECT_INDEX.md) · [All files](../docs/structure/file-index.md)
