# Prometheus + Grafana — quick reference

| Tool | Responsibility |
|---|---|
| Prometheus | Scrape/store time-series metrics; evaluate PromQL and alert rules |
| Grafana | Query data sources and visualize results; also has its own alerting |
| Alertmanager | Route/group/deduplicate notifications from Prometheus alerts |
| [Centreon](centreon.md) | Host/service checks, pollers, thresholds, and notifications |

Start with the [two-service lab](../../monitoring/README.md) and its
[basic questions](../../monitoring/exercises/README.md).
It includes a provisioned dashboard and a real target-down alert exercise.
For more detail: [PromQL selectors, rates, and aggregations](promql.md) ·
[finding/importing ready-made Grafana dashboards](grafana-dashboards.md).

## Concepts to remember

| Term | Meaning |
|---|---|
| Metric | A measurement identified by a name and labels |
| Time series | Samples for one exact metric/label combination |
| Scrape | Prometheus requests a target's metrics endpoint periodically |
| Exporter | Exposes another system's measurements in a scrapeable format |
| Counter | Accumulates events; can reset on process restart |
| Gauge | Current value that can rise or fall |
| Histogram | Distribution represented by buckets, count, and sum; also native histograms |
| Label cardinality | Number of distinct label combinations; affects storage/memory |
| Dashboard | Queries + panels + units + time range; not a storage engine |

Metrics show trends; logs explain individual events; traces follow requests
across components. Start with latency, traffic, errors, and saturation.
The existing Go service's `/healthz` is a health response, not a Prometheus
`/metrics` endpoint; application instrumentation is a separate exercise.

## PromQL you can use in the lab

PromQL is the Prometheus Query Language. Read the
[worked query reference](promql.md) for selectors, instant/range vectors,
aggregation, rate versus increase, percentages, and histogram percentiles.

```promql
up                                      # 1 = last scrape succeeded, 0 = failed
up{job="grafana"}                        # filter by a label
scrape_duration_seconds{job="grafana"}    # latest scrape duration
sum by (job) (up)                        # count successful targets per job
ALERTS{alertstate="firing"}               # currently firing alerts
```

For an application instrumented with these example metric names:

```promql
sum(rate(http_requests_total[5m]))
sum by (status) (rate(http_requests_total[5m]))
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
```

Those application metrics are **not** supplied by this lab. Apply `rate`
before aggregation so counter resets are handled per series. The histogram
query is for classic buckets. A five-minute window needs enough samples;
zero traffic and missing data are different situations.

## Grafana workflow

Find ready-made dashboards in the [Grafana catalog](https://grafana.com/grafana/dashboards/).
Follow the [ID/URL/JSON import guide](grafana-dashboards.md) for datasource
mapping, exporter prerequisites, variables, and compatibility checks.

1. Check the datasource: in Compose use `http://prometheus:9090`, not
   `localhost:9090` (which would address the Grafana container itself).
2. Try a known query such as `up` in Explore before building a panel.
3. Pick a suitable visualization and unit; verify the time range and refresh.
4. Save/share the dashboard as code. In this lab, edit the provisioned JSON
   in Git; UI changes are not the configuration source of truth.

## Alerts and troubleshooting

The lab's `up{job="grafana"} == 0` must remain true for 30 seconds:
**inactive → pending → firing**, then inactive after recovery. It detects
scrape failure, not every possible user-facing application outage. A target
removed from discovery may disappear rather than produce `up=0`; missing
series need a separate absence policy.

| Symptom | First check |
|---|---|
| Target down | Prometheus `/targets`, metrics path, port, DNS, credentials |
| No data | Series/labels, scrape status, time range, datasource URL |
| Grafana cannot query | Datasource health and container-to-container URL |
| Alert pending | `for` duration and evaluation interval |
| Firing but no message | Notification routing; this lab has no Alertmanager |
| Too much alert noise | Actionability, duration, grouping, ownership/runbook |

Keep labels bounded: service/status/route templates are useful; user IDs,
request IDs, raw URLs, and secrets should not become labels. Prefer alerts
that identify an action and an owner. A dashboard alone is not an alerting
policy, and an exporter being reachable is not proof the business service works.

Official: [Prometheus overview](https://prometheus.io/docs/introduction/overview/),
[PromQL basics](https://prometheus.io/docs/prometheus/latest/querying/basics/),
[alert rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/),
[Grafana Prometheus datasource](https://grafana.com/docs/grafana/latest/datasources/prometheus/).
