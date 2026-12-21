# 06 · Writable layers, volumes and mounts

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Predict which bytes survive each lifecycle operation.
>
> **Round:** D00-06.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-06.1 · Choose a home for the file

Match temporary container state, retained application data and a specific existing host fixture to a storage mechanism.

<details>
<summary>Reveal answer and reasoning</summary>

Use the writable layer for container-scoped state, a named volume for retained Docker-managed data, and a bind mount for an explicitly selected daemon-host path. Choose tmpfs for suitable temporary memory-backed writes.

</details>

### D00-06.2 · Container removed, data retained?

A container with a named volume is removed. Must the named volume’s data disappear too?

<details>
<summary>Reveal answer and reasoning</summary>

No. A named volume has its own lifecycle. Another container can mount it later. Deliberately removing that volume deletes its data; merely declaring persistence is not a backup.

</details>

### D00-06.3 · Why is the empty volume already populated?

The lab image contains `/data/message.txt`. Why can a newly created empty volume show that file on its first mount?

<details>
<summary>Reveal answer and reasoning</summary>

Docker normally copies existing image content at the mount location into an empty volume. The lab seeds a file and its ownership this way. A nonempty mount can hide image content; do not assume every mount will merge old and new files.

</details>

### D00-06.4 · Readonly root, writable data?

Can a container use `--read-only` while still writing to its mounted `/data` volume?

<details>
<summary>Reveal answer and reasoning</summary>

Yes. A read-only root filesystem and writable mounts are different controls. The application still needs appropriate UID/GID permissions on that mount. A readonly bind mount is another independent choice.

</details>

### D00-06.5 · The bind source is missing

Why is an explicit `--mount type=bind` useful when a required host fixture does not exist?

<details>
<summary>Reveal answer and reasoning</summary>

It can surface the missing source instead of silently creating an unexpected directory as some -v usage does. Investigate the intended source on the daemon host; do not create arbitrary paths just to hide a configuration error.

</details>

## Mini challenge

Write with one container and read with another, sharing only the owned volume:

```bash
: "${DOCKER_PRACTICE_ID:?Complete shared setup}"
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker volume create "$DOCKER_PRACTICE_ID-data"
docker run --rm --read-only   --mount "type=volume,src=$DOCKER_PRACTICE_ID-data,dst=/data"   "$DOCKER_PRACTICE_IMAGE" python -c   "from pathlib import Path; Path('/data/message.txt').write_text('retained note\n')"
docker run --rm --read-only   --mount "type=volume,src=$DOCKER_PRACTICE_ID-data,dst=/data"   "$DOCKER_PRACTICE_IMAGE" python -c   "from pathlib import Path; print(Path('/data/message.txt').read_text(), end='')"
docker volume rm "$DOCKER_PRACTICE_ID-data"
```

<details>
<summary>Compare your observation and cleanup</summary>

Expect `retained note` from the second container even though the first has been removed. The final volume removal intentionally disposes of this exercise’s data. Never substitute a real application volume in that cleanup command.

</details>

> [!TIP]
> Inspect `.Mounts` before reasoning about persistence. “It survived a restart” is weaker evidence than “it survived replacement of the container.”

## Read further

- [Volume lifecycle/copy behavior](https://docs.docker.com/engine/storage/volumes/)
- [Bind source and permissions](https://docs.docker.com/engine/storage/bind-mounts/)
- [Storage comparison](../concepts/networking-and-storage.md)

---

[← 05](05-networking.md) · [Practice studio](README.md) · [07 →](07-compose.md)
