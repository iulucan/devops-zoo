# 04 · CI concepts and job dependencies

[← Previous](03-pull-requests.md) · [Station map](README.md#station-map) · [Next →](05-events-and-contexts.md)

> **Goal:** Draw the gates before adding workflow syntax.

[Lesson](../docs/concepts.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-04.1 · How do CI, continuous delivery and continuous deployment differ?

<details>
<summary>Reveal answer and reasoning</summary>

CI integrates changes with automated verification. Continuous delivery keeps a release candidate deployable with a release decision. Continuous deployment automates production release after gates. A build alone does not demonstrate either deployment behavior.

</details>

### GHA-04.2 · Are separate jobs guaranteed to run in their YAML order?

<details>
<summary>Reveal answer and reasoning</summary>

No. Jobs without dependencies can run independently. Use needs to express required predecessors. Steps within a job execute in their declared order subject to their conditions.

</details>

### GHA-04.3 · What happens to a normal job with `needs: test` if test fails?

<details>
<summary>Reveal answer and reasoning</summary>

The dependent job is normally skipped. Conditions can alter this; inspect the actual job result. An expected failure handled inside a passing script does not make its GitHub job fail.

</details>

### GHA-04.4 · Is a successful HTTP smoke test proof that production was deployed?

<details>
<summary>Reveal answer and reasoning</summary>

It proves only the response from the endpoint and candidate actually tested. This repository tests a downloaded binary on a runner; registry publication and deployment are separate boundaries.

</details>

### GHA-04.5 · Why can one job not rely on another job's working directory?

<details>
<summary>Reveal answer and reasoning</summary>

GitHub-hosted jobs use separate runner environments. Transfer files through an explicit artifact and scalar results through outputs. Self-hosted runner leftovers should not become an implicit interface.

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
# A small dependency model, not a GitHub workflow interpreter.
results={'test':'failure'}
needs={'package':'test','smoke':'package'}
for job,dependency in needs.items():
    results[job]='success' if results[dependency]=='success' else 'skipped'
assert results=={'test':'failure','package':'skipped','smoke':'skipped'}
print(results)
PY
)
```

<details>
<summary>Compare your observation</summary>

The two modeled downstream jobs are skipped after a failing test. Compare this explanation with the project's recorded real failed-job evidence; this Python model does not run the Actions scheduler.

</details>

## Tip / trick

Name the boundary in your evidence: tested source, downloaded artifact, verified HTTP or deployed release.

## Record and continue

Question IDs **GHA-04.1–.5** correspond to station **04** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Project cheat sheet](../docs/commands.md)

[← Previous](03-pull-requests.md) · [Next →](05-events-and-contexts.md)
