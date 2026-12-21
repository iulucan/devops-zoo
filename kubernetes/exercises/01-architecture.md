# 01 · Architecture and API thinking

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Trace a request through the API and reconciliation loop.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-01.1 · Does kubectl run containers directly on a node?

<details>
<summary>Reveal explained answer</summary>

No. It sends API requests using a context and credentials. The API server admits and stores desired state; controllers, the scheduler and kubelets coordinate the work. A successful create response does not prove that a workload is already running.

</details>

### K01-01.2 · Which component picks a node, and which starts the containers?

<details>
<summary>Reveal explained answer</summary>

The scheduler selects a node for an unscheduled Pod. The kubelet on that node asks the container runtime, through CRI, to run its containers. Controllers reconcile objects; they do not replace the scheduler or runtime.

</details>

### K01-01.3 · What is stored in etcd: application database rows or Kubernetes state?

<details>
<summary>Reveal explained answer</summary>

etcd backs Kubernetes API state and configuration. It is not an automatic backup of application data in a database or volume. Cluster recovery and application-data recovery require separate plans.

</details>

### K01-01.4 · What does a kubeconfig context select?

<details>
<summary>Reveal explained answer</summary>

It combines a cluster, a user and an optional default namespace. A context name is a local configuration label, not proof that a cluster is disposable. Pass an explicit context and namespace; inspect their meaning before writes.

</details>

### K01-01.5 · Kubernetes removed dockershim. Can it still run Docker-built OCI images?

<details>
<summary>Reveal explained answer</summary>

Yes. Dockershim was removed in Kubernetes 1.24; that removed the in-tree Docker Engine integration, not OCI image support. CRI-compatible runtimes such as containerd can run suitable Docker-built images. Do not confuse Docker CLI, Engine, CRI and image format.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k api-resources --api-group=apps
k explain deployment.spec.replicas
k get deployment hello -o jsonpath='{.spec.replicas}{" desired; "}{.status.readyReplicas}{" ready\n"}'
```

<details>
<summary>Expected observation and cleanup</summary>

Find which API group owns Deployment. Explain why desired replicas and ready replicas can differ during startup or failure. These reads do not create extra resources.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Use `kubectl explain` for field meaning and `api-resources` for discovery before copying old API versions.

## Official references

- [Architecture](https://kubernetes.io/docs/concepts/architecture/)
- [Cri](https://kubernetes.io/docs/concepts/containers/cri/)
- [Dockershim removal FAQ](https://kubernetes.io/blog/2022/02/17/dockershim-faq/)

[Hub](README.md) · [Station 02 →](02-pods.md)
