# PromQL — practical query reference

**PromQL** means **Prometheus Query Language**. Use it in Prometheus's query
UI, Grafana Explore/panels, and Prometheus recording/alert rules.
Start the [monitoring lab](../../monitoring/README.md) for the first
examples; the application examples later require additional metrics.

## Read a selector

```promql
up{job="grafana"}
```

`up` is the metric name; `job="grafana"` selects a label value. Prometheus
adds `job` and `instance` labels to scrape targets. `up=1` means the last
scrape succeeded; `up=0` means it failed.

| Query | What it selects/returns |
|---|---|
| `up` | All currently selected target-up series |
| `up{job="grafana"}` | Exact job match |
| `up{job!="grafana"}` | Jobs other than Grafana |
| `up{job=~"grafana|prometheus"}` | Regex match; `!~` excludes regex matches |
| `up{job="grafana"}[5m]` | Samples for that series over the preceding five minutes |
| `up == 0` | Failed series only; their sample values remain 0 |
| `up == bool 0` | A 1 for each failed series and 0 for each successful series |

At one evaluation time, a selector such as `up` produces an **instant vector**:
one current sample per series. `[5m]` produces a **range vector** of samples
per series, usually consumed by a function. A graph's time range is separate:
it evaluates an expression repeatedly across timestamps.

## Queries available in this lab

For a runnable exercise with predicted values and saved query responses, use
the [live workbook](../../monitoring/docs/promql-workbook.md).

```promql
sum by (job) (up)                           # successful target count per job
count(up == 0) or vector(0)                  # failed target count, including zero
avg_over_time(scrape_duration_seconds[5m])   # average scrape duration per target
max_over_time(scrape_duration_seconds[5m])   # maximum scrape duration per target
topk(3, scrape_duration_seconds)             # up to three slowest current scrapes
absent(up{job="missing-job"})                # 1 when no matching series exists
ALERTS{alertstate="firing"}                  # current firing alert series
```

Try the raw metric first, then add a selector, then a function/aggregation.
Grafana's **Time series** panel suits trends; a **Stat** panel suits a single
current total. `by (job)` preserves the job dimension; plain `sum(...)`
combines all input series. Missing data is different from a measured zero.

## Counters: rate versus increase

The following names/labels are illustrative application instrumentation,
**not supplied by the current two-service lab**:

```promql
sum(rate(http_requests_total[5m]))
sum by (status) (rate(http_requests_total[5m]))
sum(increase(http_requests_total[1h]))
```

- `rate(counter[5m])`: average events **per second** over the window.
- `increase(counter[1h])`: estimated total increase during the hour; it may
  be fractional because calculation extrapolates to the window boundaries.
- Both account for counter resets. Apply `rate`/`increase` per series before
  summing so a restart of one instance is handled correctly.
- `irate` uses the last two samples and is more sensitive to spikes. A stable
  windowed `rate` is generally easier to reason about for alert conditions.

Use rates for counters, not for a gauge such as current temperature. A rate
needs enough samples; increasing the window can help after checking scrapes.

## Percentages and latency

For an instrumented application with a `status` label, total 5xx error percent:

```promql
100 * sum(rate(http_requests_total{status=~"5.."}[5m]))
    / sum(rate(http_requests_total[5m]))
```

With no traffic the denominator can be zero; if no matching error series
exists, the numerator may be absent. Decide how to represent those cases
rather than treating every empty/NaN result as a healthy zero. When grouping
by service/job, preserve matching grouping labels in numerator and denominator.

For a **classic histogram**, p95 request latency per service:

```promql
histogram_quantile(
  0.95,
  sum by (le, service) (rate(http_request_duration_seconds_bucket[5m]))
)
```

This needs actual bucket series with `le` and the chosen `service` label.
Keep `le` when aggregating classic buckets. The result is an estimated 95th
percentile in seconds; it is not an average. Native histograms use a different
query shape. Do not average p95 values from multiple instances to obtain a
combined p95.

## Inside Grafana

```promql
sum by (status) (rate(http_requests_total{job=~"$job"}[$__rate_interval]))
```

`$job` is a configured dashboard variable; regex matching supports multiple
selections. `$__rate_interval` is expanded by Grafana using scrape-interval
information. These placeholders are not raw PromQL accepted by Prometheus:
replace them with concrete values when reproducing a query there.

Official: [query basics](https://prometheus.io/docs/prometheus/latest/querying/basics/),
[functions](https://prometheus.io/docs/prometheus/latest/querying/functions/),
[Grafana variables](https://grafana.com/docs/grafana/latest/datasources/prometheus/template-variables/).
