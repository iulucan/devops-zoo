# Live PromQL workbook

Use this exercise after reading the [PromQL reference](../../docs/quick-reference/promql.md).
It checks real query results through Prometheus's HTTP API and connects them
to the provisioned dashboard. Python 3 standard library is sufficient.

## Run against the local lab

Start the [Compose stack](../README.md#start-locally), then from the repo root:

```bash
python3 monitoring/verify_queries.py \
  --url http://127.0.0.1:9090 \
  --phase healthy \
  --output .lab-output/monitoring-queries/manual-healthy.json
```

Both configured targets must already have successful scrapes. The workbook
expects this isolated lab's two jobs: `grafana` and `prometheus`. If you add
exporters/targets, adapt the expectations before reusing it.

## Predict, query, compare

| Check | Both healthy | Grafana stopped | After recovery |
|---|---|---|---|
| Regex selector for both jobs | Two series, each 1 | Grafana 0, Prometheus 1 | Both 1 |
| `sum by (job) (up)` | One healthy target per job | Grafana count 0 | Both counts 1 |
| `count(up == 0) or vector(0)` | 0 | 1 | 0 |
| `up{job="grafana"} == bool 0` | 0 | 1 | 0 |
| `absent(up{job="missing-job"})` | 1 | 1 | 1 |
| Average/max scrape duration over 1m | Nonnegative, max ≥ average | Same invariant | Same invariant |
| `topk(1, scrape_duration_seconds)` | One series matching the current maximum | Same invariant | Same invariant |

The last two rows use two API queries each: nine successful queries per
phase. All requests in one invocation use the same evaluation timestamp,
which avoids comparing values from different scrape instants.
Prometheus reports evaluation timestamps at millisecond precision; the JSON
also records the requested evaluation time.

1. Predict the table's values before running the program.
2. Open the exact query in Prometheus or Grafana Explore.
3. Read the returned labels and samples in the JSON report.
4. Stop Grafana using the lab commands, wait until its `up` is 0, then run
   with `--phase down` and a separate output filename.
5. Restart Grafana, wait for `up=1`, then run with `--phase recovered`.

`--phase` selects an expected current state and labels the report. It does
not establish that a fault/recovery happened previously. The lifecycle
script establishes that sequence and separately checks the firing alert.

## Four panels to inspect

| Panel | Query idea | Observation |
|---|---|---|
| Grafana scrape up | Exact label selector | Current 1/0 health indicator |
| Grafana scrape duration (1m avg/max) | Two range functions | Typical versus maximum recent scrape time, in seconds |
| Failed scrape targets | Comparison + count + zero fallback | Current count of failed targets |
| Healthy targets by job | Grouped aggregation | One line per job; Grafana drops to 0 during failure |

Grafana itself is unavailable while stopped. Inspect live failure values in
Prometheus; after Grafana restarts, inspect the retained graph history.
The failed-target Stat panel shows the current value, so it returns to 0
after recovery rather than retaining a past incident count.

## Automated evidence

`test_runtime.sh` runs healthy → down → recovered, generating:

- `healthy.json`, `down.json`, and `recovered.json` with all query results;
- `expected-mismatch.log`: a deliberately incorrect `down` expectation while
  the lab is healthy must fail with a value mismatch;
- the existing runtime log with provisioning, alert, recovery, and cleanup output.

CI retains these files for seven days. The four-panel dashboard's UID,
panel identities/types, datasource UID, and query expressions are checked
through Grafana's API against the source JSON. This verifies provisioning;
browser rendering remains a separate manual check.

Reference: [Prometheus HTTP query API](https://prometheus.io/docs/prometheus/latest/querying/api/).
