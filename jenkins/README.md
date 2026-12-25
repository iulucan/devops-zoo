# Jenkins: controller, agent, pipeline, and recovery

A local Jenkins **2.580.2 LTS / Java 21** controller, one separate WebSocket
agent, and a Declarative pipeline for a tiny Python application. The controller
has **zero executors**. Only the agent executes build steps; it receives no
controller home or Docker socket mount.

Reference: [Jenkins cheat sheet](../docs/quick-reference/jenkins.md).
Check the concepts with the unscored [basic questions and answers](exercises/README.md).

## What is included

| File | Purpose |
|---|---|
| `Jenkinsfile` | Prepare → Test → Package; publish JUnit in `post`; clean workspace |
| `app/` | Small application, three behavior tests, dependency-free XML reporter |
| `Dockerfile`, `plugins.txt` | Fixed core image and required plugin version set |
| `bootstrap.groovy` | Trusted admin initialization: user, agent, and pipeline job |
| `compose.yaml`, `start-agent.sh` | Localhost UI and inbound agent using a secret file |
| `verify_runtime.py` | Check real Jenkins APIs, results, downloaded artifacts |
| `test_runtime.sh` | Build/run a disposable stack and remove its resources |

The job reads a **trusted local snapshot** mounted from this repo. It does not
clone a GitHub repository or configure a webhook/SCM credential.
`skipDefaultCheckout(true)` makes that explicit. Only the local Jenkins user
`iulucan` is created; its password is a lab password, not your GitHub password.

## Run locally

Requires Docker/Compose v2; the image build downloads pinned Jenkins plugins
and the agent's Python packages. From the repo root:

```bash
export JENKINS_ADMIN_PASSWORD='replace-with-your-local-lab-password'
export LAB_SOURCE_REVISION="$(git rev-parse HEAD)"
docker compose -p devops-jenkins -f jenkins/compose.yaml up --build -d
docker compose -p devops-jenkins -f jenkins/compose.yaml ps
```

Open `http://127.0.0.1:18080`, sign in as `iulucan` with the selected password,
and wait for `lab-agent` to become online. Open `lab-pipeline` and run:

1. `INJECT_FAILURE=false`: three tests pass; Package produces artifacts.
2. `INJECT_FAILURE=true`: one deliberately wrong test expectation fails;
   Package is skipped, while JUnit results remain available.
3. `INJECT_FAILURE=false`: successful tests and packaging return.

Inspect build console output, Test Result, and archived `dist/` files. The
application is unchanged across these runs; the boolean parameter controls
the intentional assertion defect used for diagnosis.

Artifacts are `demo.pyz`, `environment.json`, `SHA256SUMS`, and
`source-revision.txt`. Run the downloaded application with
`python3 demo.pyz`. The recorded revision labels the checkout; it is not a
signature or independent supply-chain attestation. Zipapp timestamps can
change bytes between separate builds.

Bootstrap code is trusted full-controller Groovy. Restart the controller to
reload this repo's Jenkinsfile into the job. Bootstrap also reapplies the lab
account password/configuration; this is a reproducible lab, not a general
production migration tool. Keep matching controller/bootstrap volumes together.

## Automated verification

```bash
bash jenkins/test_runtime.sh
```

The script uses a fresh project and port **18081** by default. Override
`JENKINS_PORT` if occupied. It checks:

- controller/agent executor separation and denied anonymous API reads;
- actual core/plugin versions and Declarative Jenkinsfile validation;
- three builds: SUCCESS → intended FAILURE → SUCCESS;
- JUnit test/failure counts, skipped packaging, no artifacts on the failed build;
- successful-build artifact filenames, SHA-256, source contents/revision,
  metadata, and execution of the downloaded Python zipapp;
- removal of its own containers, volumes, and network, including failure handling.

It saves a summary, plugin inventory, build consoles, and downloaded packages
under `.lab-output/jenkins/runtime`. The **Jenkins runtime lab** workflow retains
that evidence for seven days. Jenkins home, cookies, admin password, and agent
bootstrap secrets are not part of the artifact paths. Browser rendering and a
manual laptop stack run are separate checks; runtime results are linked in
the PR and [evidence index](../docs/lab-evidence.md).

## Cleanup and limits

```bash
docker compose -p devops-jenkins -f jenkins/compose.yaml down
# Remove this lab's stored jobs, history, credentials, and workspaces too:
docker compose -p devops-jenkins -f jenkins/compose.yaml down -v
unset JENKINS_ADMIN_PASSWORD LAB_SOURCE_REVISION
```

The UI binds only to localhost; no agent TCP port is published. Required
plugin versions are pinned in `plugins.txt`, installed with `--latest=false`,
and checked against the running inventory. The base image is tag-pinned;
OS package updates/image digests need separate review for stricter byte identity.
No notifications, GitHub commit statuses, deployment, Docker-in-Docker, or
production credentials are configured. Build retention is five builds.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [app/](app) | Small Python application and report-producing tests |
| [exercises/README.md](exercises/README.md) | Twenty unscored basic questions with explained answers |
| [Jenkinsfile](Jenkinsfile) | Declarative agent-side pipeline |
| [compose.yaml](compose.yaml) | Controller and separate WebSocket agent |
| [bootstrap.groovy](bootstrap.groovy) | Disposable security/job/agent bootstrap |
| [plugins.txt](plugins.txt) | Reviewed plugin version list |
| [test_runtime.sh](test_runtime.sh) | Stack lifecycle driver; verify_runtime.py checks builds/results |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
