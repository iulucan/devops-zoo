# 03 · Issues, PRs and review

[← Previous](02-branches-and-recovery.md) · [Station map](README.md#station-map) · [Next →](04-jobs-and-dependencies.md)

> **Goal:** Make a concrete change reviewable and connect it to its acceptance criteria.

[Lesson](../docs/github-collaboration.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-03.1 · How do an issue and a pull request serve different purposes?

<details>
<summary>Reveal answer and reasoning</summary>

An issue records a problem, discussion and acceptance criteria. A PR proposes a branch change with a reviewable diff. Link them so completion can be evaluated against the original scope.

</details>

### GHA-03.2 · Does an approved review prove the latest PR head passed CI?

<details>
<summary>Reveal answer and reasoning</summary>

No. A review and a check run are different evidence. Identify the exact current head, relevant checks and repository rules before merging; new commits may require renewed review.

</details>

### GHA-03.3 · What should a useful PR description contain?

<details>
<summary>Reveal answer and reasoning</summary>

The concrete problem, resulting behavior, verification evidence and material limits. Include enough context for a reviewer who did not participate in the conversation.

</details>

### GHA-03.4 · What does `Closes #143` in a merged PR description express?

<details>
<summary>Reveal answer and reasoning</summary>

It links the change to that issue and can close it when merged into the default branch. A checkbox in a Markdown worksheet does not itself update an issue or project status.

</details>

### GHA-03.5 · Does moving a Project item to Done prove code was merged?

<details>
<summary>Reveal answer and reasoning</summary>

No. Project status is planning metadata. Verify the PR state and accepted evidence independently; update the board to reflect what actually happened.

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
python3 - "$repo_root" <<'PY'
from pathlib import Path
import sys
root=Path(sys.argv[1])
policy=(root/'CONTRIBUTING.md').read_text()
for expected in ('iulucan <ggitechno@gmail.com>', 'dev-ops', 'squash merge'):
    assert expected in policy, expected
print('Read repository policy; now draft a problem, acceptance criterion and validation note.')
print('This checks a local document, not GitHub branch protection or PR approval.')
PY
)
```

<details>
<summary>Compare your observation</summary>

The local contribution policy contains the intended identity, label and merge convention. Write a three-sentence mock PR description locally; this drill does not open an issue/PR or query enforcement settings.

</details>

## Tip / trick

For actual read-only inspection, use `gh pr view NUMBER --repo iulucan/devops-zoo --json headRefOid,state,statusCheckRollup`. Replace NUMBER with a real PR; no write token is needed for this offline drill.

## Record and continue

Question IDs **GHA-03.1–.5** correspond to station **03** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/pull-requests/reference/pull-requests) · [Project cheat sheet](../docs/commands.md)

[← Previous](02-branches-and-recovery.md) · [Next →](04-jobs-and-dependencies.md)
