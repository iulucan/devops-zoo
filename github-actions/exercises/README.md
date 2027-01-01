# GitHub + Actions practice studio

![GitHub and Actions practice studio: propose, verify, transfer, explain](assets/practice-studio.svg)

[Project guide](../README.md) · [Quick recall](quick-check.md) · [Capstone](capstone.md) · [Worksheet](progress-template.md) · [My Learning Progress](../../docs/progress/github-actions.md)

**50 explained questions · 10 stations · 10 local mini challenges · one artifact diagnosis capstone**

Practice the collaboration and automation decisions behind the YAML. Predict the
result, open its explanation, run a bounded experiment and retain one observation.
Hidden answers keep each page easy to scan. The station table and text worksheet
remain useful without viewing the SVG graphics.

## Choose a route

| Intent | Route |
| --- | --- |
| Five-minute refresh | [Ten extra scenarios](quick-check.md); choose two weak stations |
| Build the foundations | Follow the station map in order |
| Diagnose a candidate | [Capstone: valid checksum, wrong source](capstone.md) |
| Read real Actions evidence | [Working pipeline](../docs/actions-lab.md) and [actual failed-job record](../docs/failed-job-evidence.md) |
| Track your learning | [Worksheet](progress-template.md) and [separate topic charts](../../docs/progress/github-actions.md) |

## Station map

| Station | Question page | Outcome |
| --- | --- | --- |
| 01 | [Git snapshots and staging](01-git-and-staging.md) | Predict which version is in HEAD, the index and the working tree. |
| 02 | [Branches, merges and recovery](02-branches-and-recovery.md) | Choose a reversible repair for shared history. |
| 03 | [Issues, PRs and review](03-pull-requests.md) | Make a concrete change reviewable and connect it to its acceptance criteria. |
| 04 | [CI concepts and job dependencies](04-jobs-and-dependencies.md) | Draw the gates before adding workflow syntax. |
| 05 | [Events, contexts and expressions](05-events-and-contexts.md) | Identify the source revision and trust boundary for a run. |
| 06 | [Matrices, timeouts and concurrency](06-matrix-and-design.md) | Keep parallel checks bounded and required gates meaningful. |
| 07 | [Outputs and reusable workflows](07-outputs-and-reuse.md) | Trace one verified scalar from a step to its caller. |
| 08 | [Artifacts, checksums and caches](08-artifacts-and-cache.md) | Verify the candidate you downloaded, independently of build caches. |
| 09 | [Permissions and untrusted inputs](09-security.md) | Treat event text as data and keep verification permissions small. |
| 10 | [Failure diagnosis and delivery boundaries](10-diagnosis-and-delivery.md) | Explain the first failure and prove the specific repair. |

## Run safely and interpret the evidence

Read the questions without tools. Local mini challenges use **Bash, Python
3.10+ and Git 2.28+** from the repository root, on macOS or Linux. Each complete
block uses a new temporary workspace and an EXIT trap to remove only that
workspace. No GitHub token, Docker daemon, cloud account or remote push is
needed. Git drills configure only their disposable repository with the intended
`iulucan <ggitechno@gmail.com>` identity; they do not alter global Git settings.

The snippets model specific ideas. Python dependency fixtures do not interpret
GitHub YAML, evaluate expressions, enforce permissions or provision runners.
The local output-file exercise does not itself create a real job output. Follow
the linked live workflow and its check results for those execution claims.
Uncatchable interruption may prevent cleanup; inspect the exact owned temporary
path before removing anything left from your session.

From the repository root, run all ten bounded snippets and the local capstone:

```bash
python3 github-actions/exercises/verify_workbook.py --run-drills
```

The verifier checks question identities and shell syntax, executes the local
drills, and verifies exact capstone outcomes. Its retained summary is under
ignored `.lab-output/actions-workbook/`. It does not grade your answers.

## Score the explanation, then record actual practice

| Score / state | Meaning |
| --- | --- |
| `null` | Question not assessed |
| 0 | Needed the explanation |
| 1 | Main idea correct, but needed a hint or missed a condition |
| 2 | Predicted and explained independently |
| `not_run` / `observed` / `reproduced` | Separate mini-challenge/capstone practice status |

Five questions per station give ten points; ten stations give **100 points**.
Quick-recall prompts are extra practice outside those fifty questions. Authored
content, local scratch commits and passing CI never award personal points.

```bash
python3 scripts/record_learning_session.py prepare \
  --project github-actions --id actions-first-pass --date YYYY-MM-DD
```

Replace the date with your real practice date, fill only assessed questions in
the ignored draft, then follow the [recording guide](../../docs/progress/automation.md#github-actions-example).
This topic uses the stable semantic key `github-actions` and question IDs `GHA-*`,
independently of folder numbers and historical Docker/Kubernetes keys.

## Extra basic questions

For Git, GitHub and Actions subjects the ten stations do not ask about (`stash`,
`reset`, `reflog`, `cherry-pick`, CODEOWNERS, Dependabot, `schedule`,
`GITHUB_TOKEN`, service containers, runners), see the unscored
[extra basic questions](extra-basics.md). They are outside the fifty scored
questions and the progress records.

## Real pipeline boundary

The existing [workflow](../../.github/workflows/cicd-learning.yml) runs the actual
Go matrix and failure/recovery drill, builds a candidate, transfers it to a fresh
runner, calls the [reusable verifier](../../.github/workflows/reusable-artifact-verify.yml),
checks actual HTTP and compares its returned source receipt. The workbook adds
a separate lightweight verification job with downloadable local-drill evidence.
Neither the local models nor this pipeline performs a production deployment.

References reviewed **2026-11-13**: [Git](https://git-scm.com/docs),
[Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
[reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows),
[secure use](https://docs.github.com/en/actions/reference/security/secure-use).
Consult current documentation for installed action/runner versions and account policies.
