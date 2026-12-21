# Command cheat sheet and troubleshooting

Use the selected local learning daemon; inspect the context before writes.
`CONTAINER`, `IMAGE`, `NETWORK` and `VOLUME` below are placeholders.

| Need | Command |
| --- | --- |
| Client and server versions | `docker version` |
| Daemon details / current endpoint | `docker info` / `docker context show` |
| Running / all containers | `docker ps` / `docker ps -a` |
| Local images / build history | `docker image ls` / `docker image history IMAGE` |
| Inspect image metadata | `docker image inspect IMAGE` |
| Fetch image / build | `docker pull IMAGE` / `docker build -t NAME:TAG CONTEXT` |
| Start detached | `docker run -d --name NAME IMAGE` |
| Publish only on loopback | Add `-p 127.0.0.1:8080:8000` |
| Environment default override | Add `--env LAB_GREETING=hello` |
| View output / follow it | `docker logs CONTAINER` / `docker logs -f CONTAINER` |
| Execute in an existing running container | `docker exec CONTAINER COMMAND` |
| Attach to the main process | `docker attach CONTAINER` (not a new shell) |
| Port mapping / health | `docker port CONTAINER` / `docker inspect CONTAINER --format '{{json .State.Health}}'` |
| Processes / usage | `docker top CONTAINER` / `docker stats --no-stream CONTAINER` |
| File changes | `docker diff CONTAINER` |
| Stop gracefully / start same container | `docker stop CONTAINER` / `docker start CONTAINER` |
| Remove a stopped container | `docker rm CONTAINER` |
| Remove a local tag/image | `docker image rm IMAGE` |
| Storage overview | `docker system df` |
| Network / volume objects | `docker network ls` / `docker volume ls` |

`docker run` creates a new container; `start` reuses an existing one. `exec`
requires it to be running. `docker stop` sends the configured stop signal
(normally SIGTERM), then forcibly stops after its grace period. `--rm` removes
a container when it exits; named volumes persist separately.
[Container run reference](https://docs.docker.com/reference/cli/docker/container/run/).

## Compose commands

From `docker/labs`, keep the same project name for each command:

```bash
docker compose -p project0-manual -f compose.yaml config --quiet
docker compose -p project0-manual -f compose.yaml up -d --build --wait
docker compose -p project0-manual -f compose.yaml ps
docker compose -p project0-manual -f compose.yaml logs --tail 30 web
docker compose -p project0-manual -f compose.yaml exec web id
docker compose -p project0-manual -f compose.yaml --profile tools run --rm probe
docker compose -p project0-manual -f compose.yaml stop
# Start again with up; this preserves the volume.
docker compose -p project0-manual -f compose.yaml up -d --wait
# Removes this project's containers/network; preserves named volume:
docker compose -p project0-manual -f compose.yaml down
# Add --volumes ONLY when you intend to delete this lab's persistent data.
```

`depends_on` with `service_healthy` gates initial startup; it does not guarantee
ongoing dependency availability. `docker compose restart` does not rebuild an
image or apply every changed Compose setting. Recreate deliberately with `up`.
[Startup ordering](https://docs.docker.com/compose/how-tos/startup-order/).

## Troubleshooting by symptom

| Symptom | First inspection |
| --- | --- |
| Cannot connect to daemon | `docker context show`, `docker version`, Desktop/server service status |
| Permission denied on socket | Endpoint/user access; avoid making the socket world writable |
| Host URL fails | Container state/logs, published address, app bind address and container port |
| `web` not resolvable | Shared user-defined network, alias/service name; host DNS differs |
| `exec` fails | Container exited? The image may not contain `bash`, `curl` or any shell |
| Unhealthy | Inspect `.State.Health`, run the actual probe, check configured port |
| Volume permission error | Runtime UID/GID, target ownership and mount contents; avoid blanket chmod 777 |
| Edited code has no effect | Rebuild image/recreate container; check source/context/ignored files |
| Old dependency after no-cache | Base digest is still pinned; review/update it explicitly |
| `exec format error` | Image/host platform mismatch; inspect multi-platform manifest |
| Pull denied / tag absent / 429 | Registry identity, repository visibility, exact tag or current rate limit |
| New bind mount is a directory | Verify host path and use explicit `--mount` |
| Disk usage grows | Inspect `docker system df`; remove specifically identified disposable objects |

Do not use `docker system prune -a --volumes` as a default troubleshooting step.
Identify owners/data first; this project's driver removes only its own resources.
