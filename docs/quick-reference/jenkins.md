# Jenkins — quick reference

Jenkins automates build/test/package/deployment workflows. A **Jenkinsfile**
stores Pipeline as Code in Git. Start with the
[controller/agent lab](../../jenkins/README.md), its
[actual Jenkinsfile](../../jenkins/Jenkinsfile) and the
[basic questions](../../jenkins/exercises/README.md).

## Vocabulary

| Term | Meaning |
|---|---|
| Controller | Coordinates jobs, scheduling, credentials, and build metadata |
| Agent / node | Executes allocated build steps in a workspace |
| Executor | Capacity for a build task on a node |
| Job | Configured work item with parameters/history |
| Build | One execution of a job |
| Stage | Named phase such as Test or Package |
| Step | Individual operation, e.g. `sh`, `junit`, `archiveArtifacts` |
| Workspace | Agent directory containing a particular build's files |
| Credential ID | Reference to a managed credential; avoid hard-coded secrets |
| `post` | Actions tied to completion/result, including cleanup/reporting |

Declarative pipelines use `pipeline { ... }`; Scripted pipelines are a more
general Groovy-based style. Pipeline steps and agent integrations depend on
installed plugins, so a Jenkinsfile's compatibility depends on that installation.

## Read this lab's pipeline

1. `agent { label 'lab-agent' }` allocates the separate trusted agent.
2. Prepare cleans its workspace and copies the mounted sample source.
3. Test runs Python tests and writes JUnit XML; a nonzero shell exit fails the stage.
4. Package runs only after prior stages succeed, builds a zipapp, and archives it.
5. `post { always { junit ... } }` retains test results even on the intended failure.
6. `cleanup { deleteDir() }` clears workspace files after reporting/archiving.

An **UNSTABLE** build can result from published failing test reports even if
the test command did not fail. This lab's test runner exits nonzero when its
test fails, so the intended bad build is **FAILURE**. **ABORTED** is a separate
outcome, e.g. cancellation/timeout; it is not accepted as the demonstrated failure.

The lab's reports/artifacts have different roles: JUnit answers which tests
passed/failed; a package is an output for later consumption. A package's
existence alone does not establish that all required quality gates passed.

## Jenkins and tools already in this repo

| Tool | Main responsibility |
|---|---|
| GitHub Actions | Repository-event automation with hosted/self-hosted runners |
| Jenkins | Extensible CI automation with controller/agents and plugin administration |
| Argo CD | Reconcile desired Kubernetes deployment state from Git |
| Argo Workflows | Run containerized task graphs on Kubernetes |
| Terraform | Plan/apply provider-managed resource changes using configuration/state |

Approximate CI vocabulary correspondence: workflow run ↔ Jenkins build,
runner ↔ agent, artifact upload ↔ `archiveArtifacts`. The job/stage models
are not identical. Both CI tools require explicit credentials and trust
boundaries; neither automatically makes deployments safe.

## Useful operations

```bash
docker compose -p devops-jenkins -f jenkins/compose.yaml ps
docker compose -p devops-jenkins -f jenkins/compose.yaml logs --tail 80 controller
docker compose -p devops-jenkins -f jenkins/compose.yaml logs --tail 80 agent
```

Use the job's console log to find the first failing stage, then inspect Test
Result and artifacts for that exact build number. A failed build's
`lastSuccessfulBuild` link points to an older run; do not mistake its package
for a new artifact from the failing run.

| Symptom | First check |
|---|---|
| Build queued forever | Agent online status, label, executor capacity |
| Agent connection rejected | Correct controller/agent secret pair and WebSocket settings |
| Unknown Pipeline step | Required plugin/version and step spelling |
| Jenkinsfile rejected | Declarative syntax/linter; distinguish from a runtime shell error |
| Test report absent | XML path relative to workspace, runner failures before report creation |
| Later stage skipped | First failed gate and `when` conditions |
| Artifact missing | Exact build result/number, archive path, retention policy |
| HTTP 403 for API POST | Authentication, permission, crumb/session; do not disable CSRF to bypass it |

Run builds off the controller; avoid mounting its home or the host Docker
socket into agents. Keep plugins reviewed/updated, limit concurrency/retention,
use timeouts, and treat untrusted branches separately from privileged jobs.
For production SCM access, use narrowly scoped managed credentials and
credential IDs; the current lab intentionally needs no GitHub credential.

Official: [using a Jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/),
[Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/),
[controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/),
[remote API](https://www.jenkins.io/doc/book/using/remote-access-api/),
[credentials](https://www.jenkins.io/doc/book/using/using-credentials/).
