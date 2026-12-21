# Install, test, upgrade, and rollback

## Learning goal

Verify a running release rather than stopping at rendered YAML. The lab checks
the Deployment, Service, ConfigMap, Secret reference, and release history together.
It runs in a disposable kind cluster in GitHub Actions and can be repeated locally.

## Run the lab

Install Docker, kind, kubectl, Helm 4.2.4, and Python 3. Start Docker first.
Use a new kind cluster for this exercise:

```bash
kind create cluster --name helm-learning
bash helm/scripts/test_release_lifecycle.sh kind-helm-learning
kind delete cluster --name helm-learning
```

The script requires an explicit `kind-*` context, uses that context on each
Kubernetes operation, and creates a fresh namespace. It does not change the
global kubectl context. Its exit trap removes the release and namespace on
success or failure. Cluster deletion remains the caller's responsibility.

The [kind quick start](https://kind.sigs.k8s.io/docs/user/quick-start/) covers
installation and creating disposable clusters.

## What each step proves

| Step | Action | Assertion |
|---|---|---|
| Install | `helm upgrade --install` with dev values | Deployment ready; initial config and dummy Secret injected |
| Test | `helm test` | A separate Pod reaches the application through the Service |
| Upgrade | Two replicas and changed config | Both replicas ready; environment value and checksum changed |
| Rollback | `helm rollback RELEASE 1` | One replica and original config/checksum restored |
| History | `helm history -o json` | Revision 3 exists and is deployed after rollback |
| Uninstall | `helm uninstall` | Release Deployment removed |

An upgrade creates revision 2. Rolling back to revision 1 creates revision 3;
it does not delete release history or rewind the revision number. The script
supplies the full intended override set on each upgrade to keep the experiment
reproducible.

See the official [upgrade](https://helm.sh/docs/helm/helm_upgrade/) and
[rollback](https://helm.sh/docs/helm/helm_rollback/) command references.

## The HTTP chart test

`templates/tests/test-connection.yaml` is a Pod with `helm.sh/hook: test`.
It uses BusyBox wget against the Service DNS name and configured Service port.
A zero exit status means the HTTP request succeeded. It exercises in-cluster
DNS, Service selection, port routing, and an application response.

The hook keeps its result until the next test or namespace cleanup. The
`before-hook-creation` policy removes the previous hook before another run.
The lifecycle lab runs the test after install, upgrade, and rollback. See
[Helm chart tests](https://helm.sh/docs/topics/chart_tests/) and
[`helm test`](https://helm.sh/docs/helm/helm_test/).

## Evidence and diagnosis

The `Helm runtime lab` workflow records the command output as the
`helm-lifecycle-evidence` artifact for seven days. A passing run establishes
that these assertions worked in the CI cluster. It does not establish
production readiness or a successful deployment on your laptop.

On failure, the script prints Pod/Service/Deployment status, events, and Helm
history before cleanup. Look for image-pull errors, insufficient resources,
missing Secrets, probe failures, and mismatched Service ports. Fix the cause
and rerun the PR checks before merging.

Use only disposable data in this lab. Helm rollback restores Kubernetes
release configuration; it does not restore an external database or undo data
migrations.
