# 07 · Volumes, PVCs and data lifetime

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Separate container restart, Pod replacement and storage reclaim.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-07.1 · Does emptyDir survive a container restart? A Pod deletion?

<details>
<summary>Reveal explained answer</summary>

An emptyDir belongs to a Pod lifetime. Its contents can survive an individual container restart in that Pod, but are removed when the Pod is removed from its node. A Deployment replacement is a new Pod, so emptyDir is not durable application storage.

</details>

### K01-07.2 · How do a PVC, PV and StorageClass relate?

<details>
<summary>Reveal explained answer</summary>

A namespaced PersistentVolumeClaim requests storage. A cluster-scoped PersistentVolume represents storage capacity. A StorageClass can describe provisioning behavior. Actual binding/provisioning depends on the cluster and provisioner; a PVC object alone is not a working volume.

</details>

### K01-07.3 · Why can a PVC remain Pending on a fresh cluster?

<details>
<summary>Reveal explained answer</summary>

There may be no suitable volume, default StorageClass, working provisioner or compatible capacity/access mode. With WaitForFirstConsumer, binding may intentionally wait for a scheduling decision. Read PVC events before changing storage fields.

</details>

### K01-07.4 · Is ReadWriteOnce equivalent to exactly one Pod?

<details>
<summary>Reveal explained answer</summary>

No. ReadWriteOnce describes read/write attachment by a single node; multiple Pods on that node can access such a volume depending on the driver. ReadWriteOncePod is the stricter single-Pod access mode with supported CSI drivers.

</details>

### K01-07.5 · Does deleting a PVC always preserve its disk?

<details>
<summary>Reveal explained answer</summary>

No. The bound PV’s reclaim policy, storage backend and protection/finalization behavior matter. Delete can lead to backend storage deletion; Retain requires explicit management. Namespace cleanup is not a data-retention strategy.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k explain pod.spec.volumes.emptyDir
k explain persistentvolumeclaim.spec.storageClassName
k get deployment hello -o jsonpath='{.spec.template.spec.volumes}{"\n"}'
```

<details>
<summary>Expected observation and cleanup</summary>

Confirm that the tested Go fixture declares no application data volume. Draw which data would survive a container restart versus Pod replacement for emptyDir and PVC-backed storage. This is a schema/inspection task; it does not provision or verify a disk.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Do not create a PVC just to make a diagram “look complete”. First identify the storage driver, binding mode, reclaim policy and the data’s required lifetime.

## Official references

- [Volumes](https://kubernetes.io/docs/concepts/storage/volumes/)
- [Persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)

[← Station 06](06-configuration.md) · [Hub](README.md) · [Station 08 →](08-health-and-resources.md)
