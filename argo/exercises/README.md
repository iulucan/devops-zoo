# Argo CD and Argo Workflows · basic questions and answers

[Argo overview](../README.md) · [Argo CD guide](../argocd/README.md) · [Workflows guide](../workflows/README.md) · [Commands](../docs/commands.md) · [Verification boundaries](../../docs/lab-evidence.md)

**4 sections · 20 questions · explained answers · unscored**

Sections 01 and 02 cover Argo CD (10 questions); sections 03 and 04 cover Argo
Workflows (10 questions). Answer each question in your own words, then open the
explanation and compare. These questions check the concepts behind the
[labs](../README.md#separate-evidence-levels); you do not need a cluster to use
this page. They are not connected to the
[learning progress](../../docs/progress/README.md) records, so no score is stored
and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written at the level of the general, public Argo CD and Argo
Workflows documentation. Where an answer ends with **Checked locally**, the
check was really run and the result was observed. Answers without that line are
explanations only; this repository has not demonstrated them here. No cluster
was started and no Kubernetes command was run for this page, so statements about
how the Argo controllers behave are explanations, not observations. See the
[verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--argo-cd-gitops-and-resources) | Argo CD: GitOps, components, Applications and projects |
| [02](#02--argo-cd-sync-health-drift-and-recovery) | Argo CD: sync, health, drift, recovery and access |
| [03](#03--argo-workflows-templates-and-dags) | Argo Workflows: resources, DAGs, parameters and limits |
| [04](#04--argo-workflows-retries-failures-and-security) | Argo Workflows: retries, failure gating and least privilege |

## 01 · Argo CD: GitOps and resources

### ARG-01.1 · What is GitOps, and what does Argo CD do and not do?

<details>
<summary>Reveal answer and reasoning</summary>

GitOps keeps the desired state of a system in Git and has a controller move the
live system toward it. Argo CD watches an Application's source and destination,
renders the manifests, compares them with what is running in Kubernetes and
applies permitted changes. It does not build or test your image: CI does that,
and a reviewed change to the desired state then selects the result.

</details>

### ARG-01.2 · What are the main parts of an Argo CD installation?

<details>
<summary>Reveal answer and reasoning</summary>

The API server (with the UI and CLI) handles authentication and user requests.
The repository server fetches and renders Git, Helm or Kustomize inputs. The
application controller compares desired and live resources, reconciles them and
assesses health. Redis caches data, and identity integration is installation
specific. A smaller "Core" installation runs the controller and repository
rendering without the API server and UI login flow.

</details>

### ARG-01.3 · What is the difference between an Application and an AppProject?

<details>
<summary>Reveal answer and reasoning</summary>

An Application says what to deploy: a source (repository, revision, path) and a
destination (cluster and namespace), plus an optional sync policy. An
AppProject says what an Application is allowed to do: which repositories it may
use, which destinations it may target and which resource kinds it may manage.
Restrict projects instead of relying on the broad `default` one in a shared
installation.

**Checked locally:** parsing the lab's example AppProject showed one allowed
repository, one allowed destination namespace, an empty cluster-resource
allowlist, and only Deployment, Service and ConfigMap as namespaced kinds.
Python 3.9.6 with PyYAML 6.0.3, 2026-12-26.

</details>

### ARG-01.4 · What is app-of-apps, and why is it a trust boundary?

<details>
<summary>Reveal answer and reasoning</summary>

A parent Application whose source contains other Application objects lets one
sync create or update a whole set of child applications. Whoever can change that
source can change what the children deploy and which project they use, so the
right to merge into it is a powerful permission. A parent that is Synced only
says the child objects exist; check each child's own health.

**Checked locally:** rendering the lab's bootstrap chart with `helm template`
produced exactly one child Application, in project `hello-lab`, with the
workload namespace as destination and no `syncPolicy` and no finalizers.
Helm v4.3.1, `KUBECONFIG=/dev/null`, 2026-12-26.

</details>

### ARG-01.5 · Why pin a source to a commit SHA instead of a branch such as `main`?

<details>
<summary>Reveal answer and reasoning</summary>

A branch moves, so the same Application can deploy something different tomorrow
without any change to the Application itself. A commit SHA names exactly one
state, which makes a deployment reproducible and a rollback precise. A branch
is convenient for learning; a controlled release uses a reviewed immutable
revision or an explicit promotion process. Pinning the source does not make a
mutable image tag immutable.

**Checked locally:** the lab's bootstrap chart schema rejected
`workloadRevision=main` because it must match a 40-character hexadecimal
commit, and rendered when given the pinned SHA. Helm v4.3.1,
`KUBECONFIG=/dev/null`, 2026-12-26.

</details>

## 02 · Argo CD: sync, health, drift and recovery

### ARG-02.1 · Can an application be Synced and Degraded at the same time?

<details>
<summary>Reveal answer and reasoning</summary>

Yes. Sync status compares live resources with the desired manifests. Health
asks whether the resources are working, for example whether a rollout became
ready. A successful sync can apply a bad configuration that matches Git
exactly, so check health and real behavior (such as an HTTP response) after a
sync, not just the sync status.

</details>

### ARG-02.2 · What is drift, and what do manual sync, `selfHeal` and `prune` do?

<details>
<summary>Reveal answer and reasoning</summary>

Drift is a difference between the live state and the desired state, such as a
replica count edited by hand; Argo CD shows it as OutOfSync. With manual sync,
Argo CD only reports the difference and a person decides when to sync. With
automated sync, `selfHeal` reverts live changes and `prune` deletes live
resources that are no longer in Git. Pruning can remove data-bearing objects, so
review deletions before enabling it.

**Checked locally:** none of the lab's Application manifests defines a
`syncPolicy`, so none enables automated sync, `selfHeal` or `prune`. Python 3.9.6
with PyYAML 6.0.3, 2026-12-26.

</details>

### ARG-02.3 · What does a finalizer on an Application change?

<details>
<summary>Reveal answer and reasoning</summary>

With the `resources-finalizer.argocd.argoproj.io` finalizer, deleting the
Application also deletes the resources it manages (cascading). Without it,
deleting the Application removes only the Application object and leaves the
workload running. Inspect the actual finalizers before deleting a parent or
child, and do not assume the workloads will survive.

**Checked locally:** the lab's Application manifests and the rendered child
define no finalizers (see ARG-01.4). Whether the workload survives deletion was
not observed; that needs a cluster.

</details>

### ARG-02.4 · A bad change reached production. Why fix it by reverting in Git rather than rolling back in the UI?

<details>
<summary>Reveal answer and reasoning</summary>

Git is the source of truth. A rollback done only in Argo CD can be undone the
next time the controller reconciles with the unchanged Git state, and it leaves
Git describing the broken version. A revert commit, reviewed like any change,
fixes the cause persistently and records it in history. A rollback of the image
cannot undo an incompatible database migration; that needs a separate plan.

**Checked locally:** the lab pins three commits (healthy, broken, reverted).
`git diff` between the healthy and the broken commit changes two files (the
ConfigMap and the Deployment manifest), and the offline contract test
confirmed that the reverted commit's desired files equal the healthy ones, with
a commit message naming the reverted commit. The cluster behavior (the
container exiting with status 42, the rollout going Degraded) was not
observed. Git 2.50.1, 2026-12-26.

</details>

### ARG-02.5 · Which layers decide whether a sync is allowed, and how should repository credentials be handled?

<details>
<summary>Reveal answer and reasoning</summary>

Several independent layers apply: access to the Git source, Argo CD user and
project RBAC, the AppProject rules, and Kubernetes RBAC for the controller's
identity on the destination cluster. A valid manifest shape does not prove any
of them. Use a narrowly scoped, read-only credential for a private repository,
never put a token in the repository URL or shell history, and verify SSH host
keys or certificates instead of turning checks off. A public repository, as in
the lab, demonstrates reconciliation but not private-repository access control.

</details>

## 03 · Argo Workflows: templates and DAGs

### ARG-03.1 · What are a Workflow, a WorkflowTemplate, a ClusterWorkflowTemplate and a CronWorkflow? How does this differ from Argo CD?

<details>
<summary>Reveal answer and reasoning</summary>

A Workflow is one finite execution of a graph of container tasks. A
WorkflowTemplate is a reusable, namespaced definition; a ClusterWorkflowTemplate
is the cluster-wide version and needs broader ownership; a CronWorkflow creates
Workflows on a schedule. Argo CD keeps applications reconciled to Git
continuously, while Argo Workflows runs bounded jobs and finishes. A completed
one-off Workflow is not something to reconcile forever.

**Checked locally:** the lab's DAG definition file has kind `WorkflowTemplate`,
and its run file creates a Workflow that refers to it with `workflowTemplateRef`
and supplies a message argument. Python 3.9.6 with PyYAML 6.0.3, 2026-12-26.

</details>

### ARG-03.2 · What is the difference between `steps` and a DAG?

<details>
<summary>Reveal answer and reasoning</summary>

`steps` describe ordered groups, where the members of one group may run in
parallel. A DAG lists tasks with explicit dependencies, so any prerequisite
graph can be expressed. Tasks without a dependency between them may run
concurrently, but that is permission, not a guarantee that their time ranges
overlap.

**Checked locally:** the lab's DAG has `prepare` first, then `check` and
`fingerprint`, then `finish` depending on both. Python 3.9.6 with PyYAML 6.0.3,
2026-12-26.

</details>

### ARG-03.3 · How does data move between tasks, and what belongs in a parameter?

<details>
<summary>Reveal answer and reasoning</summary>

A task can capture a small result from a file as an output parameter
(`outputs.parameters` with `valueFrom.path`), and another task receives it as an
input parameter. Parameters are small text values kept in the Workflow's status,
so they are visible in the UI and logs and must never carry secrets. Larger
files go through an artifact repository, and secrets through a Secret or a
secret manager with limited pod access.

</details>

### ARG-03.4 · Why pass a value to a shell step as an environment variable instead of writing it into the script?

<details>
<summary>Reveal answer and reasoning</summary>

If a parameter is substituted into the shell source, spaces or characters like
`;` and `$(...)` in the value become code. If the value arrives in an
environment variable and the script only reads `"$NAME"` (quoted), it stays
data. The lab's templates pass messages this way, and the lab guide says its CI
also checks a value that contains spaces and shell-looking characters (not
run here).

</details>

### ARG-03.5 · What do `parallelism`, `activeDeadlineSeconds` and a TTL strategy control?

<details>
<summary>Reveal answer and reasoning</summary>

`parallelism` limits how many workflow pods run at the same time.
`activeDeadlineSeconds` bounds how long the Workflow may run. A TTL strategy
removes the completed Workflow object after a delay. A TTL is not a backup or
retention policy for artifacts or logs, which are separate systems.

**Checked locally:** parsing the lab's DAG template showed `parallelism: 2`.
The 180-second deadline and 600-second TTL in the example files were read from
the text, not run. Python 3.9.6 with PyYAML 6.0.3, 2026-12-26.

</details>

## 04 · Argo Workflows: retries, failures and security

### ARG-04.1 · A retry `limit` is 2. How many times can the task run?

<details>
<summary>Reveal answer and reasoning</summary>

Three times at most: the first attempt plus two retries. The `{{retries}}`
variable starts at zero on the first attempt. A retry policy such as `OnFailure`
decides which kinds of failure are retried. Retry transient errors, not invalid
credentials or incompatible migrations.

**Checked locally:** the lab's retry example parsed as `limit: '2'`,
`retryPolicy: OnFailure`, a 1-second backoff duration with factor 2, a
3-second `cap` and a `maxDuration` of 120 seconds. How many pods actually
ran was not observed here. Python 3.9.6 with PyYAML 6.0.3, 2026-12-26.

</details>

### ARG-04.2 · What is the difference between a backoff `cap` and `maxDuration`?

<details>
<summary>Reveal answer and reasoning</summary>

`cap` is the longest wait between two attempts while the delay grows by the
factor. `maxDuration` is the total time budget for retrying the task. Pod
startup and controller latency count toward that budget, so setting
`maxDuration` as short as the delay can stop retries before the first retry pod
starts.

</details>

### ARG-04.3 · A task fails. What happens to the tasks that depend on it, and what is an exit handler for?

<details>
<summary>Reveal answer and reasoning</summary>

A dependent task is not started, and the Workflow ends as Failed. An exit
handler (`onExit`) runs at the end whatever the outcome and suits notifications
or cleanup of resources the Workflow owns. It is not a rollback, and it cannot
be the only cleanup guarantee because forceful termination or a controller
outage can interrupt it.

**Checked locally:** in the lab's failure example, the task `after` depends on
`fail`, and `onExit` names a `cleanup` template. The runtime behavior was not
observed. Python 3.9.6 with PyYAML 6.0.3, 2026-12-26.

</details>

### ARG-04.4 · Why must retried or resubmitted work be idempotent?

<details>
<summary>Reveal answer and reasoning</summary>

A retry runs the same work again, and a task that fails late may already have
done part of its job. Without protection, a retry could publish two competing
artifacts or charge a customer twice. Use idempotency keys, unique output
paths, atomic writes and transactional design, and do not retry blindly.

</details>

### ARG-04.5 · Which identities are involved in a Workflow, and how little access can a task pod have?

<details>
<summary>Reveal answer and reasoning</summary>

Three identities matter: the client that submits and reads Workflows, the
controller that orchestrates in its namespace, and the ServiceAccount of the
task pods. Give task pods only what their template types need; never reuse
cluster-admin. Run containers as non-root, drop capabilities, disable
privilege escalation and use a read-only root filesystem, and do not mount the
host Docker socket into untrusted workflows.

**Checked locally:** the lab's Role for task pods parsed with a single rule:
`create` and `patch` on `workflowtaskresults` in the `argoproj.io` group, with no
Secret access. Python 3.9.6 with PyYAML 6.0.3, 2026-12-26.

</details>

## What was checked

The **Checked locally** notes come from Python 3.9.6 with PyYAML 6.0.3, Git
2.50.1 and Helm v4.3.1 on macOS on 2026-12-26. Only these were run: parsing the
lab's manifests, `helm template` on the bootstrap chart and the lab's offline
source-contract test (Git history and Helm only), with `KUBECONFIG=/dev/null`
for every Helm command. No cluster, `kubectl`, `kind`, Argo CD or Argo Workflows
was started or used, so everything about controller behavior (reconciliation,
Degraded health, retry counts, exit handlers) is explanation only. Runtime
behavior is covered by the labs' own runtime recipes, which are not enabled in
public CI; see the [Argo overview](../README.md#separate-evidence-levels).

Sources:
[Argo CD concepts](https://argo-cd.readthedocs.io/en/stable/core_concepts/),
[Argo CD architecture](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/),
[Projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/),
[Automated sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/),
[Application deletion](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/),
[Cluster bootstrapping](https://argo-cd.readthedocs.io/en/stable/operator-manual/cluster-bootstrapping/),
[Private repositories](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/),
[Workflows concepts](https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/),
[DAG](https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/),
[Output parameters](https://argo-workflows.readthedocs.io/en/latest/walk-through/output-parameters/),
[WorkflowTemplates](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/),
[Retries](https://argo-workflows.readthedocs.io/en/latest/retries/),
[Exit handlers](https://argo-workflows.readthedocs.io/en/latest/walk-through/exit-handlers/),
[Workflow RBAC](https://argo-workflows.readthedocs.io/en/latest/workflow-rbac/).
Reference review: **2026-12-26**; use documentation matching your installed version.

[Argo overview](../README.md) · [Commands](../docs/commands.md)
