# 08 · Registries, tags and distribution

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Separate local identity operations from a remote publication.
>
> **Round:** D00-08.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-08.1 · Did the build upload anything?

You built an image and ran `docker tag`. Has it appeared on Docker Hub?

<details>
<summary>Reveal answer and reasoning</summary>

No. These are local operations against the selected Engine’s image references. A remote push is a separate publication action requiring an intended destination and appropriate authorization.

</details>

### D00-08.2 · Registry versus repository

In `registry.example.invalid/team/app:1.2`, identify the registry host, repository path and tag.

<details>
<summary>Reveal answer and reasoning</summary>

The registry host is registry.example.invalid, the repository path is team/app, and the tag is 1.2. This is an illustrative invalid-domain address, not a command destination for this workbook.

</details>

### D00-08.3 · A trusted badge

Does an Official Image badge or matching digest prove that an image has no vulnerabilities?

<details>
<summary>Reveal answer and reasoning</summary>

No. Publisher signals and content identity answer different questions from vulnerability review, supported versions and runtime safety. A matching digest establishes which content is selected, not universal trust.

</details>

### D00-08.4 · A claimed namespace

Does ownership of the GitHub account iulucan prove ownership of a Docker Hub namespace with the same spelling?

<details>
<summary>Reveal answer and reasoning</summary>

No. Ownership and authorization must be established separately for the registry service. These exercises need no registry login or push and do not assume a Hub namespace belongs to this GitHub account.

</details>

### D00-08.5 · Pull failed: one fix for all?

Should an authentication error, rate limit and nonexistent tag all be fixed by rebuilding locally?

<details>
<summary>Reveal answer and reasoning</summary>

No. Inspect the actual registry/CLI error and reference first. Access, usage limits and a missing version require different actions. Check current service documentation rather than memorizing quotas.

</details>

## Mini challenge

Create and compare a second local tag. This does not contact a publication destination:

```bash
: "${DOCKER_PRACTICE_ID:?Complete shared setup}"
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker tag "$DOCKER_PRACTICE_IMAGE" "$DOCKER_PRACTICE_ID:candidate"
docker image inspect "$DOCKER_PRACTICE_IMAGE" --format '{{.Id}}'
docker image inspect "$DOCKER_PRACTICE_ID:candidate" --format '{{.Id}}'
docker image rm "$DOCKER_PRACTICE_ID:candidate"
```

<details>
<summary>Compare your observation and cleanup</summary>

The two local tags should resolve to the same local image ID at this point. Removing the candidate tag should leave the shared practice tag available. This does not establish a remote manifest/index digest or publisher identity.

</details>

> [!TIP]
> Use exact references in notes: local image ID, platform manifest digest and multi-platform index digest are different objects.

## Read further

- [Registry notes and publication boundary](../concepts/registries-and-hub.md)
- [Local tagging](https://docs.docker.com/reference/cli/docker/image/tag/)
- [Current Hub usage policy](https://docs.docker.com/docker-hub/usage/)

---

[← 07](07-compose.md) · [Practice studio](README.md) · [09 →](09-security.md)
