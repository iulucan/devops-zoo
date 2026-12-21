# 10 · Failure diagnosis and delivery boundaries

[← Previous](09-security.md) · [Station map](README.md#station-map) · [Capstone →](capstone.md)

> **Goal:** Explain the first failure and prove the specific repair.

[Lesson](../docs/failure-diagnosis.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-10.1 · Why identify the first failing step rather than editing every skipped job?

<details>
<summary>Reveal answer and reasoning</summary>

Downstream jobs may be skipped because of the original dependency failure. Diagnose setup, compilation, test assertions and artifact selection separately before changing gates.

</details>

### GHA-10.2 · Does an expected assertion failure inside a passing recovery script demonstrate a failed GitHub job?

<details>
<summary>Reveal answer and reasoning</summary>

No. The script handles that failure and exits successfully after verifying recovery. Actual failed/skipped job behavior requires run evidence from genuinely failing jobs.

</details>

### GHA-10.3 · When does `if: always()` help with diagnostics?

<details>
<summary>Reveal answer and reasoning</summary>

It can attempt a diagnostic step after prior failure/cancellation according to workflow conditions. It does not create logs that never existed or guarantee artifact upload after every runner/network failure.

</details>

### GHA-10.4 · What should you check before rerunning a failed release job?

<details>
<summary>Reveal answer and reasoning</summary>

Identify whether the failure is transient and whether side effects already occurred. Repeating a wrong assertion or a non-idempotent publication can reproduce or worsen the problem.

</details>

### GHA-10.5 · Where does this repository's main Actions lab end?

<details>
<summary>Reveal answer and reasoning</summary>

At a downloaded candidate that passed checksums, exact source identity, HTTP checks and a returned receipt. It does not publish a registry image, approve an environment or deploy production; GitOps continues in the Argo project.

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
from pathlib import Path
Path('failure.log').write_text('setup: ok\ntest: expected broken, got ok\npackage: skipped\n')
lines=Path('failure.log').read_text().splitlines()
assert lines[1]=='test: expected broken, got ok'
print('First cause:',lines[1])
print('Downstream consequence:',lines[2])
print('Synthetic fixture only; compare the linked real failed-job record.')
PY
)
```

<details>
<summary>Compare your observation</summary>

The synthetic log identifies a test expectation mismatch before the packaging consequence. Run the existing isolated Go failure/recovery driver or inspect its actual CI artifact for real test evidence.

</details>

## Tip / trick

Keep the original assertion message and the recovered result together. Do not add a blanket ignore to make a required gate green.

## Record and continue

Question IDs **GHA-10.1–.5** correspond to station **10** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) · [Project cheat sheet](../docs/commands.md)

[← Previous](09-security.md) · [Capstone →](capstone.md)
