#!/usr/bin/env python3
"""Read-only PromQL workbook for this repository's two-target Compose lab."""

import argparse
import json
import math
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import ProxyHandler, build_opener


def require(condition, message):
    if not condition:
        raise ValueError(message)


def value(row):
    number = float(row["value"][1])
    require(math.isfinite(number), "non-finite sample returned")
    return number


def by_job(rows):
    require(len(rows) == 2, "expected exactly two target series")
    jobs = {row["metric"]["job"]: value(row) for row in rows}
    require(set(jobs) == {"grafana", "prometheus"}, "unexpected job labels")
    return jobs


def run(url, phase):
    timestamp = time.time()
    opener = build_opener(ProxyHandler({}))
    results = []

    def query(expression):
        params = urlencode({"query": expression, "time": f"{timestamp:.6f}"})
        with opener.open(f"{url.rstrip('/')}/api/v1/query?{params}", timeout=5) as response:
            payload = json.load(response)
        require(payload.get("status") == "success", f"query failed: {expression}")
        require(not payload.get("warnings"), f"query warnings: {payload.get('warnings')}")
        data = payload["data"]
        require(data["resultType"] == "vector", "expected an instant-vector result")
        rows = data["result"]
        for row in rows:
            value(row)
        results.append({"query": expression, "result": rows})
        return rows

    def single(expression, expected):
        rows = query(expression)
        require(len(rows) == 1 and value(rows[0]) == expected,
                f"unexpected value for {expression}: expected {expected}")

    grafana_up = 0 if phase == "down" else 1
    expected = {"grafana": grafana_up, "prometheus": 1}
    selected = by_job(query('up{job=~"grafana|prometheus"}'))
    require(selected == expected, f"up values differ: expected {expected}, got {selected}")
    grouped = by_job(query("sum by (job) (up)"))
    require(grouped == expected, "grouped healthy-target counts differ")
    single("count(up == 0) or vector(0)", 1 - grafana_up)
    single('up{job="grafana"} == bool 0', 1 - grafana_up)
    single('absent(up{job="missing-job"})', 1)

    averages = by_job(query("avg_over_time(scrape_duration_seconds[1m])"))
    maxima = by_job(query("max_over_time(scrape_duration_seconds[1m])"))
    for job in expected:
        require(0 <= averages[job] <= maxima[job] + 1e-12,
                f"unexpected duration range for {job}")
    top = query("topk(1, scrape_duration_seconds)")
    maximum = query("max(scrape_duration_seconds)")
    require(len(top) == len(maximum) == 1, "expected one top/max series")
    require(top[0]["metric"]["job"] in expected, "unexpected top-k job")
    require(math.isclose(value(top[0]), value(maximum[0]), rel_tol=1e-9, abs_tol=1e-12),
            "top-k value differs from maximum")

    for result in results:
        print(f"PASS [{phase}]: {result['query']}")
    print(f"PASS: {len(results)} live PromQL checks ({phase})")
    return {"phase": phase, "evaluated_at": timestamp, "queries": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:9090")
    parser.add_argument("--phase", choices=("healthy", "down", "recovered"), default="healthy")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = run(args.url, args.phase)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2) + "\n")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
