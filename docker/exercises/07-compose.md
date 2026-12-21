# 07 · Compose services and readiness

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Read the existing service graph without confusing startup and recovery.
>
> **Round:** D00-07.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-07.1 · Read a dependency

In [compose.yaml](../labs/compose.yaml), the probe depends on web with `condition: service_healthy`. What does this gate?

<details>
<summary>Reveal answer and reasoning</summary>

It gates dependent startup on the web service’s healthcheck. A simple dependency without a readiness condition does not establish application readiness. This condition is not a complete continuous recovery policy.

</details>

### D00-07.2 · Which port does the peer use?

The host gets a dynamically published port. Should the Compose probe replace `http://web:8000` with that host port?

<details>
<summary>Reveal answer and reasoning</summary>

No. The probe uses service-name DNS and the container-side port on the shared Compose network. The host browser uses the separately published address.

</details>

### D00-07.3 · Stop versus down

How do `stop`, `down` and `down --volumes` differ for this lab?

<details>
<summary>Reveal answer and reasoning</summary>

Stop retains the stopped containers. Down removes the Compose project’s containers/network and normally retains its named volume. Adding --volumes intentionally removes that project’s declared named data volume too.

</details>

### D00-07.4 · A gated tool service

Why does the command include `--profile tools run --rm probe`?

<details>
<summary>Reveal answer and reasoning</summary>

The tools profile selects the optional probe service. Run starts a one-off service command; --rm removes that one-off container after it exits. Keep the same project name and Compose file so its dependency/network identity matches the web service.

</details>

### D00-07.5 · Validate or start?

Does `docker compose config --quiet` prove that web serves HTTP?

<details>
<summary>Reveal answer and reasoning</summary>

No. It checks/resolves Compose configuration. Build, process startup, readiness, HTTP, persistence and cleanup need their own observations. The existing runtime verifier supplies bounded checks for this fixture.

</details>

## Mini challenge

Use an isolated Compose project and the existing source tree; commands run from repository root:

```bash
: "${DOCKER_PRACTICE_ID:?Complete shared setup}"
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
LAB_IMAGE="$DOCKER_PRACTICE_IMAGE" docker compose -p "$DOCKER_PRACTICE_ID" -f docker/labs/compose.yaml config --quiet
LAB_IMAGE="$DOCKER_PRACTICE_IMAGE" docker compose -p "$DOCKER_PRACTICE_ID" -f docker/labs/compose.yaml up -d --build --wait
LAB_IMAGE="$DOCKER_PRACTICE_IMAGE" docker compose -p "$DOCKER_PRACTICE_ID" -f docker/labs/compose.yaml --profile tools run --rm probe
LAB_IMAGE="$DOCKER_PRACTICE_IMAGE" docker compose -p "$DOCKER_PRACTICE_ID" -f docker/labs/compose.yaml down --volumes --remove-orphans
```

<details>
<summary>Compare your observation and cleanup</summary>

Expect the probe to report Compose DNS and HTTP success. The final command removes only the named practice project, including its disposable lab-data volume. This manual project is separate from the verifier’s randomly named projects.

</details>

> [!TIP]
> Use the same -p and -f values throughout. Inspect the actual application response as well as Compose’s exit status.

## Read further

- [Complete manual/automatic lab](../labs/README.md)
- [Readiness conditions](https://docs.docker.com/compose/how-tos/startup-order/)
- [Down and volume removal](https://docs.docker.com/reference/cli/docker/compose/down/)

---

[← 06](06-storage.md) · [Practice studio](README.md) · [08 →](08-registries.md)
