# 07 · Outputs and reusable workflows

[← Previous](06-matrix-and-design.md) · [Station map](README.md#station-map) · [Next →](08-artifacts-and-cache.md)

> **Goal:** Trace one verified scalar from a step to its caller.

[Lesson](../docs/reusable-workflows.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-07.1 · Does writing `name=value` to GITHUB_OUTPUT automatically expose a workflow output?

<details>
<summary>Reveal answer and reasoning</summary>

It first creates an output for that step. Map it to a job output and, for a reusable workflow, declare a workflow_call output. The caller then reads the called job output through needs.

</details>

### GHA-07.2 · Can a reusable workflow be called from a normal `steps[].uses` entry?

<details>
<summary>Reveal answer and reasoning</summary>

A reusable workflow is called at the job level using jobs.<id>.uses. A composite action is a different reuse mechanism used as a step.

</details>

### GHA-07.3 · What makes a workflow callable as a reusable workflow?

<details>
<summary>Reveal answer and reasoning</summary>

It declares workflow_call and the inputs, secrets and outputs it exposes. Callers must satisfy that interface; declaring an output does not prove it contains a verified result.

</details>

### GHA-07.4 · Will writing an environment variable in one job automatically set it in another?

<details>
<summary>Reveal answer and reasoning</summary>

No. Use the supported output/data interfaces. A file-backed step environment update also affects subsequent steps, not the already-running shell that wrote it.

</details>

### GHA-07.5 · Why should the caller compare a returned verified_source_sha with its expected source?

<details>
<summary>Reveal answer and reasoning</summary>

It checks that the verification receipt refers to the intended candidate. A nonempty output could still identify the wrong revision; compare exact values after the verifier succeeds.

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
export GITHUB_OUTPUT="$work/step-output.txt"
source_sha=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
printf 'source_sha=%s\n' "$source_sha" >> "$GITHUB_OUTPUT"
python3 - <<'PY'
import os
from pathlib import Path
values=dict(line.split('=',1) for line in Path(os.environ['GITHUB_OUTPUT']).read_text().splitlines())
assert values['source_sha']=='a'*40
print('Local environment-file payload:',values)
print('Job/workflow output mappings still require actual Actions execution.')
PY
)
```

<details>
<summary>Compare your observation</summary>

One single-line step-output payload contains the expected SHA-shaped fixture. The real reusable workflow separately maps step → job → workflow → caller and validates its receipt in CI.

</details>

## Tip / trick

Keep outputs small and nonsecret. Pass a boolean input as a boolean, and avoid passing credentials through output strings.

## Record and continue

Question IDs **GHA-07.1–.5** correspond to station **07** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) · [Project cheat sheet](../docs/commands.md)

[← Previous](06-matrix-and-design.md) · [Next →](08-artifacts-and-cache.md)
