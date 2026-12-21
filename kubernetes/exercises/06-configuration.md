# 06 · ConfigMaps, Secrets and environment

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Know how configuration reaches a running process.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-06.1 · Should a ConfigMap contain a registry password?

<details>
<summary>Reveal explained answer</summary>

No. ConfigMaps are for non-confidential configuration. Secret is the intended API object for sensitive values, but it still needs appropriate access controls and encryption-at-rest configuration. Do not commit actual secrets to this workbook.

</details>

### K01-06.2 · Does base64 encoding encrypt Secret data?

<details>
<summary>Reveal explained answer</summary>

No. It is a reversible representation. Secret access through the API is powerful, and cluster administrators must consider storage encryption and RBAC. A decoded example is not safe just because its YAML field was named data.

</details>

### K01-06.3 · Does changing a ConfigMap update environment variables in an existing container?

<details>
<summary>Reveal explained answer</summary>

No. Environment variables are set when the container starts. A workload rollout/restart is normally needed to pick up changed environment-based configuration. A Deployment does not automatically roll just because a referenced ConfigMap changed.

</details>

### K01-06.4 · How do mounted ConfigMap files differ?

<details>
<summary>Reveal explained answer</summary>

Projected volume updates are eventually propagated under normal mounting behavior. The application must reread/reload values; subPath mounts do not receive those updates. Immutable ConfigMaps have different lifecycle choices. File propagation and application reconfiguration are separate events.

</details>

### K01-06.5 · Does setting an arbitrary environment variable change application behavior?

<details>
<summary>Reveal explained answer</summary>

Only if the application reads it. The Go operations fixture reads PORT; it does not consume a custom GREETING variable. Changing PORT also requires coordinated Service, declared ports and probes, so this exercise leaves the tested fixture unchanged.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k create configmap practice-settings --from-literal=mode=training
k get configmap practice-settings -o jsonpath='{.data.mode}{"\n"}'
k delete configmap practice-settings
```

<details>
<summary>Expected observation and cleanup</summary>

Observe the nonsecret value training, then remove only this ConfigMap. Do not infer that creating the object injected it into hello; no volume or env reference was added.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Choose an explicit rollout strategy for environment changes; a ConfigMap update alone is not a Deployment rollout trigger.

## Official references

- [Configmap](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Secret](https://kubernetes.io/docs/concepts/configuration/secret/)

[← Station 05](05-namespaces.md) · [Hub](README.md) · [Station 07 →](07-storage.md)
