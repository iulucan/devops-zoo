# 03 · Images, identity and cache

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Distinguish a tag, digest, build input and cache decision.
>
> **Round:** D00-03.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-03.1 · Tag or content identity?

Does the name `app:latest` guarantee the newest or safest application?

<details>
<summary>Reveal answer and reasoning</summary>

No. A tag is a movable name. Its spelling does not establish freshness, security or immutable content. Record the appropriate digest and platform when exact image selection matters.

</details>

### D00-03.2 · Three different identifiers

Are a registry multi-platform index digest and the local `docker image inspect` image ID interchangeable?

<details>
<summary>Reveal answer and reasoning</summary>

No. An index can identify a collection of platform manifests; the local image ID identifies the selected image configuration. Describe which object an identifier represents instead of comparing unrelated digest fields as though they must match.

</details>

### D00-03.3 · Pull versus no-cache

Does `--no-cache` automatically select a newer base? Does `--pull` advance a digest-pinned FROM to another digest?

<details>
<summary>Reveal answer and reasoning</summary>

No. The flags address different decisions: rebuild cached steps versus checking/pulling the referenced base. A fixed digest continues to select that digest. Updating a pin is a separate reviewed source change.

</details>

### D00-03.4 · Where is the context?

In `docker build -t NAME docker/labs/web`, what does the final argument select?

<details>
<summary>Reveal answer and reasoning</summary>

It selects the build context. COPY sources are resolved from that context, filtered by its ignore rules, not from arbitrary files elsewhere on the laptop. The Dockerfile location and context are related but distinct build inputs.

</details>

### D00-03.5 · Which change affects COPY?

This fixture copies only `app.py`. Which deserves investigation: editing that file, or editing a README outside the build context?

<details>
<summary>Reveal answer and reasoning</summary>

Editing a relevant copied input can invalidate its COPY cache and dependent steps. A README outside this context is not an input. Do not infer a rebuild merely from a timestamp change or assume every unused context file affects a specific COPY.

</details>

## Mini challenge

Inspect the candidate built in shared setup; these commands do not publish it:

```bash
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker image inspect "$DOCKER_PRACTICE_IMAGE" --format '{{.Id}}'
docker image inspect "$DOCKER_PRACTICE_IMAGE" --format '{{json .Config.Cmd}}'
docker image history "$DOCKER_PRACTICE_IMAGE"
```

<details>
<summary>Compare your observation and cleanup</summary>

The CMD should describe Python running app.py. Image IDs, layer sizes and history formatting depend on the environment; do not memorize sample hashes. Explain why image metadata/history is different from runtime state or a registry index.

</details>

> [!TIP]
> Repeatability and freshness are separate: a pinned input can be repeatable and still need a security update. Cache hits are not test results.

## Read further

- [Image/build notes](../concepts/images-and-builds.md)
- [Cache invalidation](https://docs.docker.com/build/cache/invalidation/)
- [Image references](https://docs.docker.com/reference/cli/docker/image/pull/)

---

[← 02](02-lifecycle.md) · [Practice studio](README.md) · [04 →](04-dockerfiles.md)
