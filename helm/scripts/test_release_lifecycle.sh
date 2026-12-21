#!/usr/bin/env bash
# Disposable kind lab. Run from any directory with an explicit context.
set -euo pipefail

context="${1:?Usage: bash test_release_lifecycle.sh kind-CONTEXT}"
case "$context" in
  kind-*) ;;
  *) echo "This disposable lab requires an explicit kind-* context." >&2; exit 2 ;;
esac

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
namespace="helm-lab-${GITHUB_RUN_ID:-local}-$$"
release="hello-lab"
deployment="hello-lab-hello-chart"
kube=(kubectl --context "$context" --namespace "$namespace")
export HELM_KUBECONTEXT="$context"
export HELM_NAMESPACE="$namespace"

kubectl --context "$context" cluster-info >/dev/null
kubectl --context "$context" create namespace "$namespace"

cleanup() {
  result=$?
  trap - EXIT
  if [ "$result" -ne 0 ]; then
    "${kube[@]}" get pods,services,deployments -o wide || true
    "${kube[@]}" get events --sort-by=.lastTimestamp || true
    helm history "$release" || true
  fi
  helm uninstall "$release" --wait --timeout 60s >/dev/null 2>&1 || true
  kubectl --context "$context" delete namespace "$namespace" --wait=false
  exit "$result"
}
trap cleanup EXIT

"${kube[@]}" create secret generic lab-secret --from-literal=LAB_TOKEN=lab-only-token
helm upgrade --install "$release" "$project_dir/hello-chart" \
  -f "$project_dir/environments/dev.yaml" \
  --set-string config.LAB_STAGE=initial --set existingSecret=lab-secret \
  --wait --timeout 3m
"${kube[@]}" rollout status "deployment/$deployment" --timeout=3m
test "$("${kube[@]}" exec "deployment/$deployment" -- printenv LAB_STAGE)" = initial
test "$("${kube[@]}" exec "deployment/$deployment" -- printenv LAB_TOKEN)" = lab-only-token
helm test "$release" --logs --timeout 2m
initial_checksum="$("${kube[@]}" get deployment "$deployment" -o json | python3 -c \
  'import json,sys; print(json.load(sys.stdin)["spec"]["template"]["metadata"]["annotations"]["checksum/config"])')"
echo "PASS: install, HTTP Service check, ConfigMap and Secret injection"

helm upgrade "$release" "$project_dir/hello-chart" \
  -f "$project_dir/environments/dev.yaml" \
  --set replicaCount=2 --set-string config.LAB_STAGE=upgraded \
  --set existingSecret=lab-secret --wait --timeout 3m
"${kube[@]}" rollout status "deployment/$deployment" --timeout=3m
"${kube[@]}" get deployment "$deployment" -o json | python3 -c \
  'import json,sys; d=json.load(sys.stdin); assert d["status"]["readyReplicas"] == 2'
test "$("${kube[@]}" exec "deployment/$deployment" -- printenv LAB_STAGE)" = upgraded
upgraded_checksum="$("${kube[@]}" get deployment "$deployment" -o json | python3 -c \
  'import json,sys; print(json.load(sys.stdin)["spec"]["template"]["metadata"]["annotations"]["checksum/config"])')"
test "$initial_checksum" != "$upgraded_checksum"
helm test "$release" --logs --timeout 2m
echo "PASS: upgrade, two ready replicas, changed configuration checksum"

helm rollback "$release" 1 --wait --timeout 3m
"${kube[@]}" rollout status "deployment/$deployment" --timeout=3m
"${kube[@]}" get deployment "$deployment" -o json | python3 -c \
  'import json,sys; d=json.load(sys.stdin); assert d["spec"]["replicas"] == 1; assert d["status"]["readyReplicas"] == 1'
test "$("${kube[@]}" exec "deployment/$deployment" -- printenv LAB_STAGE)" = initial
restored_checksum="$("${kube[@]}" get deployment "$deployment" -o json | python3 -c \
  'import json,sys; print(json.load(sys.stdin)["spec"]["template"]["metadata"]["annotations"]["checksum/config"])')"
test "$initial_checksum" = "$restored_checksum"
helm test "$release" --logs --timeout 2m
helm history "$release" -o json | python3 -c \
  'import json,sys; h=json.load(sys.stdin); assert len(h)==3; assert int(h[-1]["revision"])==3; assert h[-1]["status"]=="deployed"; print("PASS: revisions 1, 2, 3; rollback restores original configuration")'

helm uninstall "$release" --wait --timeout 60s
"${kube[@]}" get deployments -l "app.kubernetes.io/instance=$release" -o json | python3 -c \
  'import json,sys; assert not json.load(sys.stdin)["items"]'
echo "PASS: uninstall removed the Deployment; namespace cleanup follows"
