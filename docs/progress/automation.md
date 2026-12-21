# Updating and verifying your dashboard

[My Learning Progress](README.md) · [Scoring and record format](recording.md) ·
[Workflow runs](https://github.com/iulucan/devops-zoo/actions/workflows/learning-progress.yml)

## Choose your project

| Topic | Current folder | Recommended selector | Stored assessment key |
| --- | --- | --- | --- |
| [Linux](../../linux/exercises/README.md) | `linux` | `--project linux` | `linux` |
| [Docker](../../docker/exercises/README.md) | `docker` | `--project docker` (default) | `00` |
| [GitHub + Actions](../../github-actions/exercises/README.md) | `github-actions` | `--project github-actions` | `github-actions` |
| [Terraform](../../terraform/exercises/README.md) | `terraform` | `--project terraform` | `terraform` |
| [Kubernetes](../../kubernetes/exercises/README.md) | `kubernetes` | `--project kubernetes` | `01` |

Folders now use stable topic names. Stored assessment keys and question
IDs keep their original meanings so old records and drafts are never relabeled.
The legacy `--project 00` / `--project 01` aliases still mean Docker / Kubernetes,
respectively; use topic names for new commands rather than a folder number.
Each topic has its own latest scores and history. Session IDs remain globally
unique, so use prefixes such as `docker-` or `k8s-`.

## Your first session

Use Python 3.10 or newer from the repository root. No package installation,
Docker startup, GitHub token or network access is needed for these commands.
Choose the real date of your practice and a unique session ID:

```bash
python3 scripts/record_learning_session.py prepare \
  --id docker-first-pass --date YYYY-MM-DD
```

Replace `YYYY-MM-DD` before running. The command creates
`.lab-output/learning-progress/docker-first-pass.json`, which Git ignores.
It does not change your published record. Open that draft in your editor, fill
the five scores for each station you assessed, and record actual mini-challenge
and capstone states. Leave unassessed answers as `null`; the note is optional.

For example, a single station object could look like this **after an assessment**:

```json
"01": {
  "scores": [2, 1, 0, null, null],
  "practice": "observed"
}
```

This is a format example, not your recorded result. Save your real draft, then:

```bash
python3 scripts/record_learning_session.py record \
  .lab-output/learning-progress/docker-first-pass.json
git diff -- docs/progress
```

The `record` command validates the entire new history, appends the snapshot and
refreshes the project overview, all five project pages and all fifteen charts. It
does not commit or push. Review the diff and include the source record and
generated files together in your PR. A duplicate ID or invalid score is rejected
before any published record or chart changes. An existing private draft is never
overwritten by `prepare`.

## Kubernetes example

```bash
python3 scripts/record_learning_session.py prepare \
  --project kubernetes --id k8s-first-pass --date YYYY-MM-DD
```

Replace the date. Edit `.lab-output/learning-progress/k8s-first-pass.json`, then:

```bash
python3 scripts/record_learning_session.py record \
  .lab-output/learning-progress/k8s-first-pass.json
```

The draft retains the stored Kubernetes key `project: "01"`; that key is not a folder identifier. Its five scores per station follow the
Kubernetes workbook question order. Recording it preserves Docker assessments.
The record command reads the project from the filled draft; it does not require
another project option.

## Linux example

```bash
python3 scripts/record_learning_session.py prepare \
  --project linux --id linux-first-pass --date YYYY-MM-DD
```

Replace the date with your real practice date. Edit the ignored
`.lab-output/learning-progress/linux-first-pass.json` draft, then:

```bash
python3 scripts/record_learning_session.py record \
  .lab-output/learning-progress/linux-first-pass.json
```

Linux uses the semantic stored key `linux` and question IDs `LNX-*`.
It does not reuse the historical Docker key `00`, while its folder is named `linux`. Linux scores/history remain independent of Docker and Kubernetes.
Use `--project linux --copy-latest` only when explicitly reassessing an earlier
Linux snapshot. A successful workbook CI run supplies no personal score.

## GitHub Actions example

```bash
python3 scripts/record_learning_session.py prepare \
  --project github-actions --id actions-first-pass --date YYYY-MM-DD
```

Replace the date with your actual assessment date. Edit the ignored draft, then:

```bash
python3 scripts/record_learning_session.py record \
  .lab-output/learning-progress/actions-first-pass.json
```

This topic uses the stable semantic key `github-actions` and `GHA-*` question
IDs. Its ten station scores and local practice states remain independent of
Linux, Docker and Kubernetes. Use `--project github-actions --copy-latest` only
when explicitly carrying forward an earlier assessment of this same topic.
A successful Actions pipeline or local capstone does not fill personal scores.

## Terraform example

```bash
python3 scripts/record_learning_session.py prepare \
  --project terraform --id terraform-first-pass --date YYYY-MM-DD
```

Use the actual date of your assessment. Edit the ignored draft, then:

```bash
python3 scripts/record_learning_session.py record \
  .lab-output/learning-progress/terraform-first-pass.json
```

The stable topic key `terraform` and `TF-*` question IDs are independent of
folder numbers. No CLI installation, plan/apply, recipe test or CI result
changes personal scores automatically. Use `--project terraform --copy-latest`
only when explicitly reassessing a prior Terraform snapshot.

## Your next assessment

By default, `prepare` starts blank. To explicitly keep your last known scores
while reassessing a topic, request a copy:

```bash
python3 scripts/record_learning_session.py prepare \
  --id docker-second-pass --date YYYY-MM-DD --copy-latest
```

Replace the date, edit the draft, and record it as above using its new filename.
Copied scores/practice states are your previous assessment; review them before
publishing the new snapshot. The helper clears the old note and revision. Set
the new source revision if you want to record it. For Kubernetes, include
`--project kubernetes` and a new `k8s-` ID. A copy comes only
from the selected project, even if another project has the most recent global
entry. If the selected project has no session yet, omit `--copy-latest`.

If you need to correct an older entry, edit `sessions.json` directly and run:

```bash
python3 scripts/learning_progress.py
python3 scripts/render_learning_progress.py --write
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
python3 scripts/render_learning_progress.py --check
```

If a disk/permission failure interrupts generation, fix that issue, inspect
`sessions.json` and rerun the renderer. Files are replaced individually; the
entire dashboard is not a single filesystem transaction. The freshness check
detects a mismatched record and chart set.

## What GitHub Actions does

The [workflow](../../.github/workflows/learning-progress.yml) runs for relevant
PRs, pushes to `main`, and manual **Run workflow** requests. It:

1. Runs the focused validator, renderer and recording regression suite.
2. Validates your real JSON record.
3. Generates a fresh chart preview and checks that committed files match it.
4. Publishes a run summary with personal points and question/practice coverage.
5. Uploads `learning-progress-preview-<run-id>-<attempt>` for 14 days.

Open a workflow run to read its summary or download its artifact. The artifact
contains `assets/*.svg`, generated Markdown and the input `sessions.json`.
The SVGs can be opened directly; the Markdown is intended for its repository
location, so relative workbook links need the repository beside it.

A JSON-only browser edit can produce a **stale-chart failure**. Download the
fresh preview to inspect it, then regenerate locally or update the generated
Markdown and SVG files from that same revision in the PR. The workflow never
silently publishes a dashboard that differs from the checked-in source record.

The workflow has `contents: read`, retains no Git credentials and never writes
commits, creates PRs or grades answers. Published charts update through your
reviewed commits using `iulucan`; no second account or bot identity is required.
Successful CI verifies the tracking tool, not personal mastery. It also does not
increase recorded question scores or count GitHub contributions.

Official references: [workflow triggers](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow),
[workflow permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions),
[job summaries](https://docs.github.com/en/actions/reference/workflow-commands-for-github-actions#adding-a-job-summary),
and [workflow artifacts](https://docs.github.com/en/actions/how-tos/writing-workflows/choosing-what-your-workflow-does/storing-and-sharing-data-from-a-workflow).
