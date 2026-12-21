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
