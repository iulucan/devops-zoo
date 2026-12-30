# Prometheus + Grafana monitoring lab

Prometheus scrapes itself and Grafana every five seconds. Grafana has a
provisioned Prometheus datasource and a four-panel **Monitoring basics**
dashboard. Stopping Grafana demonstrates target failure and alert recovery.

References: [Prometheus/Grafana cheat sheet](../docs/quick-reference/monitoring.md),
[PromQL examples](../docs/quick-reference/promql.md),
[Grafana catalog and import guide](../docs/quick-reference/grafana-dashboards.md),
[Centreon](../docs/quick-reference/centreon.md).
The [live PromQL workbook](docs/promql-workbook.md) adds query exercises
and phase-specific local JSON evidence. For a concept check first, use the
unscored [basic questions and answers](exercises/README.md).

## Start locally

Requires a running Docker daemon and Docker Compose v2. From the repository
root, choose a local lab password; keep the same value while retaining data:

```bash
export GRAFANA_ADMIN_PASSWORD='replace-with-your-local-lab-password'
docker compose -p devops-monitoring -f monitoring/compose.yaml up -d
docker compose -p devops-monitoring -f monitoring/compose.yaml ps
```

Open Prometheus at `http://127.0.0.1:9090` and inspect `/targets`.
Open Grafana at `http://127.0.0.1:3000`; sign in as `iulucan` with the password
you selected. Under **DevOps learning**, open **Monitoring basics**.
Both `up` series should become 1 after startup.

Ports bind only to localhost. Credentials are not committed. Admin-password
environment settings initialize a fresh Grafana database; changing the env
value alone does not reset an existing account in a retained volume.

## Observe a failure

```bash
docker compose -p devops-monitoring -f monitoring/compose.yaml stop grafana
# In Prometheus: up{job="grafana"} becomes 0.
# On /alerts: GrafanaTargetDown is pending, then firing after 30s plus evaluation timing.
docker compose -p devops-monitoring -f monitoring/compose.yaml start grafana
# up returns to 1; the alert clears after evaluation.
```

Grafana is unavailable during this fault; observe it from Prometheus.
No Alertmanager or notification receiver is configured, so firing does not
send email/chat messages. The lab monitors these two tools, not host CPU,
Kubernetes workloads, or the existing Go service.

## Automated verification

```bash
bash monitoring/test_runtime.sh
```

The script uses a fresh Compose project and ports 19090/13000 by default.
It runs promtool config and healthy/pending/firing/recovery rule tests,
checks real scrapes, verifies datasource connectivity and provisioned dashboard
through Grafana APIs, checks nine PromQL results in each of the healthy/down/
recovered phases, rejects a wrong expected state, stops Grafana to observe
a firing alert, restarts it,
and removes its own containers/networks/volumes on exit. It does not test
browser rendering. Override `MONITORING_PROM_PORT`/`MONITORING_GRAFANA_PORT`
if those test ports are occupied.

The **Monitoring runtime lab** workflow runs the same checks and retains
logs plus query JSON reports for seven days. Local Docker was unavailable while authoring; runtime
results must be taken from the actual CI run linked in the PR/evidence index.

## Cleanup

```bash
docker compose -p devops-monitoring -f monitoring/compose.yaml down
# Also remove this lab's stored metrics/Grafana data when you no longer need it:
docker compose -p devops-monitoring -f monitoring/compose.yaml down -v
unset GRAFANA_ADMIN_PASSWORD
```

Prometheus retention is 24 hours to bound this exercise. Versions are pinned
to release tags; image digests provide stricter image identity when needed.
Five-second intervals and a 30-second alert hold are chosen for a quick lab,
not a general production recommendation.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [compose.yaml](compose.yaml) | Prometheus/Grafana services, ports and owned storage |
| [prometheus/](prometheus) | Scrape targets, alert rules and rule-test cases |
| [grafana/](grafana) | Dashboard JSON and datasource/dashboard provisioning |
| [docs/promql-workbook.md](docs/promql-workbook.md) | Query workbook with actual API checks |
| [exercises/README.md](exercises/README.md) | Twenty unscored basic questions with explained answers |
| [test_runtime.sh](test_runtime.sh) | Metrics/alert failure-recovery runner |
| [verify_queries.py](verify_queries.py) | PromQL and dashboard query verifier |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
