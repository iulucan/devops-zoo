#!/usr/bin/env bash
set -euo pipefail
: "${JENKINS_ADMIN_PASSWORD:?Set a disposable local Jenkins password}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export JENKINS_PORT="${JENKINS_PORT:-18081}"
export LAB_SOURCE_REVISION="$(git -C "$root/.." rev-parse HEAD)"
project="jenkins-lab-$$-${RANDOM}"
compose=(docker compose --project-name "$project" --file "$root/compose.yaml")
cleanup() {
  status=$?
  if [[ "$status" -ne 0 ]]; then
    "${compose[@]}" logs --tail 100 || true
  fi
  if ! "${compose[@]}" down --volumes --remove-orphans; then
    [[ "$status" -ne 0 ]] || status=1
  fi
  exit "$status"
}
trap cleanup EXIT
"${compose[@]}" config --quiet
"${compose[@]}" up --build --detach
python3 "$root/verify_runtime.py" --url "http://127.0.0.1:$JENKINS_PORT" --output "$root/../.lab-output/jenkins/runtime"
python3 - "$root/../.lab-output/jenkins/runtime/summary.json" <<'PY'
import json, sys
from pathlib import Path
summary = json.loads(Path(sys.argv[1]).read_text())
assert summary['jenkins_version'] == '2.580.2', 'retained core version differs'
assert summary['controller_executors'] == 0 and summary['agent_executors'] == 1
assert summary['anonymous_api_denied'] and summary['jenkinsfile_validated']
assert [b['result'] for b in summary['builds']] == ['SUCCESS', 'FAILURE', 'SUCCESS']
assert [b['failures'] for b in summary['builds']] == [0, 1, 0]
assert [len(b['artifacts']) for b in summary['builds']] == [4, 0, 4]
assert all(b['tests'] == 3 for b in summary['builds'])
print('PASS: retained evidence contract verified independently after serialization')
PY
echo 'PASS: Jenkins runtime assertions complete; disposable resources cleaned on exit'
