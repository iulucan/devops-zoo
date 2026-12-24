# Helm · basic questions and answers

[Helm chart](../README.md) · [Values reference](../docs/values-reference.md) · [Helm basics](../../docs/helm-basics.md) · [Release lifecycle lab](../docs/release-lifecycle.md)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions check the concepts behind the [chart and labs](../README.md);
you do not need to run anything to use this page. They are not connected to the
[learning progress](../../docs/progress/README.md) records, so no score is
stored and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written at the level of the general, public Helm documentation.
Where an answer ends with **Checked locally**, the command was really run and
the result was observed. Answers without that line are explanations only; this
repository has not demonstrated them here. See the
[verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--charts-releases-and-offline-checks) | Charts, releases, naming and offline checks |
| [02](#02--values-and-templates) | Values precedence, merging and template functions |
| [03](#03--schemas-helpers-hooks-and-lint) | Schemas, helpers, hooks, lint and rendering one file |
| [04](#04--releases-configuration-and-safety) | Upgrades, rollbacks, rollouts, secrets and safe commands |

## 01 · Charts, releases and offline checks

### HLM-01.1 · What are a chart, a release and a revision?

<details>
<summary>Reveal answer and reasoning</summary>

A chart is a versioned package of templates and default values. A release is
one named installation of a chart in a cluster and namespace; the same chart can
be installed several times under different release names. Every install,
upgrade or rollback of a release creates a new revision in its history.

</details>

### HLM-01.2 · What is the difference between a chart `version` and an `appVersion`?

<details>
<summary>Reveal answer and reasoning</summary>

`version` identifies the chart package itself and follows Semantic Versioning.
`appVersion` describes the application the chart deploys and is informational.
They change independently: a template fix bumps `version` without changing the
application, and a new application release can ship under a new chart version.
In the lab chart an empty `image.tag` falls back to `appVersion`, so check the
rendered image to see which application version is really selected.

</details>

### HLM-01.3 · What do `helm lint` and `helm template` check, and what do they not prove?

<details>
<summary>Reveal answer and reasoning</summary>

`helm lint` runs static checks on the chart: required metadata, template
parsing and (with `--strict`) it treats warnings as failures. `helm template`
renders the manifests locally without installing anything. Neither one proves
that an image can be pulled, that Pods start or that the cluster accepts the
objects. A successful render says the templates and values fit together.

**Checked locally:** `helm lint helm/hello-chart --strict` reported 0 charts
failed, with one informational note that an icon is recommended. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-01.4 · Can you install the same chart twice, and how do the resource names stay apart?

<details>
<summary>Reveal answer and reasoning</summary>

Yes, as long as the release names differ (or the namespaces do). Charts usually
build resource names from the release name through a helper in `_helpers.tpl`,
so two releases do not collide. A well-written helper keeps names short and
avoids repeating the chart name when the release name already contains it.

**Checked locally:** the first resource rendered from the lab chart was named
`hello-hello-chart` for release name `hello`, and `my-hello-chart` for release
name `my-hello-chart`, where the helper does not repeat the chart name. Helm v4.3.1, `KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-01.5 · Which parts of a chart directory are required, and which are optional?

<details>
<summary>Reveal answer and reasoning</summary>

`Chart.yaml` is required, and it needs at least the API version, name and
version. The `templates` folder holds the manifests. `values.yaml`,
`values.schema.json`, `_helpers.tpl`, `NOTES.txt`, a `charts` folder for
dependencies and a `.helmignore` file are optional but common. A chart without
a valid version fails to load.

**Checked locally:** a small invented chart with its `version` line removed
failed `helm lint` with `version is required` and `unable to load chart`.
Helm v4.3.1, `KUBECONFIG=/dev/null`, 2026-12-24.

</details>

## 02 · Values and templates

### HLM-02.1 · In what order do values override each other?

<details>
<summary>Reveal answer and reasoning</summary>

The chart's own `values.yaml` is the starting point. Files given with `-f` are
merged on top from left to right, so the last file wins for a conflicting key.
`--set` overrides all files, wherever it appears on the command line.

**Checked locally:** with the lab's environment files, `dev` alone gave 1
replica, `dev` then `prod` gave 3, adding `--set replicaCount=4` gave 4, and
`--set replicaCount=5` placed before `-f dev` still gave 5. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-02.2 · When two values files set the same key, are maps and lists treated the same way?

<details>
<summary>Reveal answer and reasoning</summary>

No. Maps are merged key by key, so an override file can change one entry and
leave the others alone. A list is replaced as a whole by the later value.
Keep this in mind for lists such as ports, tolerations or volumes: an override
must repeat every entry it wants to keep.

**Checked locally:** with a small invented chart, an override file that set
one label and a one-item port list changed that label, kept the other label,
and replaced the two-item port list with the single item. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-02.3 · What is the difference between `--set` and `--set-string`?

<details>
<summary>Reveal answer and reasoning</summary>

`--set` guesses the type: `1` becomes a number and `true` becomes a boolean.
`--set-string` always keeps a string. When a value must be text, for example an
environment variable value, use `--set-string` or quote it in a values file.

**Checked locally:** in the lab chart, `--set config.LAB_STAGE=1` was rejected
by the schema (`got number, want string`), while `--set-string
config.LAB_STAGE=1` rendered `LAB_STAGE: "1"`. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-02.4 · What do `default`, `quote` and `toYaml | nindent` do in a template?

<details>
<summary>Reveal answer and reasoning</summary>

`default` supplies a fallback when a value is empty (unset, empty string, zero,
empty list or map). `quote` wraps a value in double quotes so YAML keeps it as
a string. `toYaml` turns a value into YAML text and `nindent N` adds a newline
and indents every line by N spaces, which keeps nested blocks valid.

**Checked locally:** in a small invented chart, `default "fallback"` replaced
an empty-string value with `fallback`, and `toYaml | nindent 4` produced an
indented block with sorted keys. Helm v4.3.1, `KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-02.5 · How can a template insist that a value is provided?

<details>
<summary>Reveal answer and reasoning</summary>

Use the `required` function with a message, for example
`required "image.tag is required" .Values.image.tag`. Rendering then stops with
that message instead of producing a manifest with an empty field. Give the
parent key an empty default in `values.yaml`; if the whole parent map is
missing, the template fails earlier with a less helpful error.

**Checked locally:** in a small invented chart, rendering without the value
failed with `image.tag is required`, and `--set image.tag=1.2.3` rendered the
tag. When the parent `image` map was absent, rendering failed at
`.Values.image.tag` instead of showing the custom message. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

## 03 · Schemas, helpers, hooks and lint

### HLM-03.1 · What does a `values.schema.json` file add?

<details>
<summary>Reveal answer and reasoning</summary>

It describes the allowed shape of the values (types, ranges, required keys,
patterns) in JSON Schema. Helm validates values against it when linting and
rendering, so a mistake is reported before anything reaches a cluster. A schema
covers only what it describes, so it does not replace Kubernetes validation.

**Checked locally:** `helm template` on the lab chart with
`--set service.port=70000` failed with `maximum: got 70,000, want 65,535`.
Helm v4.3.1, `KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-03.2 · What is `_helpers.tpl`, and why use `include` instead of `template`?

<details>
<summary>Reveal answer and reasoning</summary>

Files whose names start with an underscore are not rendered as manifests; they
hold named templates that other templates reuse, such as the name, labels and
selector labels. `include` returns the result as text, so you can pipe it into
functions such as `nindent`; the `template` action prints directly and cannot
be piped.

</details>

### HLM-03.3 · What is a chart test, and when does it run?

<details>
<summary>Reveal answer and reasoning</summary>

A chart test is an ordinary manifest, usually a Pod, with the annotation
`helm.sh/hook: test`. It is not part of the normal install; it runs when you
call `helm test` against an installed release, and success means the Pod exits
with status 0.

**Checked locally:** `helm template` on the lab chart included the test Pod
with the `helm.sh/hook: test` annotation, and adding `--skip-tests` removed it.
`helm test` itself needs a cluster and was not run. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-03.4 · Which kinds of mistakes does `helm lint` catch, and which does it miss?

<details>
<summary>Reveal answer and reasoning</summary>

It catches broken metadata, template parse errors and values that violate the
schema. It cannot know whether an image exists, whether a referenced Secret is
present or whether a resource request fits the nodes. Those show up only on a
real cluster, which is why runtime checks are separate from lint results.

**Checked locally:** a small invented chart with an unclosed template action
failed both `helm lint` (`parse error`) and `helm template`. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-03.5 · How can you look at just one rendered file?

<details>
<summary>Reveal answer and reasoning</summary>

Add `--show-only templates/<file>` to `helm template`. It prints only the
manifests produced by that template, which is useful when a long render hides
the part you are debugging.

**Checked locally:** `helm template hello helm/hello-chart --show-only
templates/service.yaml` printed only the Service. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

## 04 · Releases, configuration and safety

### HLM-04.1 · What is the difference between `helm install`, `helm upgrade` and `helm upgrade --install`?

<details>
<summary>Reveal answer and reasoning</summary>

`install` creates a new release and fails if the name is taken. `upgrade` applies
a new chart version or new values to an existing release. `upgrade --install`
does whichever is needed, which makes one command suitable for repeatable
scripts. Each successful change adds a revision to the release history.

</details>

### HLM-04.2 · What does `helm rollback` do and not do?

<details>
<summary>Reveal answer and reasoning</summary>

It re-applies the configuration of an earlier revision and records the result as
a new revision, so history keeps growing instead of rewinding. It restores
Kubernetes objects managed by the release only. Data outside the release, such
as a database or its migrations, is not rolled back.

</details>

### HLM-04.3 · Why does the chart hash its ConfigMap into a Pod annotation?

<details>
<summary>Reveal answer and reasoning</summary>

Pods do not restart by themselves when a ConfigMap used as environment
variables changes. A checksum annotation on the Pod template changes whenever
the rendered ConfigMap changes, which changes the Pod template and makes the
Deployment roll out new Pods.

**Checked locally:** rendering the lab chart with two different
`config.LAB_STAGE` values produced two different `checksum/config` annotations.
The rollout itself needs a cluster and was not run. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-24.

</details>

### HLM-04.4 · How should a chart deal with secret values?

<details>
<summary>Reveal answer and reasoning</summary>

Do not put real secrets into values files, Git history, shell history or CI logs.
A common pattern is for the chart to reference a Secret that already exists in
the namespace and is created and rotated by another process. Base64 in a Secret
manifest is encoding, not encryption. Rendering cannot show that the referenced
Secret exists, so a missing one only appears when Pods start.

</details>

### HLM-04.5 · Which Helm commands work offline, and which talk to a cluster?

<details>
<summary>Reveal answer and reasoning</summary>

`helm lint`, `helm template`, `helm show values` and `helm version` work from
local files. `helm install`, `upgrade`, `list`, `status`, `history`, `rollback`,
`test` and `uninstall` use a cluster connection. Even `helm template` can reach
a cluster if you ask it to simulate on the server (`--dry-run=server`). When you
only want to learn or review a chart, stay with the offline commands.

**Checked locally:** `helm version`, `helm lint` and `helm template` ran with
`KUBECONFIG=/dev/null`, so no cluster configuration was available, and all
three worked. In `helm template --help`, `--dry-run=client` is described as
avoiding cluster connections and `--dry-run=server` as requiring one. Helm
v4.3.1, 2026-12-24.

</details>

## What was checked

The **Checked locally** notes come from Helm `v4.3.1` run on macOS on
2026-12-24; the release lifecycle lab names Helm 4.2.4, so message wording may
differ slightly on your version. Only offline commands were run, every one with
`KUBECONFIG=/dev/null`: `helm version`, `helm lint` and `helm template`, with
`-f`, `--set`, `--set-string`, `--show-only` and `--skip-tests`. The lab chart
and a few small invented charts were used. `install`, `upgrade`, `rollback`,
`test` and `--dry-run=server` were not run for this page, so the answers about releases
and rollouts are explanations only. Their runtime behavior is covered by the
[release lifecycle lab](../docs/release-lifecycle.md) and its CI evidence.

Sources:
[helm lint](https://helm.sh/docs/helm/helm_lint/),
[helm template](https://helm.sh/docs/helm/helm_template/),
[Values files](https://helm.sh/docs/chart_template_guide/values_files/),
[Named templates](https://helm.sh/docs/chart_template_guide/named_templates/),
[Template functions](https://helm.sh/docs/chart_template_guide/function_list/),
[Charts](https://helm.sh/docs/topics/charts/),
[Chart tests](https://helm.sh/docs/topics/chart_tests/),
[Chart tips and tricks](https://helm.sh/docs/howto/charts_tips_and_tricks/),
[helm upgrade](https://helm.sh/docs/helm/helm_upgrade/),
[helm rollback](https://helm.sh/docs/helm/helm_rollback/).
Reference review: **2026-12-24**; use documentation matching your installed version.

[Helm chart](../README.md) · [Values reference](../docs/values-reference.md)
