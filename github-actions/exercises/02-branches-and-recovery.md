# 02 · Branches, merges and recovery

[← Previous](01-git-and-staging.md) · [Station map](README.md#station-map) · [Next →](03-pull-requests.md)

> **Goal:** Choose a reversible repair for shared history.

[Lesson](../docs/git-and-repository-basics.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-02.1 · What does a Git branch name refer to?

<details>
<summary>Reveal answer and reasoning</summary>

It is a movable reference to a commit. Creating a branch does not create a second working directory or a GitHub pull request.

</details>

### GHA-02.2 · What does `git fetch origin` change?

<details>
<summary>Reveal answer and reasoning</summary>

It downloads objects and updates the applicable remote-tracking references. It does not automatically merge those changes into your checked-out local branch.

</details>

### GHA-02.3 · Why might `git merge --ff-only feature` stop without changing the branch?

<details>
<summary>Reveal answer and reasoning</summary>

If a fast-forward is not possible, --ff-only refuses the merge. Inspect the divergence and choose a deliberate integration strategy instead of forcing a rewrite.

</details>

### GHA-02.4 · When is `git revert COMMIT` useful on a shared branch?

<details>
<summary>Reveal answer and reasoning</summary>

It creates a new commit that reverses an earlier change, preserving the existing history. Conflicts can still require resolution; reverting a merge needs special parent reasoning.

</details>

### GHA-02.5 · Will sixteen commits in a squash-merged PR become sixteen main ancestors?

<details>
<summary>Reveal answer and reasoning</summary>

No. Squash creates a new combined commit on the target branch. A source archive tag preserves access to the original commits but does not make them default-branch ancestors.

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
printf 'v1\n' > release.txt
git add release.txt
git commit -q -m 'Baseline release'
git switch -q -c feature
printf 'v2\n' > release.txt
git commit -q -am 'Change release'
change=$(git rev-parse HEAD)
git switch -q main
git merge -q --ff-only feature
git revert --no-edit "$change" >/dev/null
test "$(cat release.txt)" = v1
test "$(git rev-list --count HEAD)" = 3
git log --oneline
)
```

<details>
<summary>Compare your observation</summary>

main fast-forwards to the feature change, then gains a third commit that restores v1. The change commit remains in history. No remote, force push or real repository history is modified.

</details>

## Tip / trick

A revert is a new change that deserves tests. Restoring source content alone does not roll back an already deployed service.

## Record and continue

Question IDs **GHA-02.1–.5** correspond to station **02** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://git-scm.com/docs/git-revert) · [Project cheat sheet](../docs/commands.md)

[← Previous](01-git-and-staging.md) · [Next →](03-pull-requests.md)
