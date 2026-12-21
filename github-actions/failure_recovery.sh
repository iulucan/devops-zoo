#!/usr/bin/env bash
# Exercise an assertion failure in a temporary module; tracked source stays intact.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
output_dir="${1:-$repo_root/.lab-output/failure-recovery}"
mkdir -p "$output_dir"
output_dir="$(cd "$output_dir" && pwd)"
work_dir="$(mktemp -d "${TMPDIR:-/tmp}/devops-failure-recovery.XXXXXX")"
trap 'rm -rf "$work_dir"' EXIT
cp "$repo_root/docker/labs/multi-stage-builds/go.mod" "$work_dir/"
cp "$repo_root/docker/labs/multi-stage-builds/"*.go "$work_dir/"
cd "$work_dir"

echo '1/3: establish a passing baseline'
go test -count=1 -v ./... > "$output_dir/01-baseline.log" 2>&1
cat "$output_dir/01-baseline.log"

cat > intentional_failure_test.go <<'GO'
package main

import (
    "net/http"
    "net/http/httptest"
    "testing"
)

func TestIntentionalHealthMismatch(t *testing.T) {
    response := httptest.NewRecorder()
    newHandler().ServeHTTP(response, httptest.NewRequest(http.MethodGet, "/healthz", nil))
    if response.Body.String() != "broken\n" {
        t.Fatalf("intentional health mismatch: expected broken, got %q", response.Body.String())
    }
}
GO

echo '2/3: require the intended assertion failure'
if go test -count=1 -v ./... > "$output_dir/02-expected-failure.log" 2>&1; then
  cat "$output_dir/02-expected-failure.log"
  echo 'FAIL: deliberately wrong expectation unexpectedly passed' >&2
  exit 1
else
  failure_status=$?
fi
cat "$output_dir/02-expected-failure.log"
[[ "$failure_status" -eq 1 ]] || { echo "FAIL: unexpected test exit $failure_status" >&2; exit 1; }
grep -Fq -- '--- FAIL: TestIntentionalHealthMismatch' "$output_dir/02-expected-failure.log"
grep -Fq -- 'intentional health mismatch: expected broken, got "ok\n"' "$output_dir/02-expected-failure.log"

echo '3/3: remove the injected test and verify recovery'
rm intentional_failure_test.go
go test -count=1 -v ./... > "$output_dir/03-recovery.log" 2>&1
cat "$output_dir/03-recovery.log"
go vet ./... > "$output_dir/04-vet.log" 2>&1
printf 'PASS: baseline, expected assertion failure (exit %s), recovery, and vet\n' "$failure_status" | tee "$output_dir/result.txt"
echo "Evidence: $output_dir"
