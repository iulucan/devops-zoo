# Kubernetes practice studio

![Kubernetes practice studio: observe, reason, recover](assets/practice-studio.svg)

[Project guide](../README.md) · [Operations lab](../operations/README.md) ·
[Quick recall](quick-check.md) · [My Learning Progress](../../docs/progress/kubernetes.md)

[Capstone: healthy Pods, broken Service](capstone.md) · [Personal progress sheet](progress-template.md)

**50 core questions · 10 stations · explained answers · practical mini challenges**

Predict the answer before opening its explanation. Each station combines basic
terms, code interpretation, a bounded challenge and a diagnostic tip. Question-only
study requires no cluster. Introductory reference YAML is separate from the tested
operations fixture: do not apply this entire project recursively.

## Choose a route

| Route | Start here | Finish with |
| --- | --- | --- |
| Quick recall | [Ten short scenarios](quick-check.md) | Two topics to revisit |
| Guided study | Station 01; reveal answers after predicting | Explain the reason in your own words |
| Hands-on | Shared setup below, then a station mini challenge | Evidence and owned namespace cleanup |
| Diagnosis | [Service wiring capstone](capstone.md) | Failed HTTP, stepwise repair and verified recovery |

## Station map

| Station | Topic | Look for |
| --- | --- | --- |
| 01 | [Architecture](01-architecture.md) | API, etcd, scheduler, kubelet, CRI, contexts |
| 02 | [Pods](02-pods.md) | UID, phase, readiness, restart and ownership |
| 03 | [Controllers](03-controllers.md) | ReplicaSets, scale, rollout and desired state |
| 04 | [Services](04-services.md) | Selectors, ports, DNS and EndpointSlices |
| 05 | [Namespaces](05-namespaces.md) | Scope, labels and isolation boundaries |
| 06 | [Configuration](06-configuration.md) | ConfigMaps, Secrets and update behavior |
| 07 | [Storage](07-storage.md) | emptyDir, PVC/PV, binding and reclaim |
| 08 | [Health and resources](08-health-and-resources.md) | Probes, scheduling, requests and limits |
| 09 | [Security](09-security.md) | RBAC, tokens, runtime settings and admission |
| 10 | [Troubleshooting](10-troubleshooting.md) | Events, image errors, wiring and removed APIs |

## Shared setup for command work

Use an **owned disposable kind cluster**, Bash, kubectl and the operations image.
Do not switch the default kubeconfig context or start someone else's cluster.
Inspect `kubectl config get-contexts` and select the intended context explicitly.
These instructions run from the repository root in one Bash session.

If your owned kind cluster already exists and its Docker Engine is running,
build and load the tested fixture first (replace the cluster name):

```bash
docker build -t devops-hello:lab docker/labs/multi-stage-builds
kind load docker-image devops-hello:lab --name YOUR-OWNED-LAB
```

The operations manifest uses `imagePullPolicy: Never`. The image must be loaded
on the lab nodes. Cluster creation/deletion, when needed, belongs to the
[operations setup](../operations/README.md), not these station commands.

Replace the context below with that cluster's actual `kind-*` context:

```bash
export LAB_CONTEXT="kind-YOUR-OWNED-LAB"
export K8S_PRACTICE_NS="k8s01-$(date +%s)-$$"

k() {
  if [[ "${LAB_CONTEXT:-}" != kind-* || -z "${K8S_PRACTICE_OWNED:-}" ||
        "$K8S_PRACTICE_OWNED" != "${K8S_PRACTICE_NS:-}" ||
        "${K8S_PRACTICE_CONTEXT:-}" != "$LAB_CONTEXT" ]]; then
    printf '%s\n' 'Run shared setup successfully in your owned kind context first.' >&2
    return 2
  fi
  kubectl --context "$LAB_CONTEXT" --namespace "$K8S_PRACTICE_NS" "$@"
}

practice_setup() {
  [[ "${LAB_CONTEXT:-}" == kind-* ]] || return 2
  unset K8S_PRACTICE_OWNED K8S_PRACTICE_CONTEXT
  kubectl --context "$LAB_CONTEXT" create namespace "$K8S_PRACTICE_NS" || return
  export K8S_PRACTICE_OWNED="$K8S_PRACTICE_NS"
  export K8S_PRACTICE_CONTEXT="$LAB_CONTEXT"
  k apply -f kubernetes/operations/deployment.yaml \
    -f kubernetes/operations/service.yaml || return
  k rollout status deployment/hello --timeout=120s
}
practice_setup
```

If setup fails after namespace creation, diagnose and clean up the owned namespace;
do not claim a completed station. Do not reuse a namespace from another exercise.
The context prefix is a guardrail, not proof of authorization or ownership.

## Score your understanding

<details>
<summary>How the 0–2 rubric works</summary>

- **0:** could not explain the answer.
- **1:** partly explained it, with a hint or correction.
- **2:** independently explained the answer and its reason.
- **Unassessed:** leave it blank/`null`; this is different from zero.

Each station has five core questions: **10 points**. Ten stations give **100 points**.
Always record question coverage alongside points. Quick recall does not add points.
Command work has its own status: **not run → observed → reproduced independently**.
Reading a solution or a green CI run does not complete a personal exercise.

</details>

## Finish with owned cleanup

Station commands leave the shared Deployment/Service for the next station.
The controller exercise restores two replicas, the namespace exercise removes its
metadata label, and the ConfigMap exercise deletes its own object. Everything
else is inspection. Remove the namespace only when the ownership variable matches:

```bash
if [[ "${LAB_CONTEXT:-}" == kind-* && -n "${K8S_PRACTICE_OWNED:-}" &&
      "$K8S_PRACTICE_OWNED" == "${K8S_PRACTICE_NS:-}" &&
      "${K8S_PRACTICE_CONTEXT:-}" == "$LAB_CONTEXT" ]]; then
  kubectl --context "$LAB_CONTEXT" delete namespace "$K8S_PRACTICE_OWNED" \
    --wait=true --timeout=90s && unset K8S_PRACTICE_OWNED K8S_PRACTICE_NS K8S_PRACTICE_CONTEXT
fi
```

This does not delete a cluster, image or unrelated namespace. If you created a
cluster separately, follow its own cleanup after this namespace is gone.

## Evidence and current terminology

Official references are linked per station and were checked for this workbook on
2026-11-07. Use current API discovery rather than assuming every old example works.
Dockershim removal does not remove Docker-built images; PodSecurityPolicy was
removed; legacy Endpoints is deprecated, so the diagnostics use EndpointSlices.

The existing CI operations lab checks healthy HTTP, scaling, replacement and
namespace cleanup. It does not automatically grade these 50 questions or execute
all ten manual mini challenges. Record only your own actual observations.
