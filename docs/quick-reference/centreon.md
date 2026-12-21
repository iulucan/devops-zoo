# Centreon — quick reference

Centreon monitors **hosts** and their **services**, using check plugins and
collection engines/pollers. It is useful for network devices, servers, and
application checks. Compare with [Prometheus/Grafana](monitoring.md): the
tools can coexist, but a Centreon service state is not the same object as a
Prometheus time series or a Grafana panel.

| Concept | Remember |
|---|---|
| Host | Device/system being monitored |
| Service | Check/indicator attached to a host, e.g. disk or HTTP |
| Poller | Executes checks from its own network location |
| Plugin/connector | Check implementation plus reusable monitoring configuration |
| Template | Reuse host/service defaults instead of configuring every item by hand |
| Warning / critical | Thresholds interpreted by the selected plugin |
| SOFT state | Retry/confirmation stage after a state change |
| HARD state | State confirmed after configured checking/retry behavior |
| Acknowledgement | Operator has noticed the problem; it does not fix it |
| Downtime | Scheduled maintenance handling; distinct from recovery |

Service plugin exit codes: **0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN**.
Host states use **UP, DOWN, UNREACHABLE**. Check output can include numeric
performance data for graphs as well as a human-readable state message.

## First check, step by step

Requires a working Centreon lab instance; none is installed by this repo.

1. Pick one reachable lab host and the appropriate available connector/template.
2. Select the poller that can reach it. `localhost` means the poller itself,
   not your laptop or the Centreon browser's machine.
3. Add one service, e.g. HTTP health or CPU. Supply credentials through the
   supported secure configuration; use SNMPv3 where supported and appropriate.
4. Set warning/critical thresholds and check/retry intervals. For a CPU
   percentage check, 80/90 can be a learning example; actual threshold syntax
   and range behavior depend on the plugin — read its help.
5. Deploy/export the configuration to the selected poller using the instance's
   normal workflow. Saving a UI form alone may not activate the check.
6. Execute/force the check, inspect its output and performance data, then
   introduce a controlled lab fault. Observe retries/state confirmation.
7. Fix the cause, recheck, and verify recovery. Record host, service, poller,
   actual output, and timestamps. Keep notification tests explicitly scoped
   to the lab; this reference configures no outgoing messages.

## Triage before changing thresholds

| Symptom | First check |
|---|---|
| UNKNOWN | Plugin syntax, missing dependency, unsupported mode, credentials |
| Timeout | Reachability from the poller, firewall, DNS, protocol/port |
| CRITICAL but host reachable | Read the service output; host reachability is not service health |
| UI change has no effect | Configuration deployment and correct poller/template inheritance |
| No notification | State/retries, time periods, contacts, downtime, acknowledgements |
| Repeated noise | Check flapping, realistic thresholds, dependencies, maintenance policy |

Do not silence a real incident by raising its threshold without diagnosis.
Record an actionable response/runbook and use templates consistently.
Connector availability and installation details depend on edition/version;
this page is a concept/operations reference, not a verified Centreon deployment.

Official: [monitoring basics](https://docs.centreon.com/docs/getting-started/concepts/),
[platform components](https://docs.centreon.com/docs/getting-started/platform/),
[documentation](https://docs.centreon.com/).
