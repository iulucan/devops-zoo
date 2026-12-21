# Recording a personal learning snapshot

[My Learning Progress](README.md) · [Docker workbook](../../docker/exercises/README.md)

For the simplest update route, follow the **[draft → edit → record guide](automation.md)**.
Its recording command updates the source record and charts together. This page
explains the scoring contract and the alternative direct JSON-editing route.

This record belongs to **iulucan**. It measures self-assessed Linux, Docker, GitHub Actions, Terraform and Kubernetes practice,
separately from authored lessons, CI results and GitHub contribution counts.
Linux, Docker, GitHub Actions, Terraform and Kubernetes have scored workbooks; other projects remain outside these metrics.
Use `--project linux`, `--project docker`, `--project github-actions`, `--project terraform` or `--project kubernetes` in the draft helper. Stored JSON
keys `00` / `01` and question IDs `D00-*` / `K01-*` retain their original topic
meanings, independently of the current topic folders. Linux uses `project: "linux"` and question IDs `LNX-*`. GitHub Actions uses
`project: "github-actions"` and question IDs `GHA-*`. Terraform uses
`project: "terraform"` and question IDs `TF-*`.

## What to record

The source of truth is [sessions.json](sessions.json). It starts with an empty
`sessions` list: no personal assessment has been supplied. Copy the complete
[Terraform session template](templates/terraform-session.json),
[Linux session template](templates/linux-session.json),
[GitHub Actions session template](templates/github-actions-session.json),
[Docker session template](templates/docker-session.json) or
[Kubernetes session template](templates/kubernetes-session.json) into that list after
working through its workbook. Keep the selected template’s `project` value unchanged.
Use a unique ID such as `docker-first-pass`, the actual session date, and optionally
the full source commit SHA. Replace the template date; it is a format example.

Each session is a **complete snapshot** of your current assessment. You may copy
your previous session and update it after a new assessment. A later snapshot does
not automatically inherit values from an earlier one. Keep sessions ordered by
date **within each project**; the last entry for that project wins when several
sessions share a date. Projects may be interleaved, and IDs must remain globally
unique. Append new sessions to preserve the history; correct mistakes in the existing entry when appropriate.

## Question scores

Every station has five ordered scores, corresponding to questions `.1` through `.5`.

| Value | Meaning |
| --- | --- |
| `null` | Not assessed yet; distinct from a wrong answer |
| `0` | Could not explain the answer |
| `1` | Partial explanation; needed a hint or correction |
| `2` | Explained the answer and its reason independently |

For example, `[2, 1, 0, null, null]` means **3 points, 3 questions assessed**.
It does not mean all five questions were attempted. A station has a maximum of
10 points; each project has a maximum of 100. Scores are not combined across
projects. Always read points together with question coverage. Self-assessment is not an exam grade or automatic code evaluation.

## Hands-on status

Track each mini challenge and the capstone independently:

| State | Meaning |
| --- | --- |
| `not_run` | Have not run the exercise |
| `observed` | Ran it with guidance and inspected the result |
| `reproduced` | Repeated it independently and explained the result |

Reading a solution does not change this status. A score of 100/100 does not imply
that commands were run. Notes are optional, single-line and at most 280 characters;
write a useful misconception or observation, never tokens or configuration dumps.

## Validate a saved record

From the repository root, using Python 3.10 or newer with no extra packages:

```bash
python3 scripts/learning_progress.py
python3 scripts/render_learning_progress.py --write
python3 scripts/render_learning_progress.py --check
python3 -m unittest discover -s scripts/tests -p 'test_learning_progress.py'
```

The validator rejects duplicate IDs/JSON keys, invalid dates, missing stations,
unexpected fields, booleans masquerading as scores and unsupported project IDs.
It validates the format; it cannot prove that someone performed the exercise.

The renderer refreshes the overview, separate per-topic Markdown pages
and fifteen SVG charts in this folder.
It uses no network calls, clock-derived scores or external image services. The
same record produces the same files. Commit `sessions.json`, the generated
`README.md`, `linux.md`, `docker.md`, `github-actions.md`, `terraform.md`, `kubernetes.md` and `assets/*.svg` together in a focused PR. `--check` reports stale
charts if data and the published dashboard differ. A browser edit to JSON alone
does not regenerate committed SVG files.

The history chart uses a fixed 0–100 scale, shows the latest 12 snapshots and
prints assessed question counts under dates. Empty assessments form gaps. Older
sessions remain in JSON. At equal dates, list order determines the latest entry for that project.

The Markdown [Terraform worksheet](../../terraform/exercises/progress-template.md),
[Linux worksheet](../../linux/exercises/progress-template.md),
[GitHub Actions worksheet](../../github-actions/exercises/progress-template.md),
[Docker worksheet](../../docker/exercises/progress-template.md)
and [Kubernetes worksheet](../../kubernetes/exercises/progress-template.md)
can still be used for private observations. Their ignored local copies do not update
the tracked JSON record. Enter only the assessment you want to publish here.
