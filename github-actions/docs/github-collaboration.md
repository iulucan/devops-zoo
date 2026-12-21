# GitHub collaboration for a DevOps repository

A repository stores code and history. Issues describe a problem and acceptance
criteria. A branch isolates work; a pull request makes the diff, discussion and
checks reviewable. A Project tracks delivery state across those objects.

## A repeatable change

1. Open a focused issue: why, scope, acceptance checks, cleanup and evidence.
2. Branch from current `main`; keep unrelated work outside the diff.
3. Make small, meaningful commits: one concept/example/fix per commit. Commit
   count measures activity; correct behavior and useful documentation measure value.
4. Open a PR early, link `Closes #113` only when the complete criteria are met.
5. Read the rendered docs and changed code. Wait for required checks on the exact
   reviewed head; a passing old run does not validate a newer commit.
6. Merge using the repository's allowed method; record evidence and update Project.

```bash
gh auth status
gh api user --jq .login   # expected: iulucan
git config user.name     # iulucan
git config user.email    # ggitechno@gmail.com
git switch main
git pull --ff-only
git switch -c feat/focused-topic
git diff --check
gh pr create --repo iulucan/devops-zoo --base main --body-file pr.md
gh pr checks --repo iulucan/devops-zoo PR_NUMBER
```

`git` author identity and authenticated GitHub actor are different settings.
Do not copy tokens into examples or switch to another account to bypass access.
GitHub links commits to accounts through recognized author email addresses.

## Reviews, rules and merge methods

| Mechanism | Purpose | Common confusion |
| --- | --- | --- |
| Required status check | Gate a merge on a named result | A green optional job alone may be insufficient |
| Required review / CODEOWNERS | Give maintainers ownership of sensitive changes | A CODEOWNERS file alone does not enable enforcement |
| Branch rules/rulesets | Restrict direct pushes and merges | Availability/settings depend on repository and plan |
| Squash merge | One resulting commit on `main` | Source branch still has separate commits while retained |
| Merge commit | Preserve branch topology | Not enabled in every repository |
| Rebase merge | Linearize source commits | Rewrites their commit identities |

This repository uses squash merges. Preserve the PR/source history when teaching
from individual commits; do not claim every branch commit appears separately on
`main`. Treat workflow and GitOps bootstrap paths as sensitive code.

Project status is coordination metadata, not a deployment controller: moving a
card to Done neither merges a PR nor deploys a workload. Link the issue/PR and
update status after its acceptance evidence exists.

References: [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow),
[merge methods](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges),
[Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects).
