#!/usr/bin/env bash
set -euo pipefail
: "${GRAFANA_ADMIN_PASSWORD:?Set a disposable lab password}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MONITORING_PROM_PORT="${MONITORING_PROM_PORT:-19090}"
export MONITORING_GRAFANA_PORT="${MONITORING_GRAFANA_PORT:-13000}"
project="monitoring-smoke-$$-${RANDOM}"
compose=(docker compose --project-name "$project" --file "$root/compose.yaml")
prom="http://127.0.0.1:$MONITORING_PROM_PORT"
grafana="http://127.0.0.1:$MONITORING_GRAFANA_PORT"
evidence="$root/../.lab-output/monitoring-queries"
mkdir -p "$evidence"
cleanup() {
  status=$?
  if [[ "$status" -ne 0 ]]; then
    "${compose[@]}" logs --tail 60 || true
  fi
  if ! "${compose[@]}" down --volumes --remove-orphans; then
    [[ "$status" -ne 0 ]] || status=1
  fi
  exit "$status"
}
trap cleanup EXIT

wait_value() {
  local query="$1" expected="$2"
  for ((attempt=0; attempt<90; attempt++)); do
    if curl --noproxy '*' -fsS --max-time 3 --get --data-urlencode "query=$query" "$prom/api/v1/query" 2>/dev/null |
      python3 -c 'import json,sys; d=json.load(sys.stdin); r=d.get("data",{}).get("result",[]); sys.exit(0 if d.get("status")=="success" and len(r)==1 and r[0]["value"][1]==sys.argv[1] else 1)' "$expected" 2>/dev/null; then
      echo "PASS: $query = $expected"
      return 0
    fi
    sleep 2
  done
  echo "Timed out: $query expected $expected" >&2
  return 1
}

"${compose[@]}" config --quiet
"${compose[@]}" run --rm --no-deps --entrypoint /bin/promtool prometheus check config /etc/prometheus/prometheus.yml
"${compose[@]}" run --rm --no-deps --entrypoint /bin/promtool prometheus test rules /etc/prometheus/alerts.test.yml
"${compose[@]}" up --detach
wait_value 'up{job="grafana"}' 1
wait_value 'up{job="prometheus"}' 1
wait_value 'count(ALERTS{alertname="GrafanaTargetDown"}) or vector(0)' 0
python3 "$root/verify_queries.py" --url "$prom" --phase healthy --output "$evidence/healthy.json"
if python3 "$root/verify_queries.py" --url "$prom" --phase down > "$evidence/expected-mismatch.log" 2>&1; then
  echo 'FAIL: incorrect expected state was accepted' >&2
  exit 1
else
  mismatch_status=$?
fi
[[ "$mismatch_status" -eq 1 ]]
grep -Fq 'up values differ' "$evidence/expected-mismatch.log"
echo 'PASS: incorrect expected state rejected with a value mismatch'

curl --noproxy '*' -fsS --max-time 15 --user "iulucan:$GRAFANA_ADMIN_PASSWORD" "$grafana/api/datasources/uid/prometheus/health" |
  python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["status"]=="OK", d; print("PASS: Grafana datasource connects to Prometheus")'
curl --noproxy '*' -fsS --max-time 15 --user "iulucan:$GRAFANA_ADMIN_PASSWORD" "$grafana/api/dashboards/uid/monitoring-basics" |
  python3 -c '
import json,sys
from pathlib import Path
actual=json.load(sys.stdin)["dashboard"]
expected=json.loads(Path(sys.argv[1]).read_text())
assert actual["uid"] == expected["uid"]
assert len(actual["panels"]) == 4
for a,e in zip(sorted(actual["panels"],key=lambda p:p["id"]),sorted(expected["panels"],key=lambda p:p["id"])):
    assert (a["id"],a["title"],a["type"]) == (e["id"],e["title"],e["type"])
    assert a["datasource"]["uid"] == e["datasource"]["uid"]
    assert [t["expr"] for t in a["targets"]] == [t["expr"] for t in e["targets"]]
print("PASS: four-panel dashboard and query configuration provisioned")
' "$root/grafana/dashboards/basics.json"

"${compose[@]}" stop grafana
wait_value 'up{job="grafana"}' 0
wait_value 'count(ALERTS{alertname="GrafanaTargetDown",alertstate="firing"}) or vector(0)' 1
python3 "$root/verify_queries.py" --url "$prom" --phase down --output "$evidence/down.json"
"${compose[@]}" start grafana
wait_value 'up{job="grafana"}' 1
wait_value 'count(ALERTS{alertname="GrafanaTargetDown",alertstate="firing"}) or vector(0)' 0
python3 "$root/verify_queries.py" --url "$prom" --phase recovered --output "$evidence/recovered.json"
echo 'PASS: config, rules, four-panel provisioning, 27 live PromQL checks, failure and recovery'
