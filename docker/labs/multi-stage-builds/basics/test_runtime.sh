#!/usr/bin/env bash
set -euo pipefail

lab_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
image="${1:-dockerfile-basics:lab}"
docker info >/dev/null
docker build -t "$image" "$lab_dir"
docker image inspect "$image" | python3 -c '
import json,sys
image=json.load(sys.stdin)[0]
config=image["Config"]
assert config["User"]=="10001:10001"
assert config["WorkingDir"]=="/site"
assert config["Entrypoint"]==["httpd"]
assert config["Cmd"]==["-f", "-p", "8080", "-h", "/site"]
assert "8080/tcp" in config["ExposedPorts"]
assert image["RootFS"]["Layers"]
print("PASS: image user, working directory, entrypoint, default arguments, port metadata, and filesystem layers")
'
docker image history "$image" --no-trunc --format '{{.CreatedBy}} | {{.Size}}'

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

expected="$(cat "$lab_dir/index.html")"
for port in 8080 9090; do
  args=(docker run --detach --read-only --cap-drop ALL
        --security-opt no-new-privileges --publish "127.0.0.1::$port" "$image")
  if [ "$port" = 9090 ]; then args+=(-f -p 9090 -h /site); fi
  id="$("${args[@]}")"
  container_ids="$container_ids $id"
  address="$(docker port "$id" "$port/tcp")"
  response=""
  for attempt in {1..30}; do
    if response="$(curl --connect-timeout 1 --max-time 2 --fail --silent "http://$address/")"; then break; fi
    sleep 1
  done
  test "$response" = "$expected"
  test "$(docker exec "$id" id -u)" = 10001
  echo "PASS: HTTP page and runtime UID on port $port"
done
