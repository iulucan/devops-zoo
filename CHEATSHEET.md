# DevOps Cheat Sheet

Personal recap notes from DevOps training sessions. Updated as I learn new commands/tricks.

## Find it quickly

| Need | Reference |
|---|---|
| Linux terminal, files, permissions, processes and package commands | [Linux commands](linux/reference/commands.md) |
| Linux automation, release rollback, SSH and incident diagnosis | [Operations runbook](linux/devops/guides/runbook.md) |
| Docker CLI, Compose and troubleshooting | [Docker commands](docker/reference/commands.md) · [Q&A practice](docker/exercises/README.md) |
| Docker/Kubernetes compatibility and retired features | [Current status](docker/reference/current-status.md) |
| Argo CD concepts, sync, drift, rollback | [Argo CD](docs/quick-reference/argo-cd.md) · [live lab diagnosis](argo/argocd/runtime/troubleshooting.md) |
| Argo Workflows DAG, parameters, logs, RBAC | [Argo Workflows](docs/quick-reference/argo-workflows.md) |
| Go commands, language basics, HTTP/testing | [Go for DevOps](docs/quick-reference/go.md) |
| Terraform HCL, plan/apply, state, variables and locking | [Terraform](docs/quick-reference/terraform.md) |
| Jenkinsfile, agents, stages, JUnit and artifacts | [Jenkins](docs/quick-reference/jenkins.md) |
| Ansible inventory, roles, variables, check mode and handlers | [Ansible](docs/quick-reference/ansible.md) |
| Prometheus, PromQL, Grafana dashboards and alerts | [Monitoring](docs/quick-reference/monitoring.md) |
| PromQL selectors, rate/increase, aggregation and p95 | [PromQL](docs/quick-reference/promql.md) |
| Run PromQL and compare healthy/down/recovered results | [Live workbook](monitoring/docs/promql-workbook.md) |
| Ready-made Grafana dashboards and ID/JSON import | [Dashboard guide](docs/quick-reference/grafana-dashboards.md) |
| Centreon hosts, services, pollers and troubleshooting | [Centreon](docs/quick-reference/centreon.md) |
| GitHub/Actions events, reuse, artifacts and diagnosis | [Actions cheat sheet](github-actions/docs/commands.md) |
| Argo CD and Workflows concepts, examples and operations | [Argo learning hub](argo/README.md) · [commands](argo/docs/commands.md) |
| Git, Docker, Kubernetes, Helm commands | Continue below |

## Environment

```bash
open -a Docker              # launch Docker Desktop from the terminal
docker version               # check client + server (daemon) versions
docker ps                    # list running containers
```

## GitHub CLI (gh) — multi-account

```bash
gh auth status                        # list logged-in accounts, show which is active
gh auth switch --user <username>      # switch active account (before creating/pushing repos)
gh auth setup-git                     # sync gh's active account into git's credential helper
                                       # fixes "remote: Repository not found" caused by a stale
                                       # cached token (e.g. macOS Keychain) for the wrong account
```

## Starting a repo the safe way

```bash
cd /path/to/project          # ALWAYS check pwd before `git init` — running it in $HOME
pwd                          # by accident turns your entire home directory into a repo.
git init
```

Recovering from an accidental `git init` in the wrong folder (safe only if 0 commits exist):

```bash
git -C ~ rev-list --all --count   # confirm 0 commits before removing anything
rm -rf ~/.git                     # removes git tracking only, not the actual files
```

## .gitignore essentials

```
.DS_Store        # macOS metadata junk
.vscode/         # personal editor settings
*.pdf *.png *.jpg  # large binaries that don't belong in a code repo
```

## Local commit flow

```bash
git add .                     # stage changes
git status                    # sanity check what's staged (and what's correctly ignored)
git commit -m "message"       # save a snapshot to local history
git log --oneline             # view history
```

## Connecting to GitHub

```bash
gh repo create <name> --private --description "..."   # create the remote repo
git remote add origin <url>                            # link local repo to remote, named "origin"
git remote -v                                          # verify the link (fetch + push URLs)
git push -u origin main   # push + set upstream (after this, plain `git push` is enough)
```

## Renaming master -> main

```bash
git branch -m master main                 # rename current branch (safe: won't overwrite existing)
git push -u origin main                   # push new branch name, set upstream
gh repo edit <owner>/<repo> --default-branch main   # GitHub won't let you delete the old
                                                      # default branch until a new one is set
git push origin --delete master           # remove the stale branch from GitHub
git branch -a                             # confirm only main remains
```

## Notes to self

- `-m` vs `-M` on `git branch`: `-m` refuses to overwrite an existing branch name (safer),
  `-M` forces it. Use `-m` unless you specifically want to overwrite.
- `git remote add origin ...` only tells git *where* to push. It does nothing to *what* gets
  pushed — that's `git add` + `git commit`. The two are independent steps.
- A repo can exist on GitHub before or after the first local commit — order doesn't matter,
  as long as `git remote add origin` points to the right URL before `git push`.

## Kubernetes (minikube or Colima)

```bash
minikube start --driver=docker        # spin up a local single-node cluster inside Docker
minikube status                       # is the cluster up?

# Colima alternative — starts a cluster without a separate minikube install
colima start --kubernetes
colima status

kubectl config get-contexts           # confirm which cluster kubectl is pointed at (colima vs minikube)
kubectl get nodes                     # confirm kubectl is talking to the right cluster
```

### create vs apply

- `kubectl create -f file.yaml` — imperative, errors with `AlreadyExists` if the object exists.
- `kubectl apply -f file.yaml`  — declarative, creates if missing, updates if changed,
  does nothing (`unchanged`) if identical. Idempotent — safe to re-run. Default choice.
- `-f` can point at a single file, be repeated (`-f a.yaml -f b.yaml`), or point at a whole
  directory (`kubectl apply -f pods/` applies every yaml file inside it).

### Pods vs Deployments

- A bare `Pod` has no controller watching it. `kubectl delete pod X` → gone forever.
- A `Deployment` creates a `ReplicaSet`, which creates and *watches* Pods. Delete a
  Deployment-managed pod and the ReplicaSet notices the mismatch (desired vs actual count)
  and recreates it within seconds — same ReplicaSet hash, new random suffix.
- Deployment lives in the `apps/v1` API group, not `v1` (`v1` is only the "core" group:
  Pod, Service, ConfigMap, etc). `no matches for kind "Deployment" in version "v1"` means
  this exact mistake — fix the `apiVersion` line.

```bash
kubectl get deployments             # DESIRED vs CURRENT vs READY counts
kubectl get replicasets             # the layer between Deployment and Pod
kubectl scale deployment vote --replicas=3   # imperative resize (cluster only, file untouched)
kubectl edit deployment vote                 # opens the LIVE object in $EDITOR, saves = applies
```

**Drift warning:** `scale` and `edit` change the cluster but never touch the YAML file on
disk. If someone later runs `kubectl apply -f vote-deployment.yaml` with the old `replicas: 1`
still in it, the cluster silently reverts. Rule: the YAML file is the source of truth — change
the file, `apply` it, commit it. Don't hand-edit the live cluster and forget to update the file.

### Services — why Pod IPs aren't enough

- Pod IPs live on the internal pod network — unreachable from the host
  machine, and they change every time a pod is recreated.
- A `Service` gives a stable ClusterIP + DNS name and routes to whatever pods currently match
  its `selector` label — so it survives pods being deleted/recreated/rescaled.
- `NodePort` opens a fixed port on the node's own IP for outside access. With minikube's
  `docker` driver on macOS, the node itself is inside an isolated Docker network, so even
  the NodePort isn't reachable directly from the Mac — hence the tunnel below.

```bash
kubectl get services                  # CLUSTER-IP is internal-only; EXTERNAL-IP stays <none>
                                       # unless the type is LoadBalancer
minikube service <name> --url         # opens a local tunnel + prints a usable 127.0.0.1:PORT
                                       # URL. Keep that terminal tab open — closing it kills
                                       # the tunnel. This step is a minikube/docker-driver-on-
                                       # macOS quirk, not something real clusters need.
```

When a Service load-balances across multiple replicas (e.g. `vote` with 3 pods), refreshing
the page repeatedly shows a different pod/container ID each time — proof the Service is
spreading requests round-robin across all matching pods.

### Quality of life

```bash
alias k=kubectl                       # add to ~/.zshrc, then `source ~/.zshrc`
brew install k9s                      # terminal UI dashboard for pods/logs/describe
brew install kubectx                  # kubectx / kubens: fast context & namespace switching
watch kubectl get pods                # auto-refreshing view, handy while scaling/testing
kubectl get all                       # one-shot overview: pods + services + deployments +
                                       # replicasets in one table, instead of 4 separate `get`s
kubectl logs <pod>                    # container stdout/stderr — first place to look when
                                       # a pod is Running but the app misbehaves
kubectl logs -f <pod>                 # -f = follow, like `tail -f`, streams new lines live
kubectl describe pod <pod>            # events + config for one pod — first place to look
                                       # when a pod is stuck Pending/CrashLoopBackOff
kubectl rollout status deployment/vote    # watch a deployment's rollout finish
kubectl rollout undo deployment/vote      # revert to the previous rollout on a bad update
```

## Helm

See [docs/helm-basics.md](docs/helm-basics.md) for concepts and workflows —
this is just the quick-reference slice.

```bash
helm plugin install https://github.com/databus23/helm-diff   # adds `helm diff`
helm repo add <name> <url>            # register a chart repository
helm repo update                      # refresh the local index of all added repos
helm search repo <keyword>            # find a chart across added repos
helm search hub <keyword>             # find a chart across Artifact Hub

helm show values <repo>/<chart>       # print a chart's default values.yaml without installing it
helm show chart <repo>/<chart>        # print Chart.yaml (version, description, dependencies)
helm get values myrelease             # values actually used by an installed release
helm get manifest myrelease           # the exact rendered YAML currently applied for a release
```

### Scenario A — writing a chart from scratch (#28, `helm`)

```bash
helm create hello-chart                # scaffold a new chart with sane defaults
cd hello-chart

# strip unused boilerplate (pick based on what the app actually needs)
rm templates/ingress.yaml templates/hpa.yaml templates/httproute.yaml \
   templates/serviceaccount.yaml templates/tests/test-connection.yaml
rmdir templates/tests

# edit values.yaml / Chart.yaml / templates/*.yaml, then re-check after every change:
helm lint .                            # static checks — catches dangling references fast
helm template hello-demo .             # render manifests locally, no cluster needed

# against a real (local) cluster, nothing applied yet:
helm install hello-demo . --dry-run --debug

# the real thing:
helm install hello-demo .
kubectl get all -l app.kubernetes.io/instance=hello-demo
kubectl port-forward svc/hello-demo-hello-chart 8080:80   # separate terminal: curl localhost:8080

# prove it's clean and repeatable:
helm uninstall hello-demo
kubectl get all -l app.kubernetes.io/instance=hello-demo   # should be empty
helm install hello-demo .                                   # should install cleanly again
```

### Scenario B — installing a ready-made chart from a repo

```bash
helm repo add bitnami https://charts.bitnami.com/bitnami   # register a chart repository
helm repo update                                            # refresh the local index
helm search repo nginx                                      # find a chart in repos you've added
helm search hub wordpress                                   # find a chart across all of Artifact Hub

helm show values bitnami/nginx                               # see what you can override, before installing
helm show chart bitnami/nginx                                 # chart metadata (version, description, deps)

helm install my-nginx bitnami/nginx -f my-values.yaml         # install with your own overrides
helm upgrade my-nginx bitnami/nginx --dry-run --debug          # preview an upgrade (new chart version or values)
helm upgrade my-nginx bitnami/nginx
helm rollback my-nginx <revision>                              # revert if the upgrade breaks something
```

Key difference: in Scenario A you own and edit every template; in Scenario B the
templates are someone else's — you only ever touch `values.yaml` (or an override
file), and `helm show values` is how you discover what's actually tunable before
you install anything.

### Quality of life

```bash
alias h=helm                          # add to ~/.zshrc, then `source ~/.zshrc`
helm env                              # print Helm's config paths (cache, config, data)
```
