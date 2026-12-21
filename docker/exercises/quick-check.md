# Quick round · ten scenarios

[Practice studio](README.md) · [Progress sheet](progress-template.md)

A short **question-only** route: no Docker Engine is required. Answer all ten
before opening the explanations. These are additional recall prompts, separate
from the 50-question core score. Mark the two weakest stations for revision.

## Q01 · Client installed, server unreachable

What would you check before changing application code?

<details>
<summary>Reveal the explanation and next station</summary>

The selected endpoint/context and Engine availability. A client version is not server connectivity or evidence that an image is broken.

[Practice station 01](01-architecture.md)

</details>

## Q02 · Stop and start one container

Should its writable-layer file still exist?

<details>
<summary>Reveal the explanation and next station</summary>

Yes for the same retained container. Removing and creating a different container changes the writable-layer lifetime.

[Practice station 02](02-lifecycle.md)

</details>

## Q03 · Pull a fixed base digest

Does this automatically pick a newly patched digest?

<details>
<summary>Reveal the explanation and next station</summary>

No. The pin still selects the same content. Updating the source pin and testing the resulting candidate are separate work.

[Practice station 03](03-images-and-cache.md)

</details>

## Q04 · A RUN instruction prints text

Must that build-time message print on every docker start?

<details>
<summary>Reveal the explanation and next station</summary>

No. RUN is a build step; the runtime process comes from the container command/entrypoint configuration.

[Practice station 04](04-dockerfiles.md)

</details>

## Q05 · A peer calls localhost

Which machine/container does that address describe?

<details>
<summary>Reveal the explanation and next station</summary>

The caller’s own network namespace. Use the web alias and container port on the shared exercise network.

[Practice station 05](05-networking.md)

</details>

## Q06 · Replace a volume-backed container

What must you retain to observe the same data?

<details>
<summary>Reveal the explanation and next station</summary>

The named volume and its mount destination/permissions. A new container can read the retained bytes; a volume is still not a backup.

[Practice station 06](06-storage.md)

</details>

## Q07 · A dependency is running

Is that the same as application readiness?

<details>
<summary>Reveal the explanation and next station</summary>

No. The lab explicitly gates the probe on service_healthy, based on its healthcheck. Test the actual HTTP path too.

[Practice station 07](07-compose.md)

</details>

## Q08 · Create a new local image tag

Has an image now been published to Hub?

<details>
<summary>Reveal the explanation and next station</summary>

No. Tagging is local identity management; remote publication is a distinct authorized operation.

[Practice station 08](08-registries.md)

</details>

## Q09 · A non-root application user

Can it safely be handed the host Docker socket?

<details>
<summary>Reveal the explanation and next station</summary>

UID alone does not make the Engine API harmless. The socket grants a separate and potentially powerful control channel.

[Practice station 09](09-security.md)

</details>

## Q10 · Internal health is healthy

Where would you look when the host URL still fails?

<details>
<summary>Reveal the explanation and next station</summary>

Inspect host binding, allocated port, container-side destination and requested URL. A healthcheck can pass independently of publication.

[Practice station 10](10-troubleshooting.md)

</details>

---

Next: [one full station](README.md#station-map) or the [capstone](capstone.md).
