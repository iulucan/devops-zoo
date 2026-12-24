# Hello Helm chart

This chart deploys `nginxdemos/hello` with a Deployment and a Service.
Run the following commands from the repository root.

## Labs

- [Values reference](docs/values-reference.md): defaults, consuming templates,
  naming, schema coverage, and development/staging comparison.
- [Environment values and precedence](docs/environment-values.md): development,
  staging, and production-like profiles with parsed-manifest regression checks.
- [Configuration and Secrets](docs/configuration-and-secrets.md): conditional
  ConfigMaps, existing Secret references, and checksum-driven rollouts.
- [Release lifecycle](docs/release-lifecycle.md): install, HTTP test, upgrade,
  rollback, and uninstall in a disposable kind cluster with CI evidence.
- [Basic questions and answers](exercises/README.md): twenty unscored concept
  questions with explained answers.

## Application and Service ports

`containerPort` describes the application's listening port (default: `80`).
`service.port` controls the port exposed by the Service (default: `80`).
The Service forwards traffic to the container's named `http` port, so these
values can differ.

For example, expose Service port `8080` while the application listens on `80`:

```bash
helm upgrade --install hello helm/hello-chart \
  --namespace helm-demo --create-namespace \
  --set service.port=8080

kubectl --namespace helm-demo port-forward service/hello-hello-chart 8080:8080
```

Then open `http://localhost:8080`.

Only override `containerPort` when the selected image actually listens on a
different port. Declaring a container port does not configure the application's
listener. The readiness and liveness probes use the same named `http` port.

When upgrading from chart `0.1.0`, deployments using a custom listening port
must set `containerPort` explicitly; it no longer inherits `service.port`.

## Validate locally

```bash
helm lint helm/hello-chart --strict
helm template hello helm/hello-chart --set service.port=8080
```

In the rendered manifests, check that the Service has `port: 8080` and
`targetPort: http`, while the Deployment has `containerPort: 80`.
Local rendering does not verify application startup or cluster connectivity.

The chart's `values.schema.json` requires `containerPort` and `service.port`
to be integers between `1` and `65535`. Helm rejects invalid values during
linting and rendering, before they reach a cluster. Other values remain
configurable; the schema also validates replica counts and configuration inputs.

For example, this command should fail schema validation:

```bash
helm template hello helm/hello-chart --set service.port=70000
```

Run the port validation regression checks (Python 3 and Helm required):

```bash
python3 helm/tests/test_port_values.py
```

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [hello-chart/](hello-chart) | Chart metadata, schema, values and resource templates |
| [environments/](environments) | Development/staging/production-like override profiles |
| [docs/](docs) | Values, configuration and release lifecycle guides |
| [exercises/README.md](exercises/README.md) | Twenty unscored basic questions with explained answers |
| [tests/](tests) | Parsed render/schema regression tests |
| [scripts/](scripts) | Disposable Helm install/upgrade/rollback runner |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
