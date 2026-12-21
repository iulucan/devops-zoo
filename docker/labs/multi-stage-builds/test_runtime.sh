#!/usr/bin/env bash
# Build and exercise only disposable containers created by this script.
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
image="${1:-devops-hello:smoke}"
case "${2:-}" in
  ""|--use-existing) ;;
  *) echo "Usage: bash test_runtime.sh [IMAGE] [--use-existing]" >&2; exit 2 ;;
esac
docker info >/dev/null
if [ "${2:-}" != --use-existing ]; then
  docker build -t "$image" "$project_dir"
fi
test "$(docker image inspect "$image" --format '{{.Config.User}}')" = '65532:65532'
container_ids=""
cleanup() {
  result=$?
  trap - EXIT
  for id in $container_ids; do
    if [ "$result" -ne 0 ]; then docker logs "$id" || true; fi
    docker rm -f "$id" >/dev/null || true
  done
  exit "$result"
}
trap cleanup EXIT

for port in 8080 9090; do
  args=(docker run --detach --read-only --tmpfs /tmp:rw,noexec,nosuid,size=16m
        --cap-drop ALL --security-opt no-new-privileges
        --publish "127.0.0.1::$port")
  if [ "$port" = 9090 ]; then args+=(--env PORT=9090); fi
  args+=("$image")
  id="$("${args[@]}")"
  container_ids="$container_ids $id"
  host_port="$(docker port "$id" "$port/tcp")"
  url="http://$host_port"
  response=""
  for attempt in {1..30}; do
    if response="$(curl --connect-timeout 1 --max-time 2 --fail --silent "$url/")"; then break; fi
    sleep 1
  done
  test "$response" = 'hello from a multi-stage build'
  test "$(curl --max-time 5 --fail --silent "$url/healthz")" = ok
  docker inspect "$id" | python3 -c '
import json,sys
c=json.load(sys.stdin)[0]
assert c["HostConfig"]["ReadonlyRootfs"]
assert "ALL" in c["HostConfig"]["CapDrop"]
assert any(v.startswith("no-new-privileges") for v in c["HostConfig"]["SecurityOpt"])
'
  echo "PASS: port $port, root and health responses, non-root read-only container"
done
docker image inspect "$image" --format 'Image bytes: {{.Size}}; runtime user: {{.Config.User}}'
