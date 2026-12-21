# Probes, scaling, self-healing, and namespaces

## Learning goal

Run the Docker exercise as a Kubernetes Deployment and observe the controller
maintaining the requested state. The lab uses the same resource names in two
namespaces, checks HTTP through each Service, scales one copy, and deletes a Pod
to verify replacement.

## Manifests

| Resource | Purpose |
|---|---|
| Deployment `hello` | Two replicas of `devops-hello:lab` with resource budgets and HTTP probes |
| Service `hello` | ClusterIP port 8080 forwards to the container's named `http` port |

The Pod uses a non-root UID/GID, a read-only filesystem, dropped capabilities,
and the runtime default seccomp profile. It does not mount a service-account
token. The application does not require Kubernetes API access or filesystem writes.

`imagePullPolicy: Never` is intentional: load the locally built image into kind
before deploying. It prevents an unrelated registry image with the same name
from being used. Use a registry reference and an appropriate pull policy for a
different deployment workflow.

## Run the complete lab

Prerequisites: Docker running, kind, kubectl, and Python 3. Run from the repo root:

```bash
docker build -t devops-hello:lab docker/labs/multi-stage-builds
kind create cluster --name kubernetes-learning
kind load docker-image devops-hello:lab --name kubernetes-learning
bash kubernetes/operations/test_runtime.sh kind-kubernetes-learning
kind delete cluster --name kubernetes-learning
```

The script requires an explicit kind context and creates two fresh namespaces.
It cleans up only namespaces it successfully created, including on failure.
Delete the disposable cluster after the script finishes, including if it fails.

## What to observe

1. Both namespaces contain separate Deployments and Services named `hello`.
   Their Deployment UIDs differ and each Service answers `/healthz`.
2. Scaling the development copy to three replicas leaves staging at two.
3. Deleting one development Pod causes the controller to create a replacement.
   The test checks that the old UID is gone and three Pods become Ready again.

A startup probe allows the process time to initialize before other probes
take effect. Readiness determines whether a Pod is available for Service
traffic; liveness can cause a failed container to restart. Here all three use
the small application's `/healthz` endpoint. This lab verifies healthy startup
and readiness; deliberate probe failures are a follow-up exercise. See the
official [probe guide](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).

Deleting a Pod does not change the Deployment's desired replica count. The
Deployment/ReplicaSet controllers reconcile that difference. A replacement has
a new UID; it is not the old Pod restarting. See
[Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/).

Namespaces separate resource scope and names. They do not block cross-namespace
network traffic by themselves. This exercise does not claim network isolation;
that requires appropriate policies and a network implementation that enforces
them. See [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/)
and [Services](https://kubernetes.io/docs/concepts/services-networking/service/).

## Validation and diagnosis

The [practice studio](../exercises/README.md) adds explained questions and mini
challenges. Its [Service wiring capstone](../exercises/capstone.md) deliberately
breaks a selector and target port while keeping the original Pods healthy. The
same CI job runs that isolated verifier after this operations lab, with a separate
owned namespace and `kubernetes-capstone-evidence` HTTP/cleanup artifact. These
two runtime scenarios do not automatically complete a learner's personal worksheet.

```bash
python3 -m pip install -r kubernetes/operations/requirements-test.txt
python3 kubernetes/operations/test_manifests.py
```

The static tests check selector/label agreement, named port references, probe
routes, and caller-selected namespaces. Existing CI validates schema with
kubeconform. The `Kubernetes operations lab` workflow builds the tested image,
loads it into kind, and runs the runtime assertions. Its output is retained as
`kubernetes-runtime-evidence` for seven days.

On failure, inspect events and Pod status printed before cleanup. `ErrImageNeverPull`
usually means the image was not loaded into the selected cluster. A Service
with no ready backends warrants checking selectors and readiness. Resource
requests that exceed node capacity can leave Pods Pending. These checks provide
CI-cluster evidence; local execution is a separate practice opportunity.
