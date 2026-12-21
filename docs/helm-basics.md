# Helm Basics

Reference and starter checklist for Phase 2 (#28). Covers both writing a
chart from scratch and updating an existing one — the second is just as
common in practice as the first.

**Goal for this phase** (see [roadmap.md](learning-plan.md)): get comfortable
enough with Helm to integrate a first real workspace service by the end
of Phase 2 — not just pass the from-scratch exercise in #28, but be able
to read, modify, and safely update someone else's chart too.

## Core concepts

- **Chart** — a packaged, versioned bundle of Kubernetes manifests plus
  templating logic. A directory with a known layout (see below) that
  `helm` can install, upgrade, or template.
- **`Chart.yaml`** — chart metadata: name, chart `version` (the packaging
  version) and `appVersion` (the version of the app it deploys). These are
  independent — bumping `appVersion` doesn't require bumping `version`
  and vice versa, but a convention worth keeping is: any change to the
  chart's templates/values bumps `version`; a new deployed app
  release bumps `appVersion`.
- **`values.yaml`** — default configuration values, overridable per
  install (`-f custom-values.yaml` or `--set key=value`).
- **`templates/`** — Kubernetes manifests with Go templating
  (`{{ .Values.foo }}`, `{{ .Release.Name }}`, conditionals, loops).
- **`templates/_helpers.tpl`** — reusable named template snippets (e.g. a
  standard label block), referenced with `{{ include "chart.labels" . }}`.
- **Release** — a named, installed instance of a chart in a cluster/
  namespace. The same chart can be installed multiple times under
  different release names.
- **Revision** — each `install`/`upgrade` creates a new revision of a
  release; `helm history` lists them, `helm rollback` reverts to one.

## Directory layout

```
mychart/
  Chart.yaml
  values.yaml
  templates/
    deployment.yaml
    service.yaml
    _helpers.tpl
    NOTES.txt          # optional: printed after install/upgrade
  charts/               # optional: vendored subchart dependencies
```

## Everyday commands

```bash
helm create mychart              # scaffold a new chart with sane defaults
helm lint mychart/                # static checks (required fields, YAML validity)
helm template mychart/            # render manifests locally, no cluster needed
helm template mychart/ -f values-prod.yaml   # render with an override file

helm install myrelease mychart/              # install a new release
helm upgrade myrelease mychart/               # apply chart/value changes to an existing release
helm upgrade --install myrelease mychart/     # install if absent, upgrade if present (idempotent)
helm upgrade myrelease mychart/ --dry-run --debug  # preview an upgrade's diff without applying it

helm list                         # releases in the current namespace
helm status myrelease             # current state of a release
helm history myrelease            # revision history
helm rollback myrelease <n>       # revert to a previous revision
helm uninstall myrelease          # remove a release
```

## Workflow A — writing a chart from scratch (#28's exercise)

1. `helm create mychart`, then strip the scaffold down to what's actually
   needed (it ships a lot of boilerplate — Ingress, HPA, ServiceAccount —
   that's easy to leave half-configured if unused).
2. Parameterize anything that should differ between environments (image
   tag, replica count, resource limits) into `values.yaml`. Don't
   parameterize everything — a value nobody will ever override is just
   noise.
3. `helm lint` and `helm template` after every change — both are free and
   catch most mistakes before they reach a cluster.
4. `helm install --dry-run --debug` against a real (local) cluster to
   catch things static rendering can't, like webhook or CRD interactions.
5. Install for real, verify with `kubectl get all -l app.kubernetes.io/
   instance=myrelease`, then `helm uninstall` and reinstall once more to
   confirm it's clean and repeatable.

## Workflow B — updating an existing chart (the more common real task)

This is usually triggered by a dependency bump (new app version, new
sub-chart version) rather than writing new templates.

1. Read the diff first: what changed in the chart's `templates/` and
   `values.yaml` schema between the current and target version — a value
   can be renamed or restructured between versions, not just bumped.
2. `helm template` with the **current** values file against the **new**
   chart version — this surfaces broken references before anything
   touches a cluster.
3. `helm upgrade --dry-run --debug` against a real cluster to see Helm's
   computed diff (new/changed/removed resources).
4. Apply the upgrade, then verify: rollout status, pod readiness, and that
   the app actually works, not just that it deployed.
5. If something's wrong, `helm rollback` to the previous revision — know
   this command before you need it, not after.

## Gotchas worth remembering

- `helm upgrade` is **not** automatically a rolling, zero-downtime
  operation — that depends on the underlying Deployment's update strategy,
  which the chart's templates define.
- A values-file change that doesn't match the chart's current schema
  fails silently in some chart templates (an unused key is just ignored)
  — `helm template` won't catch this; reading the chart's templates to see
  which keys are actually consumed will.
- `helm diff` (the `helm-diff` plugin) shows what `upgrade --dry-run`
  doesn't always make clear: the exact line-level diff against what's
  currently deployed, not just against the previous chart version.

## Further learning resources

- [Chart template guide](https://helm.sh/docs/chart_template_guide/getting_started/) — the official walkthrough of Helm's Go templating, start to finish
- [Chart best practices guide](https://helm.sh/docs/chart_best_practices/) — official conventions for naming, labels, values structure
- [Artifact Hub](https://artifacthub.io/) — searchable index of public Helm charts; good for seeing how real, widely-used charts are structured
- [Bitnami charts](https://github.com/bitnami/charts) — a large, well-maintained chart library; useful as a reference for consistent chart layout and values design
- [chart-testing (`ct`)](https://github.com/helm/chart-testing) — the Helm project's own CI linting/testing tool for charts
- [helm-diff plugin](https://github.com/databus23/helm-diff) — exact diff of an upgrade against what's live, referenced above
- [kind](https://kind.sigs.k8s.io/) — spin up a disposable local Kubernetes cluster in Docker; faster than minikube for quick chart install/upgrade/rollback loops
