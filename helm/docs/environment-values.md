# Environment values and precedence

## Learning goal

Deploy one chart with different replica counts, resource budgets, and Service
ports. Keep templates shared; put only environment differences in override files.

| Profile | Replicas | Service port | CPU request / limit | Memory request / limit |
|---|---|---|---|---|
| dev | 1 | 8080 | 50m / 250m | 64Mi / 128Mi |
| staging | 2 | 80 | 100m / 500m | 64Mi / 128Mi |
| prod | 3 | 80 | 200m / 1 | 128Mi / 256Mi |

These are learning budgets, not measured production recommendations. All three
profiles select `nginxdemos/hello:0.4`; tags can be moved by their publisher.
An immutable digest and workload measurements are appropriate follow-up topics.

## Render and compare

Run from the repository root:

```bash
helm lint helm/hello-chart --strict \
  -f helm/environments/dev.yaml
helm template hello helm/hello-chart \
  -f helm/environments/dev.yaml
```

Find the Deployment replicas, container resources, and Service port in the output.
The container still listens on port 80 when the development Service exposes 8080.

Helm starts with the chart defaults and merges `-f` files from left to right.
The last file wins for conflicting keys. `--set` overrides file values. Maps
merge recursively; lists are replaced as complete values. See the official
[values files guide](https://helm.sh/docs/chart_template_guide/values_files/).

```bash
# prod wins over dev; the final command-line override selects four replicas.
helm template hello helm/hello-chart \
  -f helm/environments/dev.yaml \
  -f helm/environments/prod.yaml \
  --set replicaCount=4
```

Use one profile per deployment in the normal workflow. The multi-file command
above is a precedence exercise.

## Deploy when a local cluster is available

Replace `YOUR_LOCAL_CONTEXT` with the intended local context:

```bash
helm upgrade --install hello helm/hello-chart \
  --kube-context YOUR_LOCAL_CONTEXT \
  --namespace helm-dev --create-namespace \
  -f helm/environments/dev.yaml \
  --wait --timeout 3m
```

Use `helm-staging` or `helm-prod` namespaces with the corresponding file for
isolated experiments. This lab does not configure external ingress, TLS, or
production security. See the official [upgrade command](https://helm.sh/docs/helm/helm_upgrade/).

## Checks and troubleshooting

```bash
python3 -m pip install -r helm/requirements-test.txt
python3 -m unittest discover -s helm/tests -p 'test_*.py'
```

The profile tests parse rendered YAML and assert resource budgets, image,
selectors, named ports, file ordering, and command-line precedence. Port and
replica schema checks cover invalid inputs. No cluster is needed for these tests.

If replicas or resources are unexpected, check the order of `-f` arguments and
look for a later `--set`. If Pods remain Pending after deployment, inspect
`kubectl describe pod` for scheduling events and compare requests with available
node capacity. Keep resource measurements separate from successful rendering.
