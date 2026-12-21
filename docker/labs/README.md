# CLI and Compose hands-on

The sample HTTP app deliberately uses only Python's standard library. It serves
`/`, `/healthz` and a single `/data/message.txt` file at `/message`. Unknown paths
return 404; there is no general file server or HTTP write endpoint.

## Fast complete run

From the repository root, with Docker Engine/Buildx/Compose available:

```bash
python3 -m unittest discover -s docker/labs/web -p 'test_*.py'
python3 docker/labs/verify_runtime.py
```

The driver refuses SSH/TCP contexts and requires a Linux-container Engine
before building. Use a local Unix-socket/named-pipe context. It uses unique
names and labels. It checks image metadata, default CMD
replacement, actual UID 10001, health/greeting, loopback publishing, rootfs write
rejection, tmpfs write, user-defined network DNS, seeded volume content, persistent
data after container replacement, read-only bind behavior, Compose health-gated
probe startup, and persistent data after Compose recreation. Its finalizer removes
its containers, networks, volumes and built image tag and checks for leftovers.
A new run deletes a stale summary before starting; a failing run never writes a
new success summary. Base-image cache/build cache can remain; no global prune runs.

Review `.lab-output/docker-foundations/summary.json` after a successful run.
CI also retains `runtime.log` for seven days. The report records actual Engine,
Compose and Linux platform versions; pinned base-image availability and network
access are required. Docker Hub login/publication are not part of these checks.

## Manual CLI exercise

Use an unused container name. From repository root:

```bash
docker build --pull -t docker-foundations:lab docker/labs/web
docker image inspect docker-foundations:lab --format '{{.Config.User}} {{json .Config.Cmd}}'
docker run -d --name project0-manual-web --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges \
  -p 127.0.0.1::8000 docker-foundations:lab
docker port project0-manual-web 8000/tcp
# Open http://<printed-loopback-address>/ and /healthz.
docker logs project0-manual-web
docker exec project0-manual-web id
docker inspect project0-manual-web --format '{{json .State.Health}}'
docker stop project0-manual-web
docker start project0-manual-web
docker rm -f project0-manual-web
# CMD replacement: run a one-off Python process instead of the HTTP server.
docker run --rm docker-foundations:lab python -c 'import os; print(os.getuid())'
```

The manual CLI example does not mount persistent data; the automatic exercise
adds the volume and verifies persistence. Changing `PORT` also requires updating
the healthcheck and port mapping; changing just the host-side port does not.
The image's default `/data` is readable without writes to the rootfs.

## Manual Compose exercise

From this directory (`docker/labs`):

```bash
docker compose -p project0-manual -f compose.yaml config --quiet
docker compose -p project0-manual -f compose.yaml up -d --build --wait
docker compose -p project0-manual -f compose.yaml port web 8000
docker compose -p project0-manual -f compose.yaml --profile tools run --rm probe
docker compose -p project0-manual -f compose.yaml exec web python -c \
  "from pathlib import Path; Path('/data/message.txt').write_text('my persisted data\\n')"
docker compose -p project0-manual -f compose.yaml up -d --force-recreate --wait
# Open /message at the newly printed mapped port to verify persistence.
docker compose -p project0-manual -f compose.yaml port web 8000
# Deletes THIS manual project's containers/network AND its lab data volume:
docker compose -p project0-manual -f compose.yaml down --volumes --remove-orphans
```

Use the same project name throughout. Default `down` preserves named volumes;
`--volumes` intentionally deletes them. This is separate from the unique
projects used by the verification script. Remove your manual image tag only
when finished: `docker image rm docker-foundations:lab`.

## Predict, inspect, explain

1. Why does `EXPOSE 8000` not make a browser URL by itself?
2. Why does the probe use `web`, while the browser uses a loopback port?
3. What disappears with `docker rm`, and what survives in a named volume?
4. Why can the app write `/data` while its root filesystem is read-only?
5. Why is an unchanged pinned digest not updated by `--pull`?
6. What did Kubernetes actually remove in 1.24?

Answers are in [network/storage](../concepts/networking-and-storage.md),
[builds](../concepts/images-and-builds.md) and
[compatibility notes](../reference/current-status.md). Continue with
[Go multi-stage builds](multi-stage-builds/README.md).

## Continue with question-and-answer practice

Use the [practice studio](../exercises/README.md) for 50 core questions, explained
answers, mini challenges and a separate [personal progress sheet](../exercises/progress-template.md).
The [capstone](../exercises/capstone.md) combines port diagnosis and retained data.
This driver's CI success is implementation evidence; it does not complete your
manual workbook or automatically assign a personal score.
