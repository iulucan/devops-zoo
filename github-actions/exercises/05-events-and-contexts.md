# 05 · Events, contexts and expressions

[← Previous](04-jobs-and-dependencies.md) · [Station map](README.md#station-map) · [Next →](06-matrix-and-design.md)

> **Goal:** Identify the source revision and trust boundary for a run.

[Lesson](../docs/workflow-mechanics.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-05.1 · Where must an executable GitHub Actions workflow live?

<details>
<summary>Reveal answer and reasoning</summary>

In the repository's .github/workflows directory with a supported YAML extension. A YAML example stored in this exercise directory does not become an active workflow.

</details>

### GHA-05.2 · What differs between pull_request and workflow_dispatch?

<details>
<summary>Reveal answer and reasoning</summary>

The first responds to configured PR activity. The second permits manual dispatch with declared inputs and requires the workflow to exist on the default branch. Event payloads and available context values differ.

</details>

### GHA-05.3 · On a normal pull_request run, is github.sha always the source branch head?

<details>
<summary>Reveal answer and reasoning</summary>

No. It commonly identifies the PR merge ref used for testing. The source head is available through the PR payload. Choose one identity deliberately and preserve it through artifact verification.

</details>

### GHA-05.4 · Do `$GITHUB_SHA` and `${{ github.sha }}` expand in the same place?

<details>
<summary>Reveal answer and reasoning</summary>

The shell expands the environment variable during a run step. GitHub evaluates the expression in workflow processing for the applicable field. Context availability depends on where the expression is used.

</details>

### GHA-05.5 · If both branch and path filters are configured, is matching either enough?

<details>
<summary>Reveal answer and reasoning</summary>

Both configured filter categories must match. A workflow filtered out before running can leave a required check pending; design required-check policies together with trigger rules.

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
payload={'pull_request': {'head': {'sha': 'a'*40}}, 'tested_merge_sha': 'b'*40}
head=payload['pull_request']['head']['sha']
tested=payload['tested_merge_sha']
assert head != tested
print('Source head:',head)
print('Tested merge identity:',tested)
print('Fixture values only; this does not create a GitHub event.')
PY
)
```

<details>
<summary>Compare your observation</summary>

The fixture deliberately gives the PR head and tested merge different identities. In a real run inspect the event, checkout configuration and source file recorded with the artifact.

</details>

## Tip / trick

For fork PRs and other untrusted changes, review token/secret exposure before choosing an event. An event name alone does not make executed code trusted.

## Record and continue

Question IDs **GHA-05.1–.5** correspond to station **05** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [Project cheat sheet](../docs/commands.md)

[← Previous](04-jobs-and-dependencies.md) · [Next →](06-matrix-and-design.md)
