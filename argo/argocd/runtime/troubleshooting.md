# Troubleshooting the GitOps lab

| Symptom | Inspect | Likely distinction |
| --- | --- | --- |
| Repository error | Public URL, exact revision and path | Git source availability precedes reconciliation |
| Synced but Degraded | Workload health, readiness and exit status | Applied desired state is not application readiness |
| OutOfSync remains | Manual sync policy | Detection and repair are separate actions |
| ConfigMap changed, process unchanged | Pod replacement and environment | Existing process environment is not dynamically reloaded |
| Forbidden destination | Application InvalidSpecError and AppProject | Use typed conditions rather than brittle text-only matching |
| Workload survives app deletion | Finalizers and owned namespace | Non-cascading deletion needs explicit cleanup |
| Historical revision missing | Full clone and fixture tag | Shallow history cannot validate every pinned fixture |

Use [source contracts](test_source_contracts.py) before attempting live runtime.
Keep full Pod objects, controller events, network output and credentials out of
public issues. Report only minimal redacted state and expected/observed behavior.
