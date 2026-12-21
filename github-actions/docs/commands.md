# GitHub and Actions cheat sheet

Commands are scoped to this repository. Substitute numeric PR/RUN identifiers;
do not paste tokens into a command or commit.

```bash
gh api user --jq .login
gh issue list --repo iulucan/devops-zoo
gh pr list --repo iulucan/devops-zoo
gh pr view PR_NUMBER --repo iulucan/devops-zoo --json headRefOid,statusCheckRollup
gh pr diff PR_NUMBER --repo iulucan/devops-zoo
gh pr checks PR_NUMBER --repo iulucan/devops-zoo
gh run list --repo iulucan/devops-zoo --workflow cicd-learning.yml --limit 10
gh run view RUN_ID --repo iulucan/devops-zoo
gh run view RUN_ID --repo iulucan/devops-zoo --log-failed
gh run download RUN_ID --repo iulucan/devops-zoo --dir /tmp/actions-evidence
# Deliberate exercise: rerun only after diagnosing the original failure.
gh run rerun RUN_ID --repo iulucan/devops-zoo --failed
```

| Symptom | Check first |
| --- | --- |
| Workflow never starts | Default-branch dispatch file, event/filter, Actions policy |
| Required check pending | Path/branch filters and exact required job name |
| Job skipped | `needs` result and job `if`; inspect upstream failure |
| Reusable call rejected | Job-level `uses`, declared input types and permissions |
| Artifact missing | Correct run, attempt, artifact name and retention |
| SHA mismatch | Checkout identity versus PR merge/head SHA; never bypass comparison |
| Empty output | Step `id`, `GITHUB_OUTPUT`, job mapping, workflow mapping |
| Permission denied | Job token scope, fork restrictions, environment/cloud trust |
| Works locally only | OS, toolchain, working directory, executable mode, hidden prerequisites |

A re-run uses the original event/ref context, not an arbitrary newly fixed branch.
Push a fix to validate new code. Link the run URL, head SHA and relevant retained
artifact when reporting evidence. Distinguish a recovered run from the original
failed attempt.

Read [failure diagnosis](failure-diagnosis.md) and the
[actual failed-job evidence](failed-job-evidence.md) for the existing drill.
Reference: [GitHub CLI run manual](https://cli.github.com/manual/gh_run).
