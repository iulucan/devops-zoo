# 05 · Namespaces, labels and scope

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Use namespace boundaries without assuming network isolation.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-05.1 · Can two namespaces contain a Deployment named hello?

<details>
<summary>Reveal explained answer</summary>

Yes: most workload names are scoped to a namespace. Their identities/UIDs differ. A namespaced name is not cluster-wide identity; pass -n explicitly when reading or mutating these objects.

</details>

### K01-05.2 · Does a namespace prevent Pods from talking across namespaces?

<details>
<summary>Reveal explained answer</summary>

No. Namespace scope alone is not network isolation. NetworkPolicy requires a supporting network implementation and policies selecting the intended traffic. A policy YAML existing in the API does not prove the network plugin enforces it.

</details>

### K01-05.3 · Which resources here are not namespaced?

<details>
<summary>Reveal explained answer</summary>

Nodes, namespaces themselves and PersistentVolumes are cluster-scoped. Pods, Services, ConfigMaps, Secrets and PersistentVolumeClaims are namespaced. Use kubectl api-resources --namespaced=true/false to discover actual resources.

</details>

### K01-05.4 · What is the difference between a label and an annotation?

<details>
<summary>Reveal explained answer</summary>

Labels support identifying/grouping objects and selectors. Annotations hold non-identifying metadata such as tool information. A Service selector does not select annotations. Avoid putting credentials in either.

</details>

### K01-05.5 · Why is deleting a namespace a broad operation?

<details>
<summary>Reveal explained answer</summary>

It removes the namespaced resources inside that namespace and can trigger storage reclaim behavior. Only delete a fresh namespace that this exercise successfully created. A familiar name such as dev is not ownership evidence.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k label deployment hello learning.devops/topic=namespaces --overwrite
k get deployment -l learning.devops/topic=namespaces
k get pods -l learning.devops/topic=namespaces
k label deployment hello learning.devops/topic-
```

<details>
<summary>Expected observation and cleanup</summary>

Predict why the Deployment appears but its Pods do not acquire the same label. This updates object metadata, not spec.template.metadata.labels. Remove the exercise label afterward as shown.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> A context’s default namespace is convenient, but explicit --context and -n make a pasted command’s target reviewable.

## Official references

- [Namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/)
- [Labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/)
- [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

[← Station 04](04-services.md) · [Hub](README.md) · [Station 06 →](06-configuration.md)
