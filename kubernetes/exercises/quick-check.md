# Kubernetes · quick recall

[Practice studio](README.md) · [Operations lab](../operations/README.md)

Ten unscored prompts for a short revision round. Predict, reveal, then choose two stations to revisit.

## 01 · kubectl create returned success, but no Pod is Ready. Is the application available?

<details>
<summary>Reveal and revise</summary>

No. The API accepted state; scheduling, image preparation, startup and readiness still need observation.

Revisit [Station 01](01-architecture.md).

</details>

## 02 · A managed Pod has restartCount 2. Is that proof of two replacement Pods?

<details>
<summary>Reveal and revise</summary>

No. Restart count is about container restarts within a Pod. Use Pod UIDs to identify replacement.

Revisit [Station 02](02-pods.md).

</details>

## 03 · Scale hello to three, then apply its original replicas: 2 manifest. What intent wins?

<details>
<summary>Reveal and revise</summary>

The manifest can restore two; keep imperative changes aligned with declared state and field ownership.

Revisit [Station 03](03-controllers.md).

</details>

## 04 · Service ClusterIP exists, Pods are Ready, but its selector matches nothing. What should you inspect?

<details>
<summary>Reveal and revise</summary>

Pod labels and the Service selector, then the associated EndpointSlices. IP allocation does not prove a backend.

Revisit [Station 04](04-services.md).

</details>

## 05 · A Deployment metadata label is added. Will its Pods inherit it?

<details>
<summary>Reveal and revise</summary>

No. Pod labels come from the template. A metadata-only change is different from a Pod-template rollout.

Revisit [Station 05](05-namespaces.md).

</details>

## 06 · A ConfigMap value changes. Will existing environment variables refresh automatically?

<details>
<summary>Reveal and revise</summary>

No. Existing container environment values remain unchanged. Plan a rollout and verify the application reads that variable.

Revisit [Station 06](06-configuration.md).

</details>

## 07 · A Pod with emptyDir is replaced. Should its files still exist?

<details>
<summary>Reveal and revise</summary>

No. emptyDir belongs to the old Pod lifetime. A PVC has a different lifecycle and reclaim policy.

Revisit [Station 07](07-storage.md).

</details>

## 08 · The readiness probe fails once. Must the process restart?

<details>
<summary>Reveal and revise</summary>

No. Readiness affects traffic eligibility. Restart behavior is associated with liveness/startup failures and their thresholds.

Revisit [Station 08](08-health-and-resources.md).

</details>

## 09 · The container is non-root. Can the user running kubectl still have cluster-admin?

<details>
<summary>Reveal and revise</summary>

Yes. Runtime UID and client API authorization are separate. Inspect each identity and permission layer.

Revisit [Station 09](09-security.md).

</details>

## 10 · An old tutorial uses PodSecurityPolicy. Should you re-enable its API?

<details>
<summary>Reveal and revise</summary>

No. It was removed in v1.25. Use supported admission/policy mechanisms and the current migration guide.

Revisit [Station 10](10-troubleshooting.md).

</details>
