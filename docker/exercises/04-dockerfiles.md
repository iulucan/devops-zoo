# 04 · Dockerfile reasoning

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Read instructions as build-time or runtime decisions.
>
> **Round:** D00-04.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-04.1 · RUN or CMD?

Which instruction executes while building, and which supplies a default process when a container starts?

<details>
<summary>Reveal answer and reasoning</summary>

`RUN` executes a build step. `CMD` supplies a runtime default; it does not run your web service during image creation. In this fixture, command arguments after the image replace its CMD.

</details>

### D00-04.2 · EXPOSE or publish?

You add `EXPOSE 8000`. Has host port 8000 now been reserved?

<details>
<summary>Reveal answer and reasoning</summary>

No. EXPOSE records port metadata. Host publication is a runtime decision, for example an explicit loopback mapping. The process must also listen on the expected container interface/port.

</details>

### D00-04.3 · COPY needs the right source

The checked-in [Dockerfile](../labs/web/Dockerfile) has `COPY --chown=10001:10001 app.py ./app.py`. What makes `/app/app.py` readable by the chosen user?

<details>
<summary>Reveal answer and reasoning</summary>

WORKDIR selects /app; COPY puts the context’s app.py there with the specified owner. The source must be in the build context. This does not grant access to arbitrary host paths or make the entire filesystem writable.

</details>

### D00-04.4 · ARG, ENV and credentials

Does an ARG automatically become a runtime environment variable? Is either ARG or ENV a suitable build-token store?

<details>
<summary>Reveal answer and reasoning</summary>

ARG is a build input, not automatically a runtime variable. ENV records an environment default. Build arguments can be exposed through their use, history or provenance; neither is a credential transport. Use a deliberate BuildKit secret mount for build credentials.

</details>

### D00-04.5 · Who runs the process?

What does `USER 10001:10001` change, and what does exec-form `CMD ["python", "app.py"]` avoid?

<details>
<summary>Reveal answer and reasoning</summary>

USER sets the default container UID/GID for subsequent execution. Exec-form CMD avoids adding a command shell between the runtime and application. These choices improve process/permission behavior; they do not make a rootful Docker daemon rootless.

</details>

## Mini challenge

Read the real file and predict three inspect values before running:

```bash
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker image inspect "$DOCKER_PRACTICE_IMAGE"   --format '{{.Config.User}} {{.Config.WorkingDir}} {{json .Config.Cmd}}'
```

<details>
<summary>Compare your observation and cleanup</summary>

Expect user `10001:10001`, working directory `/app` and a CMD equivalent to `["python","app.py"]`. This is image configuration; a particular container can override some defaults at creation time.

</details>

> [!TIP]
> Quote strings where the Dockerfile syntax expects them; do not replace an exec-form array with a shell command merely for visual consistency.

## Read further

- [Actual lab Dockerfile](../labs/web/Dockerfile)
- [Instruction reference](https://docs.docker.com/reference/dockerfile/)
- [Build secrets](https://docs.docker.com/build/building/secrets/)

---

[← 03](03-images-and-cache.md) · [Practice studio](README.md) · [05 →](05-networking.md)
