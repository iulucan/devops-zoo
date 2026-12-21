# Reliable Bash for operational work

Start with an input/output/exit contract, not just `set -e`. Name prerequisites,
owned paths, expected failures, cleanup and the evidence that proves success.
The [publisher](../scripts/release.sh) demonstrates these decisions in real code.

```bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
# Check arguments before writes; quote paths and never eval an input string.
# Preserve the original failure when cleanup finishes.
cleanup() {
  result=$?
  trap - EXIT
  # Remove only temporary paths and children this invocation owns.
  exit "$result"
}
trap cleanup EXIT
```

`-e` has contextual exceptions (conditions, command lists, functions/pipelines).
Use explicit `if command; then ... else status=$?; ... fi` for expected failures.
`-u` catches unset expansions; use deliberate defaults such as `${value:-}`.
`pipefail` exposes earlier failed stages but can also expose SIGPIPE when a
consumer intentionally exits early. Avoid treating every nonzero status as an
identical operational defect.
[Bash manual](https://manpages.ubuntu.com/manpages/noble/man1/bash.1.html).

## Cooperative locking and bounded work

```bash
# Local controlled filesystem; keep the same lock inode for all writers.
exec 9>"$owned_root/.deploy.lock"
flock -n -E 75 9              # do not wait indefinitely; report contention
# Mutate shared release state only while descriptor 9 holds the lock.
```

A lock prevents cooperating invocations from overlapping; it is not a distributed
consensus system or protection from an attacker editing files. Replacing/removing
the lock file while another process holds its old inode can defeat the intended
coordination. Network-filesystem behavior needs separate verification.
[flock reference](https://manpages.ubuntu.com/manpages/noble/man1/flock.1.html).

```bash
# GNU timeout: 124 is the usual timeout result; other failures still matter.
timeout --kill-after=1s 5s COMMAND
```

Choose an overall time budget and bounded retries. HTTP socket timeouts are not
an end-to-end deadline against a peer that trickles data. Wrap a probe with a
command-level timeout when enforcing a wall-clock budget. Retry a read-only
health check differently from a non-idempotent payment/write operation.
[timeout reference](https://manpages.ubuntu.com/manpages/noble/man1/timeout.1.html).

## Habits worth keeping

- Prefer argument arrays/direct program calls to constructing shell strings.
- Use `mktemp` inside an owned area; clean staging on failure and preserve the
  active known version until a candidate is validated.
- A rerun should inspect desired state and either make the necessary change or
  report an actual no-op. Do not manufacture success with `|| true` everywhere.
- Log stable events/status/version, not credentials. `set -x`, full environments
  and verbose SSH/HTTP output can expose data; retain only needed diagnostics.
- Distinguish syntax validation, tool exit, application readiness and a correct
  persisted report. The CI checks that the report agrees with actual PASS logs.
