# 02 · Container lifecycle

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Predict create/start/stop/remove and writable-layer lifetime.
>
> **Round:** D00-02.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-02.1 · Does run reuse an old container?

What is the difference between `docker run IMAGE` and `docker start NAME`?

<details>
<summary>Reveal answer and reasoning</summary>

`run` creates a new container and starts it. `start` restarts an existing stopped container, retaining that container’s configuration and writable layer. Reusing an already allocated name with `run --name` causes a name conflict.

</details>

### D00-02.2 · Stopped is not removed

You stop the workbook container. Why can `docker ps` look empty while `docker ps -a` still shows it?

<details>
<summary>Reveal answer and reasoning</summary>

`docker ps` defaults to running containers. `-a` includes stopped ones. Stopping ends the running process but does not delete its container object or writable layer.

</details>

### D00-02.3 · A one-off command

Predict the lifecycle of this command after it prints its message:

```bash
docker run --rm "$DOCKER_PRACTICE_IMAGE" python -c "print('hello once')"
```

<details>
<summary>Reveal answer and reasoning</summary>

The supplied command replaces this image’s default CMD. Python exits; the container stops and `--rm` removes that one-off container. The image tag remains. This fixture has no ENTRYPOINT, so there is no extra entrypoint command to account for.

</details>

### D00-02.4 · Data after start

A file is written in a container’s writable layer. Does stop → start erase it? Does removing the container erase it?

<details>
<summary>Reveal answer and reasoning</summary>

Stop → start retains that same container’s writable layer. Removing the container removes that layer. A new container starts from image content again; persistence requires an explicitly retained volume or bind source.

</details>

### D00-02.5 · Unhealthy versus exited

A healthcheck fails but the main process is still running. Does a plain Docker healthcheck automatically restart it?

<details>
<summary>Reveal answer and reasoning</summary>

No. Health status and main-process state are different signals. Engine restart policies respond to their configured exit/start conditions; an unhealthy status alone is not an automatic restart action. A deployment platform can implement additional recovery policies.

</details>

## Mini challenge

After the [shared setup](README.md#shared-setup), use a container whose writable layer is intentionally enabled for this lesson:

```bash
: "${DOCKER_PRACTICE_ID:?Complete shared setup}"
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker run -d --name "$DOCKER_PRACTICE_ID-life" "$DOCKER_PRACTICE_IMAGE"
docker exec "$DOCKER_PRACTICE_ID-life" python -c   "from pathlib import Path; Path('/data/message.txt').write_text('same container\n')"
docker stop "$DOCKER_PRACTICE_ID-life"
docker start "$DOCKER_PRACTICE_ID-life"
docker exec "$DOCKER_PRACTICE_ID-life" python -c   "from pathlib import Path; print(Path('/data/message.txt').read_text(), end='')"
docker rm -f "$DOCKER_PRACTICE_ID-life"
```

<details>
<summary>Compare your observation and cleanup</summary>

Expect `same container` after restart. This task deliberately uses the writable layer, not a persistence volume. The final command removes only this exercise’s container. The shared image remains for later stations.

</details>

> [!TIP]
> Use `docker ps -a` and the inspected exit code before assuming a container disappeared. Keep one-off commands separate from long-running services.

## Read further

- [Running containers](https://docs.docker.com/engine/containers/run/)
- [Start](https://docs.docker.com/reference/cli/docker/container/start/)
- [Restart policies](https://docs.docker.com/engine/containers/start-containers-automatically/)

---

[← 01](01-architecture.md) · [Practice studio](README.md) · [03 →](03-images-and-cache.md)
