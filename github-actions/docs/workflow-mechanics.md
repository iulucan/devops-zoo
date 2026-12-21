# Workflow mechanics: events → jobs → steps → outputs

A workflow is YAML under `.github/workflows`. An event selects a run; a runner
executes a job; ordered steps in that job share its filesystem. Separate jobs
need explicit transport (outputs for small values, artifacts for files).

## Events and source identity

| Event | Typical use | Detail to check |
| --- | --- | --- |
| `pull_request` | Test a proposed integration | `github.sha` commonly identifies the synthetic merge commit |
| `push` on `main` | Validate the actual merged revision | Restrict publish/deploy separately |
| `workflow_dispatch` | Manual exercise with typed inputs | Starting a run is not environment approval |
| `workflow_call` | A workflow called by another workflow | Inputs/secrets/outputs form an API |
| `schedule` | Periodic maintenance | Runs from default branch; timing is not a hard SLA |

For this lab, record and verify `github.sha` consistently. If a future publishing
job deliberately builds the PR head instead, record that exact checkout SHA;
do not compare it to the merge SHA and call that provenance verification.

Branch and path filters combine. A filtered workflow can leave a required check
pending; design branch protection and path-filtered workflows together.

## Contexts, variables and expression evaluation

`github` describes the event/repository/run; `runner` describes the machine;
`matrix` selects a strategy variant; `inputs` contains declared inputs;
`needs` exposes direct dependency results/outputs; `env` is process environment.
Repository/environment `vars` are configuration, not a secret store.

```yaml
- name: Handle an untrusted title as data
  env:
    PR_TITLE: ${{ github.event.pull_request.title }}
  run: printf '%s\n' "$PR_TITLE"
```

Do not insert event text directly into a `run:` script. Expression substitution
happens before the shell parses the resulting program. Environment transport
and shell quoting prevent a title from becoming shell source.

## Dependencies, outputs and failure

```yaml
jobs:
  inspect:
    runs-on: ubuntu-24.04
    outputs:
      revision: ${{ steps.source.outputs.revision }}
    steps:
      - id: source
        env:
          REVISION: ${{ github.sha }}
        run: printf 'revision=%s\n' "$REVISION" >> "$GITHUB_OUTPUT"
  consume:
    needs: inspect
    runs-on: ubuntu-24.04
    steps:
      - env:
          REVISION: ${{ needs.inspect.outputs.revision }}
        run: test -n "$REVISION"
```

Step → job → caller is an explicit mapping. `export` affects only that shell;
`GITHUB_ENV` makes values available to later steps in that job, not other jobs.
Use the documented delimiter format for multiline outputs and choose a delimiter
that cannot collide with the payload. Never put credentials into outputs.

By default, dependent jobs skip after a failed prerequisite. `if: always()` is
useful for evidence/cleanup, but should not turn a failed verification into a
successful release. Use `needs.job.result` to diagnose failure versus cancellation
versus skip. `continue-on-error` changes gating behavior; reserve it for deliberate,
visible experiments. Boolean input `false` is different from string `'false'`.

References: [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows),
[contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts),
[workflow commands](https://docs.github.com/en/actions/reference/workflow-commands-for-github-actions).
