# 03 · Deployments and reconciliation

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Predict scaling, rollout and ownership behavior.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-03.1 · Why put a stateless service in a Deployment?

<details>
<summary>Reveal explained answer</summary>

A Deployment manages ReplicaSets and rollout intent. The ReplicaSet maintains the selected Pod count. This supports replacement, scaling and updates. It does not turn local container files into persistent application storage.

</details>

### K01-03.2 · Does scaling from two to three replicas create a new rollout revision?

<details>
<summary>Reveal explained answer</summary>

A scale operation changes the desired replica count. Deployment revisions are created when the Pod template changes, not merely because replicas change. Do not expect rollout undo to be a general rollback of every field.

</details>

### K01-03.3 · What happens if you delete one managed Pod while desired replicas remain three?

<details>
<summary>Reveal explained answer</summary>

The controller observes fewer active Pods than desired and creates a replacement, subject to scheduling and runtime constraints. Kubernetes reconciles asynchronously; a create/delete response is not immediate readiness evidence.

</details>

### K01-03.4 · What does apply of the original operations deployment do after an imperative scale?

<details>
<summary>Reveal explained answer</summary>

The supplied manifest declares replicas: 2. Applying it can restore that desired value, depending on field management. Keep the declared source of truth aligned with intentional scaling; avoid competing manual changes and GitOps reconciliation.

</details>

### K01-03.5 · Why should unrelated controllers not share a selector?

<details>
<summary>Reveal explained answer</summary>

Overlapping selectors make ownership and intended membership ambiguous. Deployment selectors also have immutability constraints. Use a coherent stable selector and matching Pod-template labels; do not “fix” a Service selector by changing a Deployment’s immutable selector.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k scale deployment/hello --replicas=3
k rollout status deployment/hello --timeout=120s
k get deployment hello -o jsonpath='{.spec.replicas}{" desired; "}{.status.readyReplicas}{" ready\n"}'
k scale deployment/hello --replicas=2
k rollout status deployment/hello --timeout=120s
```

<details>
<summary>Expected observation and cleanup</summary>

Observe three ready replicas, then restore two. The shared namespace owns this Deployment. If scheduling blocks the third Pod, inspect events and resource requests instead of claiming success.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Use rollout status to wait for reconciliation; record the observed ready count rather than taking a fixed sleep as proof.

## Official references

- [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Replicaset](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/)

[← Station 02](02-pods.md) · [Hub](README.md) · [Station 04 →](04-services.md)
