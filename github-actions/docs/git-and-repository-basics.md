# Git and repository essentials for day-to-day DevOps

Git manages local history; GitHub hosts that history and provides collaboration,
automation and planning. `git config user.email` controls commit attribution;
`gh auth` controls API access. Check both when using multiple machines.

## Files, staging and commits

```bash
git status --short --branch
git diff                         # working tree vs index
git diff --staged                 # index vs current commit
git add path/to/one-topic.md
git diff --staged --check
git commit -m 'docs(topic): explain one concrete concept'
git log -5 --oneline
git show --stat HEAD
```

The index is the exact next commit snapshot. `git add .` can capture unrelated
files, generated data or credentials. Inspect the staged diff. `.gitignore`
prevents new untracked paths from being added by default; it does not erase
already tracked files or earlier history. If a secret was exposed, revoke/rotate
it and use the repository's cleanup process; deleting the current line is not
credential recovery.

A good commit explains a coherent change and is reviewable on its own. Prefer
`add retry exhaustion verification` over `update files` or empty activity commits.

## Fetch, pull, branches and conflicts

| Command | Effect |
| --- | --- |
| `git fetch origin` | Update remote-tracking refs without changing current files |
| `git pull --ff-only` | Fetch and fast-forward; refuse an implicit history merge |
| `git switch -c feat/topic` | Create and enter a branch at the current commit |
| `git branch -vv` | Show local branches and their upstream tracking |
| `git log --oneline origin/main..HEAD` | Inspect commits not on remote main |
| `git diff origin/main...HEAD` | Inspect changes since the merge base |
| `git remote -v` | Inspect destination URLs; confirm this repository |

When branches diverge, decide deliberately between merge and rebase according to
team policy. Rebase rewrites commit identities; do not rewrite a shared branch
without coordinating. For a conflict, inspect both versions and the intended
behavior, resolve markers, stage the result, continue the operation and rerun
relevant checks. `git merge --abort` / `git rebase --abort` stop their respective
in-progress operation. A conflict-free merge can still be semantically wrong.

## Revert versus restore

`git restore path` discards unstaged edits in that path; inspect/back them up if
needed first. `git restore --staged path` removes a path from the next commit
without discarding its working copy. `git revert COMMIT_SHA` creates a new commit
that reverses a published change. For reviewed shared history, this gives a clear
recovery trail. Avoid using a hard reset/force push as routine shared-branch recovery.

For GitOps, reverting the bad desired-state change creates a new desired revision
for reconciliation. Verify the resulting rollout/data compatibility; a Git revert
alone is not evidence that the service recovered.

## GitHub repository features to use deliberately

- **Issues:** describe observable acceptance criteria; use labels for topic/type.
- **Pull requests:** show purpose, behavior, verification and limitations; use
  `Closes #N` when merging should complete that issue.
- **Projects:** track Backlog → In progress → In review → Done. Link actual
  issues/PRs instead of duplicating disconnected checklist text.
- **Releases/tags:** a Git tag identifies a source commit, not automatically a
  published image, tested deployment or signed artifact. Define release evidence.
- **README/cheat sheets:** provide entry points, prerequisites, commands and cleanup.
- **Rules/security settings:** review workflow/bootstrap changes carefully; enable
  suitable required checks, secret protection and dependency update review where
  available. Configuration depends on repository visibility/plan.

## A focused PR description

```markdown
The previous pipeline verified the artifact inside a duplicated job. It now
calls a reusable verifier and rejects an empty or mismatched returned source SHA.

Validation: Go matrix, checksum/source checks, real HTTP smoke, caller output
comparison. No registry publication or deployment is included.

Closes #113
```

Review the exact head that will be merged. If another commit arrives, check the
new diff and its results. A squash merge changes `main` history into one commit;
the PR still documents the incremental work while its source history is retained.

Sources: [Git documentation](https://git-scm.com/doc),
[GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow),
[link PRs to issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue).
