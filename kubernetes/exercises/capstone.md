# Capstone · healthy Pods, broken Service

[Practice studio](README.md) · [Service station](04-services.md) · [Progress sheet](progress-template.md)

**Goal:** repair Service wiring using evidence, while the original application Pods
stay healthy. There are two independent faults. A single green signal is not enough.

## Choose how to practice

| Route | What you do | Evidence |
| --- | --- | --- |
| Diagnose manually | Use the hub's fresh namespace and scoped `k` function | Your prediction, API observations and recovered HTTP |
| Read the verifier | Follow its assertions before running anything | Understanding, not claimed runtime completion |
| Run the bounded verifier | Explicit owned kind context with the fixture image loaded | JSON report, actual HTTP failure/recovery and cleanup |

For manual work, first complete [shared setup](README.md#shared-setup-for-command-work).
Use only that namespace. This scenario does not change the Deployment or its probes.

## 1 · Establish the baseline

```bash
k rollout status deployment/hello --timeout=120s
k get pods -l app.kubernetes.io/name=devops-hello -o wide
k get endpointslices -l kubernetes.io/service-name=hello -o yaml
```

Record Pod UIDs, Ready conditions, the Service selector and its resolved target port.
What does each observation prove? Which one would still be true with a broken Service?

## 2 · Introduce two Service-only faults

```bash
k patch service hello --type=merge -p '{"spec":{"selector":{"app.kubernetes.io/name":"deliberate-no-match"},"ports":[{"name":"http","port":8080,"targetPort":8081,"protocol":"TCP"}]}}'
k get service hello -o yaml
k get pods -l app.kubernetes.io/name=devops-hello --show-labels
k get endpointslices -l kubernetes.io/service-name=hello -o yaml
```

Predict why the Pods remain Ready but the Service loses its backend addresses.
EndpointSlice/routing updates are asynchronous: observe convergence instead of
assuming a patch response means traffic has already changed.

<details>
<summary>Reveal the first diagnosis</summary>

The selector no longer matches `app.kubernetes.io/name=devops-hello` on the Pods.
The Service still has an IP and port, but its controller has no matching backend
addresses to publish. Readiness tests the Pod endpoint, not Service membership.
Fixing only the selector does not fix the second fault.

</details>

## 3 · Repair one layer at a time

<details>
<summary>Reveal the repair and remaining fault</summary>

```bash
k patch service hello --type=merge -p '{"spec":{"selector":{"app.kubernetes.io/name":"devops-hello"}}}'
k get endpointslices -l kubernetes.io/service-name=hello -o yaml
```

Ready addresses return, but their resolved port is still **8081**. The application
listens on **8080**. Ready endpoints alone do not prove the selected port serves HTTP.
Restore the original named target port:

```bash
k patch service hello --type=merge -p '{"spec":{"ports":[{"name":"http","port":8080,"targetPort":"http","protocol":"TCP"}]}}'
k get endpointslices -l kubernetes.io/service-name=hello -o yaml
```

Wait for the EndpointSlices to resolve `http` to **8080**, then test from the cluster:

```bash
k run capstone-http --image=busybox:1.37.0 --restart=Never \
  --overrides='{"spec":{"automountServiceAccountToken":false}}' \
  --command -- wget -T 3 -t 1 -qO- http://hello:8080/healthz
k wait --for=jsonpath='{.status.phase}'=Succeeded pod/capstone-http --timeout=90s
k logs capstone-http
k delete pod capstone-http
```

The expected body is exactly `ok`. If the first request races routing convergence,
inspect it, remove only this client Pod and retry after the observed endpoints
stabilize. Do not mark a failed request as success. Compare application Pod UIDs
with your baseline; Service-only repair does not require replacing them.

</details>

## 4 · Run the isolated verifier, optionally

The [verifier](verify_capstone.py) uses the same operations manifests and creates
its own unique namespace. It checks baseline HTTP, failed requests with no selected
backends, failed HTTP with ready endpoints on 8081, recovered HTTP on the named port,
unchanged Ready Pod UIDs and verified namespace deletion. Client Pods have bounded
wget timeouts and retries for routing convergence; unexpected outcomes fail the run.

```bash
python3 kubernetes/exercises/verify_capstone.py "$LAB_CONTEXT"
```

Requirements: the explicit owned `kind-*` context, kubectl, Python 3.10+ and the
`devops-hello:lab` image loaded on that cluster's nodes. The verifier uses the same
BusyBox client tag as the existing operations lab. It never creates a cluster,
switches a context, starts Docker or deletes a pre-existing namespace.

Evidence is written to `.lab-output/kubernetes-practice/summary.json`. On failure,
inspect the error and cleanup result. A successful exit requires both the scenario
and cleanup to pass. CI runs this verifier in its disposable kind environment;
the downloadable `kubernetes-capstone-evidence` artifact is kept for seven days.

## Acceptance and personal notes

| Check | Record your observation |
| --- | --- |
| Two healthy application Pods and baseline HTTP | |
| Bad selector → no backend addresses | |
| Correct selector + wrong port → ready endpoints, failed HTTP | |
| Named target port restored → exact `ok` response | |
| Original application Pod UIDs preserved | |
| Owned resources removed | |

Use the [personal sheet](progress-template.md) for predictions and explanations.
The manual route leaves its shared namespace for [hub cleanup](README.md#finish-with-owned-cleanup).
The isolated verifier cleans its separate namespace; it does not clean your manual
hub namespace. CI evidence and reading this solution do not mark personal practice complete.

Official references: [Services](https://kubernetes.io/docs/concepts/services-networking/service/),
[EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/),
[debugging Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/).
