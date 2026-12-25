# Jenkins · basic questions and answers

[Jenkins lab](../README.md) · [Quick reference](../../docs/quick-reference/jenkins.md) · [Jenkinsfile](../Jenkinsfile) · [Verification boundaries](../../docs/lab-evidence.md)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions check the concepts behind the [controller, agent and pipeline
lab](../README.md); you do not need to run anything to use this page. They are
not connected to the [learning progress](../../docs/progress/README.md) records,
so no score is stored and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written at the level of the general, public Jenkins
documentation. Where an answer ends with **Checked locally**, the command was
really run and the result was observed. Answers without that line are
explanations only; this repository has not demonstrated them here. No Jenkins
controller was started for this page, so statements about how Jenkins behaves
are explanations, not observations. See the
[verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--controller-agents-and-jobs) | Controller, agents, executors, jobs and parameters |
| [02](#02--pipeline-as-code) | Jenkinsfile, Declarative syntax, stages, `post` and options |
| [03](#03--results-reports-and-artifacts) | Build results, test reports, artifacts and diagnosis |
| [04](#04--security-plugins-and-operations) | Credentials, access, plugins, trust and tool comparison |

## 01 · Controller, agents and jobs

### JNK-01.1 · What is Jenkins used for in a CI/CD workflow?

<details>
<summary>Reveal answer and reasoning</summary>

Jenkins is an automation server. It runs jobs that check out code, build it,
run tests, package results and report outcomes, either on a schedule, on a
trigger or when a person starts a build. Much of its functionality comes from
plugins, so what a given installation can do depends on which plugins it has.

</details>

### JNK-01.2 · What is the difference between the controller and an agent, and why keep builds off the controller?

<details>
<summary>Reveal answer and reasoning</summary>

The controller coordinates: it holds configuration, schedules builds, stores
credentials and keeps build history. An agent is a separate machine or
container that executes the build steps. Build code can be untrusted or buggy,
so running it on the controller would put credentials and configuration within
its reach. The recommended practice is to give the controller no executors and
run builds on agents.

**Checked locally:** `docker compose config` for the lab's `compose.yaml`
(rendered only, no containers started) listed the agent's volumes as its own
work folder, a read-only bootstrap folder and the lab source mounted read-only.
It listed no controller home and no Docker socket. Docker 29.8.2, 2026-12-25.

</details>

### JNK-01.3 · What are an executor, a node and a label?

<details>
<summary>Reveal answer and reasoning</summary>

A node is a machine (or container) that can run builds, and the controller is
a node as well. An executor is one slot on a node that can run one build task
at a time. A label is a tag on a node; a pipeline asks for matching nodes with
`agent { label '...' }`. If no online node with that label has a free
executor, the build waits in the queue.

</details>

### JNK-01.4 · What are a job, a build and a workspace?

<details>
<summary>Reveal answer and reasoning</summary>

A job is the configured work item (its definition, parameters and history). A
build is one execution of that job, with its own number, result and logs. The
workspace is the directory on the agent where that build's files live while it
runs. Clearing it at the end, for example with `deleteDir()`, avoids leaking
files from one build into the next.

</details>

### JNK-01.5 · How do build parameters reach the pipeline, and what type are they?

<details>
<summary>Reveal answer and reasoning</summary>

Parameters declared in the `parameters` block are available as `params.NAME`.
Values copied into environment variables are always strings, so a boolean
parameter becomes the text `true` or `false`; compare it as text in a shell
step or test, not as a boolean. The lab uses this to switch an intentional
test failure on and off.

**Checked locally:** the lab's Test stage command (`python3 run_tests.py`),
run in a scratch folder outside Jenkins, passed all 3 tests with no variable
and failed one test with exit code 1 when `INJECT_FAILURE=true` was set in
the environment. Python 3.9.6, 2026-12-25.

</details>

## 02 · Pipeline as code

### JNK-02.1 · What is a Jenkinsfile, and why keep it in Git?

<details>
<summary>Reveal answer and reasoning</summary>

A Jenkinsfile is a text file that defines a pipeline. Keeping it in version
control means pipeline changes are reviewed, versioned and reproducible, like
application code, instead of living only in settings clicked together in the
web interface. This lab mounts a trusted local snapshot of the file rather than
cloning a repository.

</details>

### JNK-02.2 · What is the difference between Declarative and Scripted Pipeline?

<details>
<summary>Reveal answer and reasoning</summary>

Declarative Pipeline uses a fixed, structured `pipeline { ... }` syntax with
sections such as `agent`, `stages`, `options` and `post`, and Jenkins can
validate its structure. Scripted Pipeline is plain Groovy with more freedom and
less guard rails. Start with Declarative and use scripted code only where you
need its flexibility.

</details>

### JNK-02.3 · What is the difference between a stage and a step, and what makes a stage fail?

<details>
<summary>Reveal answer and reasoning</summary>

A stage is a named phase such as Test or Package. A step is a single action
inside it, for example `sh`, `junit` or `archiveArtifacts`. A shell step fails
when its command exits with a nonzero status, and that fails the stage. By
default the pipeline then skips the remaining stages and runs the `post`
sections.

**Checked locally:** the Test stage command exited with status 1 when one test
failed and with status 0 when all tests passed (see JNK-01.5). Whether Jenkins
then skips the later stages was not observed here.

</details>

### JNK-02.4 · What are `post` conditions, and why publish test results in `always`?

<details>
<summary>Reveal answer and reasoning</summary>

`post` holds actions that run after the stages, selected by the outcome:
`always`, `success`, `failure`, `unstable`, `aborted`, `changed` and others.
`cleanup` runs last, after the other conditions, which makes it suitable for
removing the workspace. Test reports matter most when tests fail, so
publishing them in `always` keeps the results available for diagnosis.

**Checked locally:** the lab's test runner wrote its JUnit XML report even when a
test failed (`failures="1"` in the file) and then exited with status 1. This
shows the report exists to be published; Jenkins itself was not run. Python 3.9.6,
2026-12-25.

</details>

### JNK-02.5 · What do `timeout`, `disableConcurrentBuilds`, `buildDiscarder` and `skipDefaultCheckout` do?

<details>
<summary>Reveal answer and reasoning</summary>

`timeout` aborts a build that runs too long. `disableConcurrentBuilds` stops two
builds of the same job from running at once. `buildDiscarder` limits how many
old builds and artifacts are kept. `skipDefaultCheckout` stops Jenkins from
checking out source automatically, so the pipeline decides explicitly how it
gets its files. Each one bounds time, resources or trust.

</details>

## 03 · Results, reports and artifacts

### JNK-03.1 · What do SUCCESS, UNSTABLE, FAILURE and ABORTED mean?

<details>
<summary>Reveal answer and reasoning</summary>

SUCCESS means everything passed. FAILURE means a step failed hard. UNSTABLE
means the build completed but something marked it as not fully good, typically
test results that contain failures. ABORTED means the build was stopped before
finishing, for example by a person or a timeout. Treat them as different
signals, and do not treat an aborted build as proof of a test failure.

</details>

### JNK-03.2 · Why was the Package stage skipped on the failing build?

<details>
<summary>Reveal answer and reasoning</summary>

Stages run in order and a failed stage stops the ones after it. The Test stage
failed, so Package never started, and no new artifacts were produced. That is
the point of a quality gate: a package should only come from a build whose
tests passed.

</details>

### JNK-03.3 · How are a test report and an archived artifact different?

<details>
<summary>Reveal answer and reasoning</summary>

A test report (for example JUnit XML) says which tests passed or failed and is
read by people and tools to judge quality. An artifact is a file produced by
the build, such as a package, that something else may use later. An artifact
existing does not prove that all checks passed; look at the build result and
test report for the same build number.

</details>

### JNK-03.4 · Can you rely on identical bytes when you build the same source twice?

<details>
<summary>Reveal answer and reasoning</summary>

Not automatically. Archives can embed timestamps and other details, so two
builds of the same source may differ in bytes. A checksum file such as
`SHA256SUMS` lets you verify a download against that build's output. A recorded
source revision labels where the build came from; it is not a signature or an
independent supply-chain proof.

**Checked locally:** the lab's zipapp command, run twice on the same source in a
scratch folder with only the file's timestamp touched in between, produced two
different SHA-256 values. Python 3.9.6, 2026-12-25.

</details>

### JNK-03.5 · A build failed. How do you find out why?

<details>
<summary>Reveal answer and reasoning</summary>

Open that build's console log and find the first stage or step that failed;
later errors are often consequences. Then check the test result and artifacts
of the same build number. The job's `lastSuccessfulBuild` link points to an
older run, so a package found there did not come from the failing build.

</details>

## 04 · Security, plugins and operations

### JNK-04.1 · How should credentials be used in a pipeline?

<details>
<summary>Reveal answer and reasoning</summary>

Store them in Jenkins' credentials store and refer to them by credential ID,
for example with the `withCredentials` step, instead of writing them in the
Jenkinsfile. Jenkins masks bound secrets in logs, but masking is not a
guarantee, so avoid printing them and give each credential the narrowest scope
that works. This lab intentionally needs no external credential.

</details>

### JNK-04.2 · Why is anonymous access denied, and why not disable CSRF protection when an API call returns 403?

<details>
<summary>Reveal answer and reasoning</summary>

An open controller lets anyone read job data or start builds. A 403 on a POST
request usually means the request lacked authentication, permission or a valid
crumb (Jenkins' CSRF token); fix the request instead of turning protection off.
For a local lab, binding the web interface to the loopback address keeps it
off the network.

**Checked locally:** `docker compose config` published the controller's port 8080
only on host address `127.0.0.1` (port 18080), and refused to render at all
until `JENKINS_ADMIN_PASSWORD` was set. Rendering used a placeholder value and
started no containers. Docker 29.8.2, 2026-12-25.

</details>

### JNK-04.3 · What do plugins have to do with a Jenkinsfile that works on one controller and not on another?

<details>
<summary>Reveal answer and reasoning</summary>

Pipeline steps come from plugins. If a step is "unknown", the plugin that
provides it is probably missing, too old or misspelled. Pinning plugin
versions, as `plugins.txt` does, makes an installation reproducible, and
updating them regularly matters because plugins are a common source of
vulnerabilities.

</details>

### JNK-04.4 · Why is a controller initialization script dangerous, and what is the Groovy sandbox?

<details>
<summary>Reveal answer and reasoning</summary>

Groovy run by the controller itself, such as the lab's bootstrap script, has
full control over Jenkins and can change security settings and credentials, so
only trusted code may be placed there. Pipeline scripts normally run in a
sandbox that restricts which methods they may call, and an administrator must
approve anything beyond it. The sandbox limits what a Jenkinsfile can do; it
does not make untrusted code safe to run on the controller.

</details>

### JNK-04.5 · How does Jenkins compare with GitHub Actions?

<details>
<summary>Reveal answer and reasoning</summary>

Both automate builds and tests from definitions kept in Git. Actions is tied to
repository events and offers hosted runners; Jenkins is self-hosted, runs on
controllers and agents you operate, and is extended through plugins. Rough
equivalents are workflow run and build, runner and agent, artifact upload and
`archiveArtifacts`, but their job and stage models are not identical. Both
need explicit credentials and trust boundaries.

</details>

## What was checked

The **Checked locally** notes come from Python 3.9.6 and Docker 29.8.2 on
macOS on 2026-12-25. The lab itself runs Jenkins 2.580.2 LTS with a Debian
agent, so versions differ. Only these were run: the lab's test runner and
package commands as plain shell commands in a scratch folder outside the
repository, and `docker compose config` to render the compose file. No Jenkins
controller, agent container or pipeline was started, and the Jenkinsfile
syntax was not validated by Jenkins, so everything about how Jenkins behaves is
explanation only. The runtime behavior is covered by the lab's
[runtime script](../test_runtime.sh) and its CI evidence.

Sources:
[Using a Jenkinsfile](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/),
[Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/),
[Managing nodes](https://www.jenkins.io/doc/book/managing/nodes/),
[Controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/),
[Security](https://www.jenkins.io/doc/book/security/),
[Remote access API](https://www.jenkins.io/doc/book/using/remote-access-api/),
[Credentials](https://www.jenkins.io/doc/book/using/using-credentials/),
[Managing plugins](https://www.jenkins.io/doc/book/managing/plugins/).
Reference review: **2026-12-25**; use documentation matching your installed version.

[Jenkins lab](../README.md) · [Quick reference](../../docs/quick-reference/jenkins.md)
