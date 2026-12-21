# 05 · Ports and Docker DNS

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Choose the correct address from the caller’s point of view.
>
> **Round:** D00-05.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-05.1 · Read the mapping

Explain `-p 127.0.0.1:18080:8000` without swapping the two ports.

<details>
<summary>Reveal answer and reasoning</summary>

Host loopback port 18080 forwards to container port 8000. The host browser uses 127.0.0.1:18080. A peer on the same Docker network normally uses the service/container alias and container port.

</details>

### D00-05.2 · The probe calls localhost

A separate probe container requests `http://localhost:8000/healthz`. Why can this miss the web service?

<details>
<summary>Reveal answer and reasoning</summary>

Inside that probe, localhost is the probe’s own network namespace. It is not automatically the web container or host. Use the web alias on a shared user-defined network.

</details>

### D00-05.3 · Where does web resolve?

Does a browser on your laptop automatically resolve a Compose service name such as `web`?

<details>
<summary>Reveal answer and reasoning</summary>

No. Compose service-name DNS is for containers sharing the relevant network. The host browser usually uses a published loopback address. Automatic name lookup also differs between the default bridge and a user-defined bridge.

</details>

### D00-05.4 · Listen address inside the container

The process listens only on its container’s 127.0.0.1. Is a correct host publication by itself enough for peer access?

<details>
<summary>Reveal answer and reasoning</summary>

Usually no. The process must listen on an interface reachable through the container network, commonly 0.0.0.0 for this lab. Host binding and the process’s internal listen address are separate settings.

</details>

### D00-05.5 · Allocated host ports

Why does the workbook sometimes use `-p 127.0.0.1::8000` instead of a fixed host port?

<details>
<summary>Reveal answer and reasoning</summary>

An omitted host port asks Docker to allocate one, reducing fixed-port collisions. Inspect the resulting mapping with docker port; never guess it or assume it remains the same after container recreation.

</details>

## Mini challenge

Create a private exercise network and test the alias from a peer container:

```bash
: "${DOCKER_PRACTICE_ID:?Complete shared setup}"
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker network create "$DOCKER_PRACTICE_ID-net"
docker run -d --name "$DOCKER_PRACTICE_ID-web"   --network "$DOCKER_PRACTICE_ID-net" --network-alias web   "$DOCKER_PRACTICE_IMAGE"
docker inspect "$DOCKER_PRACTICE_ID-web" --format '{{.State.Health.Status}}'
# Repeat inspect until healthy, then run the peer request:
docker run --rm --network "$DOCKER_PRACTICE_ID-net" "$DOCKER_PRACTICE_IMAGE"   python -c "import urllib.request; print(urllib.request.urlopen('http://web:8000/healthz', timeout=3).read().decode(), end='')"
docker rm -f "$DOCKER_PRACTICE_ID-web"
docker network rm "$DOCKER_PRACTICE_ID-net"
```

<details>
<summary>Compare your observation and cleanup</summary>

Expect `ok` from the peer after the web process is ready. Inspect health/logs and retry the peer request if startup is still in progress. No host port is published: container-to-container access does not require one. Cleanup removes the peer automatically, then the owned server/network.

</details>

> [!TIP]
> Diagnose address selection before adding --network=host or publishing extra ports. A healthy container does not prove that the host mapping is correct.

## Read further

- [Network/storage notes](../concepts/networking-and-storage.md)
- [Networking](https://docs.docker.com/engine/network/)
- [Bridge DNS](https://docs.docker.com/engine/network/drivers/bridge/)

---

[← 04](04-dockerfiles.md) · [Practice studio](README.md) · [06 →](06-storage.md)
