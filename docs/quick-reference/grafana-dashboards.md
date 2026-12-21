# Grafana dashboards — find, import, and adapt

A dashboard groups panels. Each panel combines a query, visualization, unit,
and display options. Dashboard variables provide dropdown filters such as
job/instance; the selected time range controls what period you inspect.
Use [PromQL](promql.md) to understand what a Prometheus-backed panel shows.

## Find ready-made dashboards

Open the [Grafana dashboard catalog](https://grafana.com/grafana/dashboards/).
Search by the monitored technology/exporter, then filter by **Prometheus**
as the datasource where appropriate. Examples of search terms: `node exporter`,
`Prometheus`, `PostgreSQL`, or `nginx`.

Check the maintainer, dashboard revision, required plugins, expected exporter,
metric/label names, and Grafana version requirements. The catalog includes
community contributions as well as Grafana-built dashboards; being hosted
there does not guarantee compatibility with your installation.

| Example | Where to get it | Prerequisite |
|---|---|---|
| Node Exporter Full | [Catalog ID **1860**](https://grafana.com/grafana/dashboards/1860-node-exporter-full/) | Node Exporter metrics scraped by Prometheus; the catalog describes a default `node` job |
| Monitoring basics | [This repo's dashboard JSON](../../monitoring/grafana/dashboards/basics.json) | The existing Compose lab, which provisions it automatically |

ID 1860 is a concrete catalog example, not a dashboard verified in this lab.
The current lab has **no Node Exporter**. Importing a dashboard does not
install an exporter, configure scraping, or create missing metrics. Review
the selected revision's collector requirements; some panels may need optional
collectors. A container's `localhost` refers to that container, so choose a
scrape target reachable from Prometheus when adding an exporter later.

## Import by ID, URL, or JSON

Requires a running Grafana instance and permission to create dashboards:

1. Open **Dashboards → New → Import dashboard**.
2. Paste a catalog ID, such as `1860`, or its Grafana.com URL, then select
   **Load**. Alternatively upload/paste the downloaded dashboard JSON.
3. Review the name, destination folder, and UID; avoid overwriting an
   unrelated dashboard with an existing UID.
4. Map requested datasource inputs to your local **Prometheus** datasource.
5. Select **Import**, choose job/instance dropdown values, and inspect panels.

In this repo's lab, Grafana is at `http://127.0.0.1:3000`. Its provisioned
datasource is named `Prometheus`, UID `prometheus`, and server-side URL
`http://prometheus:9090`. Grafana.com is the catalog; the import happens in
your own running Grafana instance.

An ID identifies a catalog dashboard; a UID identifies a dashboard in your
Grafana instance. They are different identifiers. For offline import, download
the JSON in advance; the selected dashboard may still require installed plugins.

## Adapt it to your metrics

1. Inspect a blank panel's query and the **Inspect / Query** information.
2. Check the raw metric in Explore, then its label values. Change hard-coded
   job names or dashboard variable filters to match your targets.
3. For a job dropdown, create a **Query** variable using the Prometheus
   datasource, query type **Label values**, label `job`, and metric `up`.
4. Use `job=~"$job"` when a variable allows multiple values or **All**.
5. Use `$__rate_interval` for counter rate windows and configure the datasource
   scrape interval correctly. The lab uses five-second scrapes.
6. Check units: seconds versus milliseconds, bytes versus bits, percent versus
   a 0–1 fraction. A plausible graph with the wrong unit can mislead.

| Symptom | Check first |
|---|---|
| All panels show No data | Datasource mapping, available metrics, time range |
| Only some panels are empty | Exporter/collector versions, missing labels or metrics |
| Job/instance dropdown is empty | Variable datasource, metric/label filter, refresh settings |
| Datasource not found | Imported hard-coded UID or unmapped datasource input |
| Unknown visualization/plugin | Required plugin and supported Grafana version |
| Rates are empty or erratic | Scrape health, enough samples, rate interval |

## Keep dashboards reproducible

For exploration, import through the UI. For a repeatable setup, review/export
the adapted JSON, record its catalog ID/revision if applicable, map datasource
UIDs, and commit it with a file-provisioning configuration. Avoid fetching a
moving latest community revision automatically on every deployment.

The lab already mounts dashboard JSON and provisioning files. Its dashboard
is managed from Git and marked non-editable; update the source JSON for
persistent changes. UI-imported dashboards live in Grafana's database and
are lost if its data volume is deleted without a backup/export.

This guide documents the workflow; it does not claim a new catalog import
or browser rendering test. The existing lab's own dashboard was verified
through Grafana APIs in the [monitoring evidence](../lab-evidence.md).

Official: [import dashboards](https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/import-dashboards/),
[template variables](https://grafana.com/docs/grafana/latest/datasources/prometheus/template-variables/),
[provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/).
