# Diagnose a test failure and prove recovery

Follow-up practice after
the [first Actions lab](actions-lab.md). Start with the local drill, then
repeat the remote broken-test exercise when its own PR is ready.

## Run the isolated drill

From the repository root, with Go and Bash installed:

```bash
bash github-actions/failure_recovery.sh
cat .lab-output/failure-recovery/result.txt
```

The script copies this repository's Go module into a fresh temporary directory.
It runs the existing tests, adds an intentionally wrong health-endpoint test
only inside that temporary copy, confirms the specific assertion failure,
then removes the injected test and reruns the original suite and `go vet`.
It removes its temporary source directory on exit and preserves four logs
in the ignored `.lab-output/failure-recovery/` directory.

| Phase | Expected result | Evidence |
|---|---|---|
| Baseline | Existing tests pass | `01-baseline.log` |
| Injection | Expected `broken\n`, actual `ok\n`; test exits 1 | `02-expected-failure.log` |
| Recovery | Original tests pass after removing the injected test | `03-recovery.log` |
| Static analysis | `go vet` exits successfully | `04-vet.log` |

The final line must be
`PASS: baseline, expected assertion failure (exit 1), recovery, and vet`.
A missing Go executable, compilation error, or unrelated failing test is not
accepted as the intended lesson: the script checks the exit code, test name,
and exact assertion message. The tracked application source remains intact.

You can select another evidence directory by passing it as the first argument:

```bash
bash github-actions/failure_recovery.sh .lab-output/my-diagnosis
```

## Read failures in the right order

1. Identify the first failing step, not just the final red workflow badge.
2. Separate setup/compiler failures from test assertions. In this drill,
   `TestIntentionalHealthMismatch` ran and compared an actual HTTP response.
3. Read expected and actual values before changing code. The injected test
   expects `broken`; the existing documented endpoint returns `ok`. Here the
   deliberately wrong expectation is the defect.
4. Reproduce the smallest failing case. In the temporary copy, the equivalent
   command is `go test -count=1 -run '^TestIntentionalHealthMismatch$' -v .`.
   The script cleans up that copy, so rerun it to repeat the complete drill.
5. Remove the deliberate fault and run the original full suite. Do not change
   a test solely to turn it green without confirming the intended behavior.
6. Record the cause, fix, and recovered result; preserve actual log evidence.

## Controlled failure versus a failing job

In the matrix workflow, the script succeeds only after proving all three
states. A red test inside its expected-failure log is therefore part of a
passing controlled experiment. The existing source tests still run normally
before the drill; unexpected failures block packaging.

This does **not** demonstrate a failed GitHub job or skipped `needs` jobs.
That remains the [separate remote broken-test exercise](actions-lab.md#3-diagnose-a-deliberate-failure).
Its evidence must include a genuinely failing matrix run, skipped package and
smoke jobs, and a subsequent recovered run. Do not describe an expected-failure
log inside a successful job as evidence of GitHub skipping dependent jobs.

The follow-up [recorded job failure](failed-job-evidence.md) now provides a
completed failing matrix run and actual skipped-dependency evidence. Its PR
checks separately track recovery.

After this change's PR is opened, each matrix job retains the diagnostic
directory as an artifact named `failure-recovery-go-<version>-<run>-<attempt>`
for seven days. An `always()` upload attempts to preserve logs even when the
drill itself fails. A run that fails before the drill can have no such logs;
inspect the earlier step first.

## Useful habits

- Fix the earliest cause before downstream symptoms; skipped jobs usually
  need no independent fix when their dependency has failed.
- Keep expected failures tightly scoped. Do not add `continue-on-error` to
  normal quality gates or use `|| true` to hide unexpected test failures.
- Use retries for genuinely transient infrastructure errors after diagnosis;
  retrying a wrong response assertion will not repair it.
- Keep logs out of source commits. Save small durable findings in the skills
  log and link CI runs; downloadable artifacts can expire.
- Never print environment dumps while debugging: they may expose credentials.

References: [GitHub workflow syntax and dependencies](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
[workflow logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs),
and [Go test](https://pkg.go.dev/cmd/go#hdr-Test_packages).
