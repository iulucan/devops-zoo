# CI/CD concepts you can point to in this repo

## Integration, delivery, and deployment

**Continuous integration (CI)** means integrating small changes frequently
and automatically checking them. In this repository, pull requests trigger
Helm lint/render tests, manifest validation, Docker runtime checks, and now
the Go test/artifact lab. A green workflow establishes only what its checks
actually exercised.

**Continuous delivery** keeps a tested release candidate ready for deployment;
a person can decide when to promote it. **Continuous deployment** automatically
deploys passing changes to the target environment. An artifact upload alone
does not demonstrate either complete delivery or a deployment system.

**GitOps** keeps desired deployment state in Git and uses a controller to
reconcile actual cluster state with that desired state. CI builds and tests;
Argo CD can handle reconciliation after a desired-state PR is merged. Keep
application source and deployment configuration clearly separated even when,
as here, both live in one repository.

## GitHub Actions vocabulary

| Term | Meaning | Where to look |
|---|---|---|
| Event | What starts automation | `pull_request`, `push`, `workflow_dispatch` in the lab |
| Workflow | Versioned automation definition | `.github/workflows/cicd-learning.yml` |
| Job | Steps sharing one runner; jobs can run in parallel | `test`, `package`, `smoke` |
| Runner | Machine executing a job | Each job uses a fresh hosted Ubuntu runner |
| Step | Shell command or reusable action inside a job | `go test`, checkout, artifact upload |
| Action | Reusable automation component | `actions/setup-go` |
| Matrix | Expand one job definition into variants | Go `1.26.x` and `1.27.x` |
| `needs` | Dependency between jobs | Package waits for the complete test matrix |
| Context | Structured execution data | `github.sha`, `matrix.go`, `github.run_id` |
| Environment variable | Value available to a process | `SOURCE_SHA`, HTTP server `PORT` |
| Secret | Sensitive value managed outside committed code | Not required for this lab |
| Artifact | Explicit build output or diagnostic file | Binary, revision, toolchain, checksums |
| Cache | Reusable optimization that can miss or be evicted | Disabled here: no external Go dependencies |
| Environment | Deployment target with optional protection rules | A future delivery exercise, not a runner |
| Concurrency | Control overlapping workflow executions | New run cancels an obsolete run for the same ref |

Steps in one job share its workspace; separate jobs do not. `needs` orders
jobs but does not copy their files. Upload/download is what transfers the
binary. Every matrix artifact would need a unique name; here only the single
package job uploads one candidate.

## Read the existing pipeline first

Open [the baseline CI](../../.github/workflows/ci.yml). `helm`, `manifests`,
and `docker` are independent jobs, so GitHub can schedule them concurrently.
The Go service is already tested inside its Docker build. This new lab adds
an explicit version matrix and cross-job artifact exercise; it complements
the container checks.

Open [Helm runtime CI](../../github-actions/workflow-examples/helm-runtime.yml) and
[Kubernetes runtime CI](../../github-actions/workflow-examples/kubernetes-runtime.yml).
Those disposable-cluster checks verify runtime behavior. Creating a temporary
test cluster is different from promoting an application to a persistent
staging or production environment.

On a `pull_request` event, `github.sha` normally identifies GitHub's test
merge commit. On a push to `main`, it identifies the pushed commit. The lab
records that exact checked-out revision rather than assuming it is always
the PR branch's head SHA.

## Habits to build early

- Keep the same artifact across promotion stages. Rebuilding can change the
  output even when application source did not change. Pin toolchains and
  dependencies more strictly when reproducibility matters.
- Keep token permissions minimal. This lab needs only `contents: read` and
  disables checkout credential persistence. Future publishing gets its own
  narrowly scoped job permissions.
- Pin actions to verified full commit SHAs and review updates. SHA pinning
  fixes action source identity; it does not automatically pin runner images,
  toolchain patch releases, or downloads performed by the action.
- Treat PR titles, bodies, branch names, and code as untrusted input. Pass
  needed event values through `env` and quote shell expansions. Do not run
  untrusted PR code with privileged `pull_request_target` credentials.
- Use hosted runners for untrusted contributions; persistent self-hosted
  machines require isolation and cleanup controls.
- Add timeouts and cancel obsolete CI runs. Deployment concurrency needs a
  different policy: canceling a running deployment can leave partial state.
- Use checksums to detect changed bytes. A checksum stored beside a binary
  is not a signature or independent proof of provenance.
- For future cloud authentication, prefer supported OIDC federation over
  storing long-lived credentials. Never put credentials in artifacts or logs.
- Treat cache hits as optional and never as proof a build is valid. Start
  with correct checks before optimizing runtime.

## Official reading

- [Actions components](https://docs.github.com/en/actions/get-started/understand-github-actions)
- [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [Matrix jobs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)
- [Artifacts across jobs](https://docs.github.com/en/actions/tutorials/store-and-share-data)
- [Secure use](https://docs.github.com/en/actions/reference/security/secure-use)
- [Argo CD overview](https://argo-cd.readthedocs.io/en/stable/)
