# Prometheus and Grafana · basic questions and answers

[Monitoring lab](../README.md) · [Live PromQL workbook](../docs/promql-workbook.md) · [Cheat sheet](../../docs/quick-reference/monitoring.md) · [PromQL reference](../../docs/quick-reference/promql.md) · [Verification boundaries](../../docs/lab-evidence.md)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions check the concepts behind the [two-service lab](../README.md).
They do not repeat the [live PromQL workbook](../docs/promql-workbook.md), which
checks real query results against a running Prometheus; use the workbook when
you want to see numbers. You do not need to run anything to use this page. It
is not connected to the [learning progress](../../docs/progress/README.md)
records, so no score is stored and opening the page proves nothing about your
practice.

## How to read the answers

Explanations are written at the level of the general, public Prometheus and
Grafana documentation. Where an answer ends with **Checked locally**, the check
was really run and the result was observed. Answers without that line are
explanations only; this repository has not demonstrated them here. No
Prometheus, Grafana or container was started for this page, so statements about
how PromQL, alerts and dashboards behave are explanations, not observations.
See the [verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--metrics-and-scraping) | Metrics, metric types, scraping and the `up` series |
| [02](#02--promql) | Selectors, vectors, aggregation, rates and missing data |
| [03](#03--alerting) | Alert rules, pending and firing, Alertmanager and absence |
| [04](#04--grafana-and-good-practice) | Grafana's role, provisioning, panels, cardinality and local safety |

## 01 · Metrics and scraping

### MON-01.1 · What are a metric, a label and a time series, and how do metrics differ from logs and traces?

<details>
<summary>Reveal answer and reasoning</summary>

A metric is a named measurement. Labels are key-value pairs that add
dimensions to it, and one exact metric name plus one exact label set is one time
series: a list of timestamped samples. Metrics show trends and totals, logs
explain individual events, and traces follow a single request across
components. They answer different questions and complement each other.

</details>

### MON-01.2 · What is the difference between a counter, a gauge and a histogram?

<details>
<summary>Reveal answer and reasoning</summary>

A counter only goes up (and resets to zero when a process restarts), so you
look at how fast it grows. A gauge is a current value that can rise and fall,
such as a queue length. A histogram records a distribution in buckets together
with a count and a sum, which lets you estimate percentiles. Choose the
function that matches the type: rates for counters, not for gauges.

</details>

### MON-01.3 · How does Prometheus get its data, and what is an exporter?

<details>
<summary>Reveal answer and reasoning</summary>

Prometheus pulls: it requests each target's metrics endpoint at a fixed
interval (a scrape) and stores the samples. An exporter is a small program that
exposes the measurements of another system in a format Prometheus can scrape.
Prometheus adds the `job` and `instance` labels to what it scrapes.

**Checked locally:** parsing the lab's Prometheus configuration showed a
5-second scrape interval and two jobs, `prometheus` and `grafana`, with the
targets `prometheus:9090` and `grafana:3000`. Python 3.9.6 with PyYAML 6.0.3,
2026-12-30.

</details>

### MON-01.4 · What does the `up` series tell you, and what does it not tell you?

<details>
<summary>Reveal answer and reasoning</summary>

For every scraped target Prometheus records `up`: 1 if the last scrape
succeeded and 0 if it failed. It says the target's metrics endpoint answered.
It does not say the service works for its users: a process can answer a scrape
while its main function is broken. Treat `up` as a first, basic signal.

**Checked locally:** the lab's alert rule and the first dashboard panel both
select `up{job="grafana"}` (read from the parsed files). Python 3.9.6 with
PyYAML 6.0.3, 2026-12-30.

</details>

### MON-01.5 · Why do the lab's configuration files use `prometheus:9090` and not `localhost:9090`?

<details>
<summary>Reveal answer and reasoning</summary>

Inside a container, `localhost` means that container itself. In a Compose
network, services reach each other by service name, so Grafana must use
`http://prometheus:9090` to find Prometheus. From your own browser, on the other
hand, you use the published address on your machine.

**Checked locally:** the lab's Grafana datasource file sets the URL to
`http://prometheus:9090` with proxy access and marks it as the default
datasource. Python 3.9.6 with PyYAML 6.0.3, 2026-12-30.

</details>

## 02 · PromQL

### MON-02.1 · What is the difference between an instant vector and a range vector?

<details>
<summary>Reveal answer and reasoning</summary>

An instant vector has one sample per series at a single evaluation time, for
example `up`. A range vector, written with a window such as `up[5m]`, holds all
samples of each series over that window. Range vectors are usually passed to a
function such as `rate` or `avg_over_time`. A graph repeats the evaluation at
many timestamps, which is a separate idea from the range vector's window.

</details>

### MON-02.2 · What do the label matchers `=`, `!=`, `=~` and `!~` do?

<details>
<summary>Reveal answer and reasoning</summary>

`=` selects an exact value and `!=` excludes it. `=~` matches a regular
expression and `!~` excludes matches. A regular expression is anchored to the
whole value, so `job=~"graf.*"` matches `grafana`, while `job=~"graf"` matches
nothing.

</details>

### MON-02.3 · What does `sum by (job) (up)` return, and how does it differ from `sum(up)`?

<details>
<summary>Reveal answer and reasoning</summary>

`sum by (job) (up)` adds the values of `up` separately for each job and keeps
the `job` label, so you get one series per job. `sum(up)` collapses everything
into a single number. Use `by` to keep a dimension you still need, and note
that with `up` the sum counts successful targets. The workbook shows this query
with predicted and actual values.

</details>

### MON-02.4 · When do you use `rate` and when `increase`, and why before `sum`?

<details>
<summary>Reveal answer and reasoning</summary>

For a counter, `rate(x[5m])` gives the average per-second growth over the
window and `increase(x[1h])` the estimated total growth, which may be
fractional. Both handle counter resets. Apply them to each series first and add
the results afterwards, otherwise a restart of one instance distorts the sum.
These functions are for counters, not for gauges. The lab itself exposes no
application counters, so these queries need an instrumented application.

</details>

### MON-02.5 · What is the difference between `up == 0`, `up == bool 0`, `count(up == 0) or vector(0)` and `absent(...)`?

<details>
<summary>Reveal answer and reasoning</summary>

`up == 0` filters: it returns only series whose value is 0, and returns
nothing when all targets are up. `up == bool 0` returns every series with a 1
where the comparison is true and 0 where it is false. `count(...)` on an empty
result also returns nothing, so `or vector(0)` supplies an explicit 0 and makes
a panel show 0 instead of "no data". `absent(...)` returns 1 only when no series
matches at all. Missing data and a measured zero are different situations.

**Checked locally:** the lab's third dashboard panel uses exactly the query
`count(up == 0) or vector(0)` (read from the parsed dashboard JSON). The
results of these queries were not evaluated here; the workbook's CI run does
that against a real Prometheus. Python 3.9.6, 2026-12-30.

</details>

## 03 · Alerting

### MON-03.1 · What are the parts of a Prometheus alert rule?

<details>
<summary>Reveal answer and reasoning</summary>

`alert` names the rule. `expr` is a PromQL expression and the alert is active
for every series it returns. `for` says how long the expression must stay true
before the alert fires. `labels` add routing information such as severity, and
`annotations` carry human-readable text such as a summary.

**Checked locally:** the lab's single rule parsed as `GrafanaTargetDown` with
`expr: up{job="grafana"} == 0`, `for: 30s`, label `severity: warning` and the
annotation `summary`. Python 3.9.6 with PyYAML 6.0.3, 2026-12-30.

</details>

### MON-03.2 · What are the alert states, and why is there a `pending` state?

<details>
<summary>Reveal answer and reasoning</summary>

An alert is inactive while its expression returns nothing, pending when it
first returns something and the `for` time has not yet passed, and firing once
it has stayed true for the whole `for` period. Pending avoids alerting on a
single failed scrape or a short blip. Rules are evaluated at the evaluation
interval, so the exact firing moment depends on it as well.

**Checked locally:** the lab's rule-test file parsed with three cases: a healthy
series expects no alert, a series that stays down expects no alert at 15
seconds and one alert at 30 seconds, and a recovering series expects none at 45
seconds. The test was read, not run, because `promtool` is not installed here.
Python 3.9.6 with PyYAML 6.0.3, 2026-12-30.

</details>

### MON-03.3 · What does Alertmanager do, and why does the lab's alert send no message?

<details>
<summary>Reveal answer and reasoning</summary>

Prometheus evaluates rules and sends firing alerts to Alertmanager.
Alertmanager groups and deduplicates them, applies silences and routes
notifications to receivers such as email or chat. The lab configures no
Alertmanager and no receiver, so its alert is only visible on the Prometheus
alerts page.

</details>

### MON-03.4 · How can you test alert rules without waiting for a real failure?

<details>
<summary>Reveal answer and reasoning</summary>

Prometheus' `promtool` can run rule unit tests: a test file defines synthetic
input series, then states which alerts should (or should not) exist at given
evaluation times. This tests the rule logic quickly and repeatably, but not
the scraping, networking or notification path. The lab's own runtime script
runs such tests, and its CI run is the place to look for the result.

</details>

### MON-03.5 · If a target disappears from configuration, will `up == 0` alert?

<details>
<summary>Reveal answer and reasoning</summary>

Not necessarily. A target that is no longer discovered has no `up` series any
more, instead of a series with the value 0, so `up == 0` returns nothing and
the alert never fires. To catch a missing series you need a separate rule, for
example with `absent()`, and you must decide how long a series may be missing
before that is an incident.

</details>

## 04 · Grafana and good practice

### MON-04.1 · What are the roles of Prometheus and Grafana, and does Grafana store your metrics?

<details>
<summary>Reveal answer and reasoning</summary>

Prometheus scrapes, stores and queries the time series and evaluates alert
rules. Grafana connects to data sources, runs queries and draws the results as
dashboards. A dashboard is a set of queries and visual settings, not a place
where metrics are stored. Grafana also has its own alerting features, which are
separate from Prometheus alert rules.

</details>

### MON-04.2 · What does provisioning mean for datasources and dashboards, and why use it?

<details>
<summary>Reveal answer and reasoning</summary>

Provisioning loads datasources and dashboards from files when Grafana starts,
so the configuration lives in Git and can be reviewed and reproduced instead of
being clicked together in the interface. A provisioned dashboard can be marked
non-editable so that interface changes do not become the source of truth: edit
the JSON in Git instead.

**Checked locally:** the lab's datasource is marked not editable, its dashboard
provider loads files into the folder `DevOps learning` and is not editable, and
the dashboard file `monitoring-basics` parsed with four panels. Python 3.9.6
with PyYAML 6.0.3, 2026-12-30.

</details>

### MON-04.3 · How do you choose a panel type, unit and time range?

<details>
<summary>Reveal answer and reasoning</summary>

A stat panel suits one current number, such as the count of failed targets. A
time series panel suits trends over time. Set the unit so values mean
something (seconds, percent), and check the time range and refresh interval,
because a panel can look empty simply because the range contains no data. Try
the query in Explore before building the panel.

**Checked locally:** the lab dashboard's four panels parsed as two `stat`
panels (scrape up, failed targets) and two `timeseries` panels (scrape
duration, healthy targets by job), with a 15-minute range and 5-second refresh.
Python 3.9.6, 2026-12-30.

</details>

### MON-04.4 · Why must label values stay bounded?

<details>
<summary>Reveal answer and reasoning</summary>

Every distinct combination of label values is a separate time series, and each
series costs memory and storage. Labels with unbounded values, such as user IDs,
request IDs or raw URLs, can create huge numbers of series (high cardinality)
and make Prometheus slow or unstable. Use labels with a small, known set of
values, such as service, status class or route template, and never put secrets
into labels.

</details>

### MON-04.5 · What keeps the local lab small and safe?

<details>
<summary>Reveal answer and reasoning</summary>

The lab bounds disk use with a short retention time, binds its web ports to the
loopback address so they are not reachable from the network, mounts its
configuration read-only and does not commit the Grafana admin password. Short
intervals and a 30-second alert hold are chosen for a quick exercise, not as
production values.

**Checked locally:** `docker compose config` for the lab's `compose.yaml`
(rendered only, no containers started) showed both ports published on
`127.0.0.1`, the Prometheus retention flag set to `24h`, the provisioning,
dashboard and Prometheus configuration folders mounted read-only, and a refusal
to render until `GRAFANA_ADMIN_PASSWORD` was set; a placeholder value was used.
Docker 29.8.2, 2026-12-30.

</details>

## What was checked

The **Checked locally** notes come from Python 3.9.6 with PyYAML 6.0.3 and
Docker 29.8.2 on macOS on 2026-12-30. Only two kinds of checks were run:
parsing the lab's configuration, rule-test and dashboard files, and rendering
the Compose file with `docker compose config`. No Prometheus, Grafana,
`promtool` or container was started, and no PromQL expression was evaluated, so
what queries return and how alerts change state is explanation only. The
lab's pinned versions are Prometheus v3.15.1 and Grafana 13.3.0; their
behavior is exercised by the [runtime script](../test_runtime.sh) and the
[PromQL workbook](../docs/promql-workbook.md) in CI.

Sources:
[Prometheus overview](https://prometheus.io/docs/introduction/overview/),
[Data model](https://prometheus.io/docs/concepts/data_model/),
[Metric types](https://prometheus.io/docs/concepts/metric_types/),
[Querying basics](https://prometheus.io/docs/prometheus/latest/querying/basics/),
[Query functions](https://prometheus.io/docs/prometheus/latest/querying/functions/),
[Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/),
[Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/),
[Unit testing for rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/),
[Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/),
[Grafana Prometheus datasource](https://grafana.com/docs/grafana/latest/datasources/prometheus/).
Reference review: **2026-12-30**; use documentation matching your installed version.

[Monitoring lab](../README.md) · [Live PromQL workbook](../docs/promql-workbook.md)
