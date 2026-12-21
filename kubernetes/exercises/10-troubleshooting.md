# 10 · Diagnosis and current APIs

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Build a short chain of evidence before changing anything.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-10.1 · How do Pending and ImagePullBackOff suggest different next checks?

<details>
<summary>Reveal explained answer</summary>

Pending can involve scheduling, admission or container preparation. Read events for insufficient capacity, PVC binding or other causes. ImagePullBackOff indicates image-pull retries; check the actual reference, registry access and credentials without exposing them.

</details>

### K01-10.2 · Why does ErrImageNeverPull appear with the operations fixture?

<details>
<summary>Reveal explained answer</summary>

Its imagePullPolicy is Never, intentionally requiring the image to be present on the selected node. Build and load devops-hello:lab into the owned kind cluster first. Do not hide the setup error by pulling an unrelated public image with a similar name.

</details>

### K01-10.3 · Healthy Pods but no Service HTTP: what is the diagnostic order?

<details>
<summary>Reveal explained answer</summary>

Confirm the namespace, Pod readiness and application port; then compare the Service selector with Pod labels, inspect EndpointSlices and resolved backend ports, and test from the intended client location. Healthy Pods do not prove the Service wiring is correct.

</details>

### K01-10.4 · What does kubectl diff tell you, and why can exit 1 be normal?

<details>
<summary>Reveal explained answer</summary>

It compares the proposed configuration against live state. Exit 0 means no differences, 1 means differences, and values above 1 indicate an error. Automation must distinguish these outcomes rather than treating every nonzero status as the same failure.

</details>

### K01-10.5 · Why do old beta manifests fail on a current API server?

<details>
<summary>Reveal explained answer</summary>

Removed API versions are no longer served. Discover actual APIs and consult the official migration guide. For these examples use apps/v1 Deployments and discovery.k8s.io/v1 EndpointSlices. Deprecation, removal and an optional addon being absent are different conditions.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k get deployment,replicaset,pods,service
k get events --sort-by=.metadata.creationTimestamp
k describe deployment hello
k get endpointslices -l kubernetes.io/service-name=hello
```

<details>
<summary>Expected observation and cleanup</summary>

Record one hypothesis and the smallest observation that could disprove it. Identify where you would look for a scheduling event versus a Service selector mismatch. Do not infer that the absent shell or metrics API is itself an application failure.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Capture relevant conditions, reasons and small log excerpts. Whole kubeconfig files and Secret dumps are not diagnostic evidence to publish.

## Official references

- [Debug application](https://kubernetes.io/docs/tasks/debug/debug-application/)
- [Kubectl_diff](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_diff/)
- [Deprecation guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)

[← Station 09](09-security.md) · [Hub](README.md)
