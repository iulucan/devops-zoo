# Efficient and dependable pipeline design

The current pipeline tests Go 1.26/1.27, packages with Go 1.27 after both pass,
and verifies the downloaded artifact on a fresh runner. More matrix jobs are
useful only if they represent supported configurations.

## Matrix and dependency decisions

`fail-fast: false` lets both Go versions finish, improving compatibility evidence.
It consumes more runner time after a failure. Use `max-parallel` for scarce
resources. `include` adds variants and `exclude` removes unsupported combinations;
avoid an uncontrolled OS × version × architecture Cartesian product.

Use `needs` for true dependencies. Independent lint/test jobs can run concurrently;
building a release before its mandatory tests finish changes the trust boundary.
A timeout prevents indefinite runs, but is not a retry policy.

## Cache versus artifact

| Property | Cache | Artifact |
| --- | --- | --- |
| Goal | Avoid repeated dependency/tool downloads | Preserve and transfer run outputs |
| Identity | Key plus restore-key fallback | Run and artifact name/ID |
| Correctness | Job must work on a miss | Downstream job requires the candidate |
| Example | Dependency cache keyed by OS/toolchain/lockfile | Binary + source revision + checksums |

This Go module uses only the standard library and has no `go.sum`; setup-go cache
is intentionally disabled. For a module with dependencies, key/cache on its
actual lockfiles and toolchain. Broad fallback keys can restore stale data.
Never cache secrets; treat cache contents from less-trusted execution as untrusted.
Artifacts also need access control and retention; they are not a secret vault.

## Build once, identify, verify, promote

Record source SHA/toolchain; checksum the produced files; upload a run/attempt-
specific name; download and test that candidate. A later environment should
promote an immutable image digest, rather than rebuilding the same tag and
assuming identical bytes. Artifact upload/download can change file permissions;
the verifier restores executable mode deliberately.

Seven-day retention here is a learning choice, not an audit policy. Store durable
release evidence in an appropriate release/registry/attestation system. A retry
has a distinct `run_attempt`, so do not silently fetch an earlier candidate.

## Concurrency and cancellation

The lab groups runs by workflow and ref and cancels obsolete CI for that ref.
A deployment needs a separate per-environment policy: cancelling a rollout midway
can leave partial changes. Serialize shared environments and design rollback
before using `cancel-in-progress` for deployment jobs.

Tips: use explicit job timeouts; keep network-independent unit checks early;
retain diagnostic evidence with `if: always()`; set artifact `if-no-files-found`
to `error` for required output; avoid rerunning unrelated expensive labs by
using carefully designed path filters. Never skip required verification just to
make a run green.

References: [matrix](https://docs.github.com/en/actions/how-tos/run-jobs/using-a-matrix-for-your-jobs),
[dependency caching](https://docs.github.com/en/actions/using-workflows/caching-dependencies-to-speed-up-workflows),
[artifacts](https://docs.github.com/en/actions/using-workflows/storing-workflow-data-as-artifacts),
[concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).
