# A failed matrix and skipped dependencies

This repeatable scenario observes actual failed GitHub jobs rather than an
expected failure inside a passing local drill. It complements
[isolated failure diagnosis](failure-diagnosis.md).

## Introduce a bounded fault

The Go application's documented `/healthz` response is `ok\n`. On a scratch
branch, change only the test expectation to `broken\n`. The application should
continue returning HTTP 200 and `ok`; the assertion is deliberately wrong.

Run `go test -count=1 -v ./...` from `docker/labs/multi-stage-builds`, then open
a draft PR and let its failed matrix finish before restoring the expectation.

| Job | Expected conclusion | Meaning |
| --- | --- | --- |
| Both Go matrix tests | failure | Incorrect expected response detected |
| Package tested source | skipped | `needs: test` was not satisfied |
| Verify downloaded artifact | skipped | Packaging did not succeed |

Helm and manifest checks cover different inputs; their green status does not
prove recovery of the application test.

## Diagnose and recover

1. Inspect the failed test step, named test and actual response body.
2. Compare the changed assertion with the endpoint's intended behavior.
3. Restore the test expectation; do not change the healthy application to fit the fault.
4. Keep `needs`, mandatory tests and failure exits intact.
5. Verify Go tests and vet, then wait for the entire recovered PR check suite.
6. Record the failed and recovered public run links in the focused practice issue.

`fail-fast: false` lets both matrix versions expose the same defect. Avoid
`continue-on-error` or unconditional success as a recovery workaround.
The final source diff should contain no lasting fault.

Follow [the remote exercise](actions-lab.md#3-diagnose-a-deliberate-failure).
No historical failed run is imported or claimed as public evidence here.

Official reference: [job dependencies and failure behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds).
