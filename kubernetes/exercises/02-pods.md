# 02 · Pods and lifecycle

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Separate a Pod replacement from a container restart.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-02.1 · Why is a Pod more than an image?

<details>
<summary>Reveal explained answer</summary>

It is Kubernetes’ scheduling unit, with one or more containers, shared network identity and declared volumes. An image is only one input. Containers in one Pod share the Pod IP and can communicate through localhost; different Pods do not share localhost.

</details>

### K01-02.2 · Does phase Running mean the application is Ready?

<details>
<summary>Reveal explained answer</summary>

No. Running means the Pod has been bound and at least one container is running or starting/restarting. Readiness is represented by conditions and probes. Read the Ready condition, container statuses and events together.

</details>

### K01-02.3 · Is CrashLoopBackOff a Pod phase?

<details>
<summary>Reveal explained answer</summary>

No. It describes a container waiting state with restart backoff, often displayed by kubectl in the STATUS column. Pod phases include Pending, Running, Succeeded, Failed and Unknown. Inspect the terminated reason, exit code and previous logs.

</details>

### K01-02.4 · Will deleting a bare Pod recreate it?

<details>
<summary>Reveal explained answer</summary>

Not through a workload controller if it truly has no controlling owner. A Deployment-managed Pod is replaced by its ReplicaSet/controller chain. Inspect ownerReferences before assuming self-healing. A replacement has a new UID.

</details>

### K01-02.5 · Why can kubectl exec fail while logs still work?

<details>
<summary>Reveal explained answer</summary>

Exec needs a running container and an executable present in its image. An exited container cannot accept exec. A minimal Go image may contain no shell. Use logs and describe before assuming `/bin/sh` exists; previous logs require a prior terminated container instance.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k get pods -l app.kubernetes.io/name=devops-hello -o wide
k get pods -l app.kubernetes.io/name=devops-hello \
  -o jsonpath='{range .items[*]}{.metadata.name}{" UID="}{.metadata.uid}{" owner="}{.metadata.ownerReferences[0].kind}{"\n"}{end}'
```

<details>
<summary>Expected observation and cleanup</summary>

Identify each Pod UID and its ReplicaSet owner without deleting it. Explain which identifier would change after a replacement and what restartCount measures instead.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Use `kubectl logs POD -c CONTAINER --previous` only when a previous container instance exists; logs may otherwise be unavailable.

## Official references

- [Pods](https://kubernetes.io/docs/concepts/workloads/pods/)
- [Pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

[← Station 01](01-architecture.md) · [Hub](README.md) · [Station 03 →](03-controllers.md)
