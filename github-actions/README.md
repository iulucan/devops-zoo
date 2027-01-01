# GitHub and GitHub Actions

This project covers repository collaboration and repository-triggered automation.
Argo has its own project: [Argo CD and Argo Workflows](../argo/README.md).
The current project path is a stable lowercase topic name. Script entry names and runtime evidence
remain available; the [repository map](../docs/structure/README.md) explains the public layout.

| Learn | Guide |
| --- | --- |
| Questions, code drills and personal learning charts | [Practice studio: 50 explained questions](exercises/README.md) |
| Extra basics the stations skip (unscored) | [20 extra questions on Git, GitHub and Actions](exercises/extra-basics.md) |
| Git, staging, branches, conflicts, revert and repository features | [Git and repository essentials](docs/git-and-repository-basics.md) |
| Repository → branch → issue → PR → review → merge | [GitHub collaboration](docs/github-collaboration.md) |
| CI, delivery, deployment, jobs and artifacts | [Core concepts](docs/concepts.md) |
| Events, expressions, inputs, outputs and conditions | [Workflow mechanics](docs/workflow-mechanics.md) |
| Working test/build/downloaded-artifact pipeline | [Actions lab](docs/actions-lab.md) |
| Reusable workflow with a real returned result | [Reuse and data flow](docs/reusable-workflows.md) |
| Matrix, cache, artifacts, timeouts and concurrency | [Efficient pipelines](docs/pipeline-design.md) |
| Token permissions, untrusted inputs, OIDC and environments | [Security and delivery](docs/security-and-delivery.md) |
| Expected failure and actual failed/skipped jobs | [Local drill](docs/failure-diagnosis.md) · [remote evidence](docs/failed-job-evidence.md) |
| Fast commands and debugging | [Cheat sheet](docs/commands.md) |
| Next exercises / Argo handoff | [Progression](docs/next-steps.md) |

```mermaid
flowchart LR
  PR[Pull request] --> T[Go 1.26 and 1.27 tests]
  T --> B[Build one binary and record source]
  B --> A[Upload immutable run-named artifact]
  A --> R[Call reusable verifier on a fresh runner]
  R --> H[Checksum source identity and real HTTP]
  H --> O[Return verified source output]
  O --> C[Caller validates receipt]
```

The executable flow ends at verified artifact/receipt. Registry publication,
environment approval, deployment and Argo reconciliation have their own controls
and evidence. Reusable execution does not rebuild the binary or turn a smoke
test into a deployment.

Workflow entry point: [.github/workflows/cicd-learning.yml](../.github/workflows/cicd-learning.yml).
Called workflow: [reusable-artifact-verify.yml](../.github/workflows/reusable-artifact-verify.yml).
Both live under the repository's `.github/workflows/`; YAML under this project
is documentation unless explicitly called/executed.

CI validates the implementation. Personal learner repetition is recorded separately.
Use public issues and PRs in this repository for new work.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [exercises/README.md](exercises/README.md) | Scored workbook, artifact diagnosis capstone and visual progress |
| [exercises/extra-basics.md](exercises/extra-basics.md) | 20 unscored extra questions (not part of the 100 points); Git answers partly checked locally, Actions answers explanation only |
| [docs/](docs) | GitHub collaboration, workflow mechanics, reuse, security and diagnosis |
| [smoke.sh](smoke.sh) | Exact HTTP checks for a supplied candidate binary |
| [failure_recovery.sh](failure_recovery.sh) | Owned scratch assertion-failure/recovery drill |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
