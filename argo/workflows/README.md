# Argo Workflows: container tasks with explicit data flow

A Workflow is one finite execution. A WorkflowTemplate is a reusable namespaced
specification; ClusterWorkflowTemplate is cluster-scoped and needs broader
administrative ownership. CronWorkflow creates scheduled executions. The
controller schedules task pods; an executor reports outputs/results; optional
Argo Server exposes API/UI. The CI lab runs only the namespaced controller.

## Read the working DAG

[dag-template.yaml](examples/dag-template.yaml) defines the reusable graph;
[dag-run.yaml](examples/dag-run.yaml) supplies a message through `workflowTemplateRef`.

```mermaid
flowchart LR
  P[prepare: message file] --> C[check: exact message]
  P --> F[fingerprint: SHA256]
  C --> R[finish: message and digest receipt]
  F --> R
```

| Construct | Example / purpose |
| --- | --- |
| `entrypoint` | Template called first (`main`) |
| `templates` | DAG and container task definitions |
| `arguments.parameters` | Workflow-level supplied values |
| `inputs.parameters` | A task template's interface |
| `outputs.parameters.valueFrom.path` | Capture a small result from a file |
| `dependencies` | Schedule a task after prerequisite success |
| `parallelism: 2` | Bound simultaneously running workflow pods |
| `workflowTemplateRef` | Instantiate the shared specification |

The prepare task writes a message with no trailing newline. Both branches consume
that output. Finish receives the message and computed digest and emits a receipt.
CI computes the expected digest independently and compares exact bytes. A second
input includes spaces and shell-looking characters to demonstrate that data is
passed through environment variables, not inserted into executable shell source.

## Steps, DAG, parameters and artifacts

`steps` models ordered groups, with parallel members inside a group. A DAG makes
arbitrary prerequisite edges explicit. The two fan-out tasks may run concurrently;
parallel scheduling is not a guarantee that their wall-clock intervals overlap.
CI checks successful tasks and dependency ordering, not an artificial timing race.

Parameters are small textual values stored in Workflow status. A parameter file
is read by the executor; that does not make it an object-store artifact. For large
binaries/datasets use an artifact repository and explicit retention/access rules.
Do not pass tokens as parameters: values can be visible in status/UI/logs.

Use `templateRef` to invoke a template from another WorkflowTemplate inside a DAG;
`workflowTemplateRef` reuses an entire workflow specification. Use namespaced reuse
by default; cluster-wide templates are a shared platform API requiring review.

## Run and inspect

Apply [RBAC](examples/rbac.yaml) and the WorkflowTemplate into the owned namespace
before creating a Workflow. `kubectl create`, rather than repeated `apply` of a
fixed completed Workflow name, makes a fresh execution explicit. Choose a unique
name for each run or use `generateName` when adapting the examples.

Continue with [retry/operations](retries-and-operations.md),
[security/artifacts](security-and-artifacts.md) and [the verified lab](../lab/README.md).
Sources: [concepts](https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/),
[DAG](https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/),
[output parameters](https://argo-workflows.readthedocs.io/en/latest/walk-through/output-parameters/),
[WorkflowTemplates](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/).
