# Hands-on: test, package, and verify an artifact

## Before running

Use a local checkout of `iulucan/devops-zoo`, Bash, Go 1.26 or 1.27,
and `curl`. Run commands from the repository root. Docker, Kubernetes,
registry credentials, and deployment secrets are not needed.

The checked-in workflow uses Linux/amd64. A downloaded Linux binary will not
run directly on macOS; build the local binary for your own machine instead.
Keep `.lab-output/` out of commits.

## 1. Test and build locally

```bash
mkdir -p .lab-output
cd docker/labs/multi-stage-builds
go version
go test -race -count=1 -v ./...
go vet ./...
CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o ../.lab-output/hello .
cd ..
bash github-actions/smoke.sh .lab-output/hello
```

Expect passing handler tests, no vet findings, and
`PASS: downloaded binary serves /healthz and /`. Locally this message refers
to the supplied binary; in CI it is specifically the downloaded artifact.
The script starts the server, checks exact response bodies, and stops its
own process on exit. Use `SMOKE_PORT=18084 bash ...` if port 18083 is occupied.

## 2. Read and run the workflow

Open [cicd-learning.yml](../../.github/workflows/cicd-learning.yml).

1. `test` expands to two jobs. Both must pass. `fail-fast: false` lets the
   other version finish when one fails so its diagnosis remains visible.
2. `package` waits for the matrix, builds using Go 1.27, records the source
   SHA and actual toolchain version, and uploads the output for seven days.
3. `smoke` calls the [reusable verifier](reusable-workflows.md), whose job starts
   on another runner and downloads that exact named artifact,
   verifies checksums and source identity, restores executable permission,
   and checks the binary's HTTP responses without rebuilding.
4. The callee maps the verified SHA from step → job → workflow output. The
   caller's `receipt` job rejects an empty value or one that differs from
   `github.sha`; the verifier summary is optional via a boolean input.

Actions artifact downloads do not preserve executable mode, hence `chmod +x`.
The artifact name includes run ID and attempt so reruns do not collide.
The workflow also writes a short result to GitHub's run summary.

After the workflow exists on `main`, it can also be dispatched manually:

```bash
gh api user --jq .login # must print iulucan; stop if it does not
gh workflow run cicd-learning.yml --repo iulucan/devops-zoo --ref main
gh run list --repo iulucan/devops-zoo --workflow cicd-learning.yml --limit 5
gh run view <run-id> --repo iulucan/devops-zoo
gh run view <run-id> --repo iulucan/devops-zoo --log-failed
gh run download <run-id> --repo iulucan/devops-zoo --dir .lab-output/download
```

The PR and push events run automatically. Manual dispatch requires the
workflow file to exist on the default branch. A new run on the same ref can
cancel an older one; use the newest completed run as evidence.

## 3. Diagnose a deliberate failure

First try the [isolated local drill](failure-diagnosis.md). It verifies a real
assertion failure and recovery without editing tracked source. The remote
exercise below separately demonstrates failed and skipped GitHub jobs.

Perform this as a separate focused practice change after the initial lab is
merged. Do not merge the broken expectation.

1. Create an issue and branch in this repository using the established
   account, assignment, and label rules.
2. In `docker/labs/multi-stage-builds/main_test.go`, temporarily change the
   `/healthz` expected body from `ok\n` to `broken\n`.
3. Run the tests locally. Explain expected versus actual output before
   pushing the learning branch and opening a PR.
4. In Actions, expect both test jobs to fail and `package`/`smoke` to be
   skipped (the new receipt also depends on successful verification). Existing Docker CI should also reject the failing test stage.
5. Restore `ok\n` in a new commit. Confirm the complete pipeline passes.
6. Record both run URLs, the failure cause, and the fix in the issue. A
   practice PR with no remaining source diff can be closed with its evidence.

Optional local negative check: run the smoke script with `/usr/bin/false`.
It should exit nonzero promptly rather than report healthy HTTP endpoints.

## Troubleshooting and useful details

| Symptom | What to check |
|---|---|
| Package job skipped | Open both matrix jobs; `needs` requires success |
| No workflow run | Confirm event/branch, Actions permissions, and YAML location |
| Artifact missing | Package/upload status, exact name, run attempt, seven-day expiry |
| Permission denied | Binary mode after download; CI restores it with `chmod` |
| Exec format error | Linux/amd64 artifact versus local OS/CPU |
| Server exits immediately | Smoke log for address-in-use or invalid binary |
| Smoke timeout | Application logs, chosen port, endpoint response, and process state |
| Checksum mismatch | Do not execute; inspect artifact identity and unexpected file changes |
| Green run but no deployment | Expected: this pipeline ends at an artifact smoke test |

`go test -count=1` disables reuse of cached test results for this exercise;
it does not disable Go's compilation cache. Race detection needs a supported
platform and C toolchain, which the hosted Linux runner provides. The binary
is built separately with `CGO_ENABLED=0`.

## Capture evidence

Record the issue, PR, run URL, source revision, actual toolchain, test matrix
results, and artifact smoke result. Artifacts expire; retain a concise
textual result in the learning log as well as the reproducible script.
Keep personal completion unchecked until you run the corresponding exercise.

Meaningful commits and merged PRs can contribute to GitHub activity when
GitHub's attribution rules are satisfied. Use `iulucan <ggitechno@gmail.com>`
and ensure that email is linked to the intended account. Avoid empty commits
or artificial activity; the working examples and evidence measure progress.

References: [artifact transfer](https://docs.github.com/en/actions/tutorials/store-and-share-data),
[workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
and [GitHub contribution rules](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference).
