#!/usr/bin/env bash
# Run from the repository root with a binary built for the current OS/CPU.
set -euo pipefail

binary="${1:?Usage: bash github-actions/smoke.sh path/to/hello}"
port="${SMOKE_PORT:-18083}"
log_file="$(mktemp)"
server_pid=''
cleanup() {
  if [[ -n "$server_pid" ]]; then
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
  fi
  cat "$log_file"
  rm -f "$log_file"
}
trap cleanup EXIT

PORT="$port" "$binary" > "$log_file" 2>&1 &
server_pid=$!
ready=false
for ((attempt = 0; attempt < 50; attempt++)); do
  sleep 0.1
  kill -0 "$server_pid" 2>/dev/null || { echo 'Server exited before readiness' >&2; exit 1; }
  if [[ "$(curl --noproxy '*' --fail --silent --max-time 1 "http://127.0.0.1:$port/healthz" || true)" == 'ok' ]]; then
    ready=true
    break
  fi
done
[[ "$ready" == true ]] || { echo 'Health check timed out' >&2; exit 1; }
response="$(curl --noproxy '*' --fail --silent --show-error --max-time 2 "http://127.0.0.1:$port/")"
[[ "$response" == 'hello from a multi-stage build' ]]
kill -0 "$server_pid"
echo 'PASS: downloaded binary serves /healthz and /'
