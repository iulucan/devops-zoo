# 08 · Probes, requests and limits

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Read health and resource signals with their different meanings.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-08.1 · How do startup, readiness and liveness probes differ?

<details>
<summary>Reveal explained answer</summary>

A startup probe gates readiness/liveness checks until initialization succeeds. Readiness determines whether normal Service traffic should reach a Pod; failure alone does not restart the container. Liveness failure can restart it according to restart behavior.

</details>

### K01-08.2 · Should liveness fail whenever a downstream database is briefly unavailable?

<details>
<summary>Reveal explained answer</summary>

Usually that risks restart cascades without repairing the dependency. Use liveness for conditions a restart can fix and readiness for the ability to serve appropriate traffic. Choose thresholds from observed startup/failure behavior, not copied defaults.

</details>

### K01-08.3 · What do CPU request 25m and limit 250m mean?

<details>
<summary>Reveal explained answer</summary>

They are 0.025 and 0.25 CPU units. Requests participate in scheduling and resource allocation; a CPU limit is enforced through throttling. A request is not a promise of unrestricted burst capacity, and a CPU limit is not a memory limit.

</details>

### K01-08.4 · Can 64Mi and 64M be treated as equal?

<details>
<summary>Reveal explained answer</summary>

No. Mi uses binary units, M decimal units. Memory limits can lead to OOM termination when exceeded; inspect the reason and events. An exit code by itself does not fully establish why the process was killed.

</details>

### K01-08.5 · Does kubectl top always work on a new kind cluster?

<details>
<summary>Reveal explained answer</summary>

No. It needs a resource metrics API provider such as metrics-server. Missing metrics are not proof that a Pod uses no resources. This workbook uses declared settings and observable state without installing a cluster-wide metrics stack.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k get deployment hello -o jsonpath='{.spec.template.spec.containers[0].resources}{"\n"}'
k get deployment hello -o jsonpath='{.spec.template.spec.containers[0].readinessProbe}{"\n"}'
k get pods -l app.kubernetes.io/name=devops-hello
```

<details>
<summary>Expected observation and cleanup</summary>

Find the actual CPU/memory budgets and readiness path/port. Explain why a healthy local endpoint cannot alone prove Service selector correctness. Do not deliberately break probes in the shared station setup.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Keep port names coherent across container declarations, probes and Service targetPort. The capstone isolates Service wiring failures from application health.

## Official references

- [Configure liveness readiness startup probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Manage resources containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

[← Station 07](07-storage.md) · [Hub](README.md) · [Station 09 →](09-security.md)
