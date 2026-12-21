# ConfigMaps, Secret references, and rollout checksums

## Learning goal

Practice `if`, `include`, `toYaml`, and `nindent` by adding an optional
ConfigMap to the chart. Keep sensitive values outside Helm values files.

```yaml
# Non-sensitive override file
config:
  LAB_STAGE: "dev"
  LOG_LEVEL: "info"
existingSecret: "lab-secret"
```

Render it with `helm template hello helm/hello-chart -f YOUR_FILE`.
The result contains a ConfigMap and two `envFrom` references. The Secret is
managed separately and must exist in the release namespace. No Secret manifest
is generated. The demo image ignores these lab variables; they demonstrate
injection rather than changing the NGINX application configuration.

Configuration values must be strings. Quote numeric and boolean-like strings.
Keys use the chart's portable environment-variable naming convention. An empty
configuration map and empty Secret name preserve the chart's previous behavior.

The Deployment uses a `checksum/config` Pod annotation. Helm hashes the rendered
ConfigMap; a data change changes the Pod template and triggers a rollout. Other
Pod annotations are preserved, but the chart owns `checksum/config` when config
is enabled. See [Helm's rollout example](https://helm.sh/docs/howto/charts_tips_and_tricks/).

## Disposable local experiment

Use a dedicated lab namespace and the intended local context. Create only a
dummy Secret for this experiment:

```bash
kubectl --context YOUR_LOCAL_CONTEXT create namespace helm-config-lab
kubectl --context YOUR_LOCAL_CONTEXT -n helm-config-lab create secret generic lab-secret \
  --from-literal=LAB_TOKEN=not-a-real-credential

helm upgrade --install hello helm/hello-chart \
  --kube-context YOUR_LOCAL_CONTEXT -n helm-config-lab \
  -f helm/environments/dev.yaml \
  --set-string config.LAB_STAGE=dev --set existingSecret=lab-secret \
  --wait --timeout 3m

kubectl --context YOUR_LOCAL_CONTEXT -n helm-config-lab exec deployment/hello-hello-chart \
  -- printenv LAB_STAGE
```

Change `config.LAB_STAGE` to `staging`, repeat the Helm command, and verify the
new Pod's value. Use `kubectl rollout status` to observe completion. Clean up
with `helm uninstall hello` in that namespace/context, then delete only the lab
namespace you created.

## Failure cases and limitations

- A missing Secret causes container setup to fail. Inspect Pod events; rendering
  cannot establish that a referenced Secret exists.
- Secret values injected as environment variables require a restart to refresh.
  The chart hashes its ConfigMap only; external Secret changes do not alter it.
- The Secret source follows the ConfigMap source, so its keys win on collisions.
  Prefer distinct names to keep ownership clear.
- Base64 is encoding, not encryption. Keep real secrets out of Git, shell history,
  and CI logs. Use your secret-management workflow for real credentials.

See the official [ConfigMap](https://kubernetes.io/docs/concepts/configuration/configmap/)
and [Secret](https://kubernetes.io/docs/concepts/configuration/secret/) guides.

## Validate

```bash
python3 -m unittest discover -s helm/tests -p 'test_*.py'
```

Tests cover defaults, string preservation, independent and combined references,
checksum changes, annotation preservation, and schema failures. Runtime checks
belong to the release lifecycle lab.
