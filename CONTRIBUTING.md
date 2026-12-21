# Contributing to DevOps Zoo

Use English for guides, issues and pull requests. Maintainer work uses
`iulucan <ggitechno@gmail.com>`; contributors should use their own verified identity.

## Change workflow

1. Open an issue describing a concrete learning goal, scope and acceptance criteria.
2. Branch from `main` and make focused commits per lesson, example or fix.
3. Keep guides, catalogue entries, links and workflow examples consistent.
4. Run the checks appropriate to the change and state any untested runtime scope.
5. Open a PR linking the issue. Maintainer PRs use the `dev-ops` label and assignee `iulucan`.
6. Use squash merge after required checks pass. Retain reviewed source commits with an
   `archive/pr-N` tag when needed; the Argo fixture has its own stable tag.
   Do not create empty commits or duplicate issues to inflate activity.

## Contribution attribution

Use one focused issue and PR for each real lesson, exercise or correction. Keep
separate changes reviewable; do not split a trivial edit merely to increase counts.

GitHub contribution credit differs from the number of source commits in a PR:

- Commit email must be linked to the author's GitHub account. Commits must meet
  GitHub's standalone-repository/default-branch criteria; this repo uses `main`.
- Issues and PRs opened in a standalone repository can also count, subject to
  GitHub's criteria and display limits. They are separate activity types.
- A squash merge creates one combined main commit. An `archive/pr-N` tag retains
  source history but does not make those commits main ancestors.
- Qualifying activity can take up to 24 hours to appear. A commit, issue and PR
  are not a guaranteed three-point increase on the displayed graph.

Check the merged commit's author attribution, linked issue and PR, and passing
checks. Personal learning scores still require a real assessment, independently
of GitHub activity.

Sources: [GitHub contribution criteria](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference)
and [missing contributions](https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/troubleshooting-missing-contributions).

## Source and indexes

Use lowercase topic names and `01-topic.md` for ordered lessons. Preserve standard
entry names such as Dockerfile, Jenkinsfile, Chart.yaml, main.tf and go.mod.
Stage new/deleted files before regenerating navigation:

```bash
git add path/to/changed/files
python3 scripts/repository_index.py --write
python3 scripts/check_repository.py
python3 scripts/check_public_content.py
python3 -m unittest discover -s scripts/tests
```

The YAML parser dependency is listed in `argo/lab/requirements.txt`.
Read [the repository map](docs/structure/README.md) and
[verification boundaries](docs/lab-evidence.md).

## Public content

Keep employer/customer names, host details, credentials, kubeconfigs, Terraform
state/plans, personal records and raw runtime reports out of source, issues and PRs.
Use the documented address policy in [SECURITY.md](SECURITY.md).
Runtime recipes are opt-in reference files, not enabled public workflows.
Do not enable one until its logs and artifact allowlist have been reviewed.

The Argo recovery fixture uses this repository's own immutable commits, retained
by `lab/argocd-recovery-v1`. Preserve its SHA/path contracts when moving files.
