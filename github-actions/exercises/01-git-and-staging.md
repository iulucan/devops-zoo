# 01 · Git snapshots and staging

[← Workbook](README.md) · [Station map](README.md#station-map) · [Next →](02-branches-and-recovery.md)

> **Goal:** Predict which version is in HEAD, the index and the working tree.

[Lesson](../docs/git-and-repository-basics.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-01.1 · Does `git add notes.md` continuously track later edits?

<details>
<summary>Reveal answer and reasoning</summary>

No. It stages the content at that moment. Later edits remain in the working tree until staged again. Review both git diff and git diff --cached before committing.

</details>

### GHA-01.2 · After committing v1, staging v2 and editing the file to v3, what will a normal `git commit` record?

<details>
<summary>Reveal answer and reasoning</summary>

It records the staged v2 snapshot. The working tree still contains v3. git show :notes.md reads the index version; git show HEAD:notes.md reads the committed version.

</details>

### GHA-01.3 · How do `git diff` and `git diff --cached` differ?

<details>
<summary>Reveal answer and reasoning</summary>

The first compares working-tree changes against the index. The second compares the index against HEAD. Neither command alone shows every state transition.

</details>

### GHA-01.4 · Does `git restore --staged notes.md` delete its working-tree edits?

<details>
<summary>Reveal answer and reasoning</summary>

With the default source HEAD, it updates the index, leaving working-tree content intact. Plain git restore notes.md instead restores the working tree from the index and can discard unstaged changes.

</details>

### GHA-01.5 · Does adding a secret file to .gitignore remove its existing committed history?

<details>
<summary>Reveal answer and reasoning</summary>

No. Ignore rules primarily affect untracked paths. An exposed credential needs revocation/rotation and a deliberate remediation plan; deleting a current filename does not undo exposure.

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
git init -q -b main .
git config user.name iulucan
git config user.email ggitechno@gmail.com
git config commit.gpgsign false
printf 'v1\n' > notes.md
git add notes.md
git commit -q -m 'Record baseline'
printf 'v2\n' > notes.md
git add notes.md
printf 'v3\n' > notes.md
test "$(git show HEAD:notes.md)" = v1
test "$(git show :notes.md)" = v2
test "$(cat notes.md)" = v3
git diff --cached
git diff
git restore --staged notes.md
test "$(git show :notes.md)" = v1
test "$(cat notes.md)" = v3
)
```

<details>
<summary>Compare your observation</summary>

HEAD reads v1, the index initially reads v2 and the working tree reads v3. Unstaging returns the index to v1 while retaining v3. This disposable local repository is never pushed.

</details>

## Tip / trick

Stage the smallest coherent change and inspect its diff. Local scratch commits are practice, not GitHub contributions.

## Record and continue

Question IDs **GHA-01.1–.5** correspond to station **01** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://git-scm.com/docs/git-restore) · [Project cheat sheet](../docs/commands.md)

[← Workbook](README.md) · [Next →](02-branches-and-recovery.md)
