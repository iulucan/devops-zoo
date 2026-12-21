# 10 · Diagnosis and compatibility

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Choose evidence before a fix; classify old tutorial advice.
>
> **Round:** D00-10.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-10.1 · Healthy, but the browser fails

The container healthcheck is healthy while the host URL fails. What do you inspect before rebuilding?

<details>
<summary>Reveal answer and reasoning</summary>

Inspect the actual published host/container port, host binding and requested URL. A healthcheck inside the container can succeed even when the host maps to the wrong container port. Also distinguish connection failures from application HTTP errors.

</details>

### D00-10.2 · Logs or exec?

The container has already exited. Which is a better first step: docker exec or inspecting its logs/state?

<details>
<summary>Reveal answer and reasoning</summary>

Inspect logs and exit state. Exec needs a running container; it is not a way to revive an exited main process. Identify the failure cause before deciding whether to restart or create a corrected container.

</details>

### D00-10.3 · Disk cleanup advice

An old note recommends a global prune command to fix any disk issue. What should you do first?

<details>
<summary>Reveal answer and reasoning</summary>

Inspect docker system df and the exact resources used by your exercise. Distinguish images/cache from retained volumes and select owned resources for cleanup. Broad deletion is not a diagnosis and can remove data unrelated to the lesson.

</details>

### D00-10.4 · Which Compose implementation?

Is a docker-compose executable name alone proof that a machine uses the retired Python Compose v1?

<details>
<summary>Reveal answer and reasoning</summary>

No. It might be a compatibility wrapper. Inspect the version/implementation. The current lab uses the docker compose plugin and a Compose Specification file, without the obsolete top-level version field.

</details>

### D00-10.5 · What Kubernetes removed

“Kubernetes 1.24 removed Docker, so Docker-built images cannot run there.” Which part of this claim is wrong?

<details>
<summary>Reveal answer and reasoning</summary>

Kubernetes removed its in-tree dockershim integration, not Docker-compatible images or all Docker tooling. Nodes need a supported CRI runtime; Engine needs an appropriate adapter when used as that runtime. Building an image with Docker remains a separate activity.

</details>

## Mini challenge

Classify evidence without deleting resources or changing the daemon:

```bash
docker version
docker compose version
docker system df
# If you still have an owned running exercise container, inspect only its name:
# docker inspect "$DOCKER_PRACTICE_ID-web" --format '{{json .State}}'
# docker logs --tail 30 "$DOCKER_PRACTICE_ID-web"
```

<details>
<summary>Compare your observation and cleanup</summary>

Write a three-line diagnosis: observed symptom, evidence to inspect, and the smallest scoped next action. A stopped daemon may make some inspection commands fail; that is a server-availability observation, not evidence of an image-build defect.

</details>

> [!TIP]
> Classify a feature as supported, deprecated or removed at a specified version. A dated tutorial and a retired integration are not evidence that the whole product disappeared.

## Read further

- [Dated compatibility notes](../reference/current-status.md)
- [Engine deprecations](https://docs.docker.com/engine/deprecated/)
- [Dockershim FAQ](https://kubernetes.io/blog/2022/02/17/dockershim-faq/)

---

[← 09](09-security.md) · [Practice studio](README.md)
