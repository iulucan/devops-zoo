# 06 · Matrices, timeouts and concurrency

[← Previous](05-events-and-contexts.md) · [Station map](README.md#station-map) · [Next →](07-outputs-and-reuse.md)

> **Goal:** Keep parallel checks bounded and required gates meaningful.

[Lesson](../docs/pipeline-design.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-06.1 · How many combinations arise from two operating systems and two language versions?

<details>
<summary>Reveal answer and reasoning</summary>

Four before include/exclude adjustments. A matrix describes a product of axes, not four sequential steps in one shared runner.

</details>

### GHA-06.2 · What does `strategy.fail-fast: false` change?

<details>
<summary>Reveal answer and reasoning</summary>

It lets other matrix jobs continue when a matrix job fails instead of cancelling them through fail-fast behavior. It does not turn a failed job into a success or ignore a required failure.

</details>

### GHA-06.3 · How do max-parallel and timeout-minutes differ?

<details>
<summary>Reveal answer and reasoning</summary>

max-parallel limits concurrently running matrix jobs. timeout-minutes bounds a job's running time. Neither guarantees when an available runner will start a queued job.

</details>

### GHA-06.4 · Why include the branch/ref in a concurrency group for PR checks?

<details>
<summary>Reveal answer and reasoning</summary>

It allows obsolete runs for one ref to be cancelled without indiscriminately cancelling unrelated PR runs. Cancellation is a workflow scheduling choice, not rollback of external side effects.

</details>

### GHA-06.5 · Should every test use continue-on-error to keep packaging green?

<details>
<summary>Reveal answer and reasoning</summary>

No. Keep required checks blocking. Use continue-on-error only for intentionally optional checks with explicit reporting; otherwise packaging can consume unverified changes.

</details>

## Mini challenge

Run the complete block from the repository root in Bash with Python 3.10+ and Git 2.28+. It uses a fresh disposable workspace, makes no network request and never pushes a local commit.

```bash
(
set -eu
repo_root=$PWD
test -f "$repo_root/CONTRIBUTING.md"
work=$(mktemp -d "${TMPDIR:-/tmp}/actions-practice.XXXXXX")
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
python3 - <<'PY'
from itertools import product
cases=list(product(('ubuntu','windows'),('A','B')))
assert len(cases)==4
selected=[case for case in cases if case != ('windows','A')]
assert len(selected)==3
print('Product:',cases)
print('After one exclusion:',selected)
PY
)
```

<details>
<summary>Compare your observation</summary>

The simple fixture has four combinations, then three after excluding one. This demonstrates the Cartesian product only; it does not emulate all include/exclude rules or provision runners.

</details>

## Tip / trick

Keep experiments that may fail separate from required compatibility gates, and label their evidence clearly.

## Record and continue

Question IDs **GHA-06.1–.5** correspond to station **06** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) · [Project cheat sheet](../docs/commands.md)

[← Previous](05-events-and-contexts.md) · [Next →](07-outputs-and-reuse.md)
