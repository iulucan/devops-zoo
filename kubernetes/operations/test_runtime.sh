#!/usr/bin/env bash
# Verify only disposable namespaces created in the explicitly selected kind cluster.
set -euo pipefail

context="${1:?Usage: bash test_runtime.sh kind-CONTEXT}"
case "$context" in
  kind-*) ;;
  *) echo "This disposable lab requires an explicit kind-* context." >&2; exit 2 ;;
esac
lab_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
prefix="k8s-lab-${GITHUB_RUN_ID:-local}-$$"
dev_namespace="$prefix-dev"
staging_namespace="$prefix-staging"
kube=(kubectl --context "$context")
created_namespaces=""

cleanup() {
  result=$?
  trap - EXIT
  for namespace in $created_namespaces; do
    if [ "$result" -ne 0 ]; then
      "${kube[@]}" -n "$namespace" get pods,deployments,services -o wide || true
      "${kube[@]}" -n "$namespace" get events --sort-by=.lastTimestamp || true
    fi
    if ! "${kube[@]}" delete namespace "$namespace" --wait=true --timeout=90s; then result=1; fi
  done
  if [ "$result" -eq 0 ]; then echo "PASS: disposable namespaces cleaned up"; fi
  exit "$result"
}
trap cleanup EXIT

"${kube[@]}" cluster-info >/dev/null
for namespace in "$dev_namespace" "$staging_namespace"; do
  "${kube[@]}" create namespace "$namespace"
  created_namespaces="$created_namespaces $namespace"
  "${kube[@]}" -n "$namespace" apply -f "$lab_dir/deployment.yaml" -f "$lab_dir/service.yaml"
  "${kube[@]}" -n "$namespace" rollout status deployment/hello --timeout=3m
  "${kube[@]}" -n "$namespace" run http-check --image=busybox:1.37.0 --restart=Never \
    --command -- wget -qO- http://hello:8080/healthz
  "${kube[@]}" -n "$namespace" wait --for=jsonpath='{.status.phase}'=Succeeded \
    pod/http-check --timeout=90s
  test "$("${kube[@]}" -n "$namespace" logs http-check)" = ok
done
dev_uid="$("${kube[@]}" -n "$dev_namespace" get deployment hello -o jsonpath='{.metadata.uid}')"
staging_uid="$("${kube[@]}" -n "$staging_namespace" get deployment hello -o jsonpath='{.metadata.uid}')"
test "$dev_uid" != "$staging_uid"
echo "PASS: identical resource names and HTTP Services work in two namespaces"

"${kube[@]}" -n "$dev_namespace" scale deployment/hello --replicas=3
"${kube[@]}" -n "$dev_namespace" rollout status deployment/hello --timeout=3m
"${kube[@]}" -n "$dev_namespace" get deployment hello -o json | python3 -c \
  'import json,sys; d=json.load(sys.stdin); assert d["status"]["readyReplicas"]==3'
"${kube[@]}" -n "$staging_namespace" get deployment hello -o json | python3 -c \
  'import json,sys; d=json.load(sys.stdin); assert d["spec"]["replicas"]==2; assert d["status"]["readyReplicas"]==2'
echo "PASS: scaling dev to three leaves staging at two ready replicas"

pod="$("${kube[@]}" -n "$dev_namespace" get pods -l app.kubernetes.io/name=devops-hello \
  -o jsonpath='{.items[0].metadata.name}')"
old_uid="$("${kube[@]}" -n "$dev_namespace" get pod "$pod" -o jsonpath='{.metadata.uid}')"
"${kube[@]}" -n "$dev_namespace" delete pod "$pod" --wait=true
recovered=false
for attempt in {1..60}; do
  if "${kube[@]}" -n "$dev_namespace" get pods -l app.kubernetes.io/name=devops-hello -o json | \
    python3 -c '
import json,sys
pods=json.load(sys.stdin)["items"]
assert len(pods)==3
for pod in pods:
    assert pod["metadata"]["uid"] != sys.argv[1]
    assert not pod["metadata"].get("deletionTimestamp")
    assert any(c["type"]=="Ready" and c["status"]=="True" for c in pod["status"].get("conditions", []))
' "$old_uid" 2>/dev/null; then
    recovered=true
    break
  fi
  sleep 2
done
test "$recovered" = true
test "$("${kube[@]}" -n "$staging_namespace" get deployment hello -o jsonpath='{.metadata.uid}')" = "$staging_uid"
echo "PASS: deleted Pod UID replaced and three ready replicas restored"
