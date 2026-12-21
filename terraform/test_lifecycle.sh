#!/usr/bin/env bash
# All apply/destroy operations target a fresh temporary copy of this local-only lab.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
work="$(mktemp -d "${TMPDIR:-/tmp}/terraform-basics.XXXXXX")"
evidence="$root/../.lab-output/terraform"
export TF_IN_AUTOMATION=1 TF_INPUT=0 CHECKPOINT_DISABLE=1 TF_WORKSPACE=default
export TF_DATA_DIR="$work/.terraform"
complete=false
tf=(terraform -chdir="$work")
cleanup() {
  status=$?
  if [[ "$complete" != true && -f "$work/terraform.tfstate" ]]; then
    if ! "${tf[@]}" destroy -input=false -auto-approve -no-color -lock-timeout=10s; then
      echo "Cleanup failed; temporary state retained at $work" >&2
      exit 1
    fi
  fi
  rm -rf "$work"
  exit "$status"
}
trap cleanup EXIT
mkdir -p "$evidence"
cp "$root/"*.tf "$work/"
cp -R "$root/examples" "$work/"

expect_plan() {
  local expected="$1" file="$2"
  shift 2
  local result
  if "${tf[@]}" plan -input=false -no-color -lock-timeout=10s -detailed-exitcode -out="$work/$file" "$@"; then
    result=0
  else
    result=$?
  fi
  [[ "$result" -eq "$expected" ]] || { echo "Expected plan exit $expected, got $result" >&2; return 1; }
  echo "PASS: $file detailed exit code $result"
}

reject_input() {
  local name="$1" input="$2" expected="$3" result
  if "${tf[@]}" plan -input=false -no-color -var="$input" > "$work/invalid-$name.log" 2>&1; then
    echo "FAIL: invalid $name was accepted" >&2
    return 1
  else
    result=$?
  fi
  [[ "$result" -eq 1 ]]
  grep -Fq 'Invalid value for variable' "$work/invalid-$name.log"
  grep -Fq "$expected" "$work/invalid-$name.log"
  echo "PASS: invalid $name rejected by variable validation"
}

check_plan() {
  python3 - "$work/$1.json" "$1" <<'PY'
import json, sys
from pathlib import Path
plan, phase = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2]
addresses = {f'terraform_data.service["{name}"]' for name in ('api', 'worker')}
resources = plan['resource_changes']
assert {r['address'] for r in resources} == addresses
assert all(r['provider_name'] == 'terraform.io/builtin/terraform' and r['type'] == 'terraform_data' for r in resources)
changed = {r['address']: r['change']['actions'] for r in resources if r['change']['actions'] != ['no-op']}
expected = {
    'create': {address: ['create'] for address in addresses},
    'update': {'terraform_data.service["api"]': ['update']},
    'destroy': {address: ['delete'] for address in addresses},
}[phase]
assert changed == expected, (phase, changed)
print(f'PASS: reviewed {phase} plan actions before apply')
PY
}

terraform -chdir="$root" fmt -check -recursive
"${tf[@]}" version -json > "$work/version.json"
"${tf[@]}" init -input=false -no-color
"${tf[@]}" validate -no-color
reject_input environment 'environment=qa' 'Environment must be dev, staging, or prod.'
reject_input port 'services={api={port=0,replicas=1}}' 'Each service needs an integer port'
reject_input replicas 'services={api={port=8080,replicas=1.5}}' 'Each service needs an integer port'
reject_input empty-services 'services={}' 'Services must be nonempty'

expect_plan 2 create.tfplan -var-file="$work/examples/dev.tfvars"
"${tf[@]}" show -json "$work/create.tfplan" > "$work/create.json"
check_plan create
"${tf[@]}" apply -input=false -no-color "$work/create.tfplan"
"${tf[@]}" output -json > "$work/initial-outputs.json"
expect_plan 0 unchanged.tfplan -var-file="$work/examples/dev.tfvars"
expect_plan 2 update.tfplan -var-file="$work/examples/scaled.tfvars"
"${tf[@]}" show -json "$work/update.tfplan" > "$work/update.json"
check_plan update
"${tf[@]}" apply -input=false -no-color "$work/update.tfplan"
"${tf[@]}" output -json > "$work/updated-outputs.json"
expect_plan 0 unchanged-after-update.tfplan -var-file="$work/examples/scaled.tfvars"
expect_plan 2 destroy.tfplan -destroy -var-file="$work/examples/scaled.tfvars"
"${tf[@]}" show -json "$work/destroy.tfplan" > "$work/destroy.json"
check_plan destroy
"${tf[@]}" apply -input=false -no-color "$work/destroy.tfplan"
"${tf[@]}" show -json > "$work/final-state.json"
"${tf[@]}" state list > "$work/final-addresses.txt"

python3 - "$work" "$evidence/summary.json" <<'PY'
import json
from pathlib import Path
import sys

work = Path(sys.argv[1])
def load(name):
    return json.loads((work / name).read_text())
before, after = load('initial-outputs.json'), load('updated-outputs.json')
initial_ids = before['service_ids']['value']
assert set(initial_ids) == {'api', 'worker'} and all(initial_ids.values())
assert initial_ids == after['service_ids']['value'], 'update unexpectedly replaced a record'
assert before['service_specs']['value'] == {
    'api': {'name': 'dev-lab-api', 'port': 8080, 'replicas': 1},
    'worker': {'name': 'dev-lab-worker', 'port': 9090, 'replicas': 1},
}
assert after['service_specs']['value']['api']['replicas'] == 2
assert after['service_specs']['value']['worker'] == before['service_specs']['value']['worker']
values = load('final-state.json').get('values') or {}
assert not values.get('root_module', {}).get('resources', [])
assert not (work / 'final-addresses.txt').read_text().strip()
summary = {
    'terraform_version': load('version.json')['terraform_version'],
    'created_records': 2, 'updated_records': 1, 'replaced_records': 0,
    'destroyed_records': 2, 'remaining_records': 0,
    'invalid_inputs_rejected': ['environment', 'port', 'replicas', 'empty-services'],
    'no_change_plan_exit_codes': [0, 0], 'changed_plan_exit_codes': [2, 2, 2],
}
Path(sys.argv[2]).write_text(json.dumps(summary, indent=2) + '\n')
print('PASS: create, outputs, no-op plans, in-place update, stable IDs, destroy, and empty state')
PY
complete=true
echo 'PASS: temporary Terraform state and plans cleaned up on exit; summary retained'
