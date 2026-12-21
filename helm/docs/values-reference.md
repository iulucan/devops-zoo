# hello-chart values reference

Use `helm show values helm/hello-chart` to inspect defaults.
This reference maps each top-level input to the templates that consume it.
The chart has no Ingress, autoscaler, persistent storage, or ServiceAccount
resource; setting unrelated keys does not create those integrations.

## Application and configuration

| Value | Default | Consumer and behavior |
|---|---|---|
| `replicaCount` | `1` | Deployment replica count; required non-negative integer |
| `containerPort` | `80` | Deployment named `http` port; required integer 1–65535; does not reconfigure the application listener |
| `image` | repository `nginxdemos/hello`, pull policy `IfNotPresent`, empty tag | Deployment image and pull policy; empty `image.tag` falls back to `Chart.appVersion` |
| `imagePullSecrets` | `[]` | Optional Pod image-pull Secret references; these Secrets must already exist |
| `config` | `{}` | Optional ConfigMap data and container environment variables; portable environment names and string values |
| `existingSecret` | empty string | Optional container `envFrom.secretRef`; existing Secret in the release namespace; no Secret is created |
| `service` | type `ClusterIP`, port `80` | Service type and exposed port; `service.port` is required and limited to 1–65535; target is the named container port |

`Chart.appVersion` is currently `latest`. The environment profiles explicitly
select image tag `0.4`. The generated application-version label comes from
chart metadata, so it does not change with `image.tag`. Inspect the Deployment
image when checking the selected application version. Chart `version` describes
the chart package and is independent of the image tag.

## Names, metadata, and Pod behavior

| Value | Default | Consumer and behavior |
|---|---|---|
| `nameOverride` | empty string | `_helpers.tpl` short name and selector label; default is the chart name |
| `fullnameOverride` | empty string | `_helpers.tpl` complete resource name; default combines release/chart names as needed |
| `podAnnotations` | `{}` | Pod-template annotations; the chart owns `checksum/config` when managed config is enabled |
| `podLabels` | `{}` | Extra Pod labels; preserve the chart's selector labels |
| `podSecurityContext` | `{}` | Optional Pod-level security context |
| `securityContext` | `{}` | Optional container-level security context |
| `resources` | `{}` | Optional container requests and limits; profiles provide illustrative budgets |
| `livenessProbe` | HTTP GET `/` on named port `http` | Container liveness check; set to `null` in an override to omit the probe |
| `readinessProbe` | HTTP GET `/` on named port `http` | Container readiness check; set to `null` in an override to omit the probe |
| `volumes` | `[]` | Additional Pod volumes |
| `volumeMounts` | `[]` | Additional container mounts; names must match declared volumes |
| `nodeSelector` | `{}` | Pod node label constraints |
| `tolerations` | `[]` | Pod tolerations; these permit scheduling but do not force a node selection |
| `affinity` | `{}` | Pod affinity/anti-affinity rules |

The Deployment template consumes the Pod/container settings. The Service and
ConfigMap templates share helper-generated names and labels. The HTTP test hook
uses the Service name and `service.port`.

Changing names or selector-related values on an existing release may require a
migration because Kubernetes Deployment selectors are immutable. Choose stable
names before deploying. Use the [named templates guide](https://helm.sh/docs/chart_template_guide/named_templates/)
to trace `include` calls through `_helpers.tpl`.

## Compare development and staging

| Setting | Development | Staging |
|---|---|---|
| Replicas | 1 | 2 |
| Service port | 8080 | 80 |
| Container port | 80 inherited | 80 inherited |
| CPU request / limit | 50m / 250m | 100m / 500m |
| Memory request / limit | 64Mi / 128Mi | 64Mi / 128Mi |
| Image tag | 0.4 | 0.4 |

Both profiles inherit shared templates and the same default probes. See the
[environment lab](environment-values.md) for all three profiles, override
precedence, commands, and parsed-manifest assertions. The
[configuration lab](configuration-and-secrets.md) explains conditional resources,
checksum rollouts, and Secret refresh limitations.

Schema validation covers replicas, the two ports, configuration values, and the
existing Secret name. It is not a complete Kubernetes schema for every input.
Use lint/render checks, kubeconform, and runtime checks together. Arbitrary Pod
security settings may be incompatible with the selected image; test them rather
than assuming they work because YAML rendered.

Official references: [values files](https://helm.sh/docs/chart_template_guide/values_files/)
and [chart metadata and schemas](https://helm.sh/docs/topics/charts/).
