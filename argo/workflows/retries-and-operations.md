# Retries, failed dependencies and operational control

## Bounded retry is a policy

[retry-demo.yaml](examples/retry-demo.yaml) explicitly chooses `OnFailure`, limit
`"2"` and bounded exponential backoff. Limit 2 permits **two retries after the
initial attempt**, so at most three task pods. The `{{retries}}` variable starts
at zero. The demo's recover mode fails once then succeeds; fail mode exhausts all
three attempts. CI checks the actual pod-node phases in both cases.

`backoff.cap: 3s` caps the delay between retries. `maxDuration: 120s` bounds the
retry time budget; it is not a per-delay cap. The first CI experiment mistakenly
used `maxDuration: 3s`: after the first pod failed, controller reconciliation
reported `Max duration limit exceeded`, so no retry pod was scheduled. The corrected
example separates these settings. Include pod startup and controller latency in
this budget rather than measuring only the shell command's runtime.

A task failure is different from a controller/executor error. Choose `OnError`,
`OnFailure`, `Always` or a retry expression deliberately; defaults can depend on
version and expression configuration. Retry transient network errors, not invalid
credentials or incompatible migrations indefinitely.

Retry/resubmit can repeat side effects. Use idempotency keys, unique output paths,
atomic writes and transactional design for real workloads. A successful retry
must not charge a customer twice or publish two competing artifacts.

## Failure gating and cleanup

[failure-gate.yaml](examples/failure-gate.yaml) exits 7 in its first task. Its
dependent task must never create a pod. The workflow remains Failed, while an
`onExit` handler succeeds. The handler demonstrates exit execution, not a real
rollback. DAG default fail-fast stops scheduling new work after failure while
already-running tasks may still finish. Enhanced `depends` expressions support
more explicit conditions when you need deliberate failure paths.

An exit handler is useful for notification/owned resource cleanup, but cannot
be the only cleanup guarantee: forceful termination, controller outages or process
cancellation can interrupt it. The CI driver uses `finally` to delete its owned
kind cluster. A killed runner can still interrupt `finally`; ephemeral runner
teardown is an additional boundary, not proof that Python always completes.

## Deadlines, retention and cost

| Control | Scope / use |
| --- | --- |
| `activeDeadlineSeconds` | Bound workflow runtime |
| `parallelism` | Bound workflow pod concurrency |
| Resource requests/limits | Scheduling and per-container resource bounds |
| Semaphore/mutex | Shared resource synchronization across runs |
| TTL strategy | Remove completed Workflow objects after a delay |
| Pod GC | Clean task pods under selected completion conditions |
| Workflow archive | Persist execution metadata beyond live CR lifetime |
| Artifact GC | Separate deletion policy for stored artifact data |

The lab retains pods long enough to inspect workflow nodes, uses a 600-second TTL
and removes the entire owned cluster after assertions. TTL is not a substitute
for external object-store retention or backup. Archive/log/artifact systems are
not configured by this example.

## Diagnose in order

Pending pod → scheduling/events/resources/image pull. Running pod with no progress
→ task logs, executor logs and deadlines. Error before task execution → controller,
RBAC and missing template. Failed task → application exit code/input. Completed
workflow with unexpected output → inspect parameter paths, newline handling and
actual artifact identity. Preserve bounded, nonsecret evidence before resubmitting.

Sources: [retries](https://argo-workflows.readthedocs.io/en/latest/retries/),
[Backoff fields](https://argo-workflows.readthedocs.io/en/latest/fields/#backoff),
[exit handlers](https://argo-workflows.readthedocs.io/en/latest/walk-through/exit-handlers/),
[timeouts](https://argo-workflows.readthedocs.io/en/latest/walk-through/timeouts/),
[cost optimization](https://argo-workflows.readthedocs.io/en/latest/cost-optimisation/).
