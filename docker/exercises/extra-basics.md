# Docker · extra basic questions and answers

[Project guide](../README.md) · [Practice studio](README.md) · [Commands](../reference/commands.md) · [Security notes](../reference/security.md) · [Daemon operations](../reference/daemon-operations.md) · [Verification boundaries](../../docs/lab-evidence.md)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions cover basic Docker subjects that the ten
[practice stations](README.md) do not ask about, or that the concept and
reference pages only mention. They add to the stations and do not replace them.
You do not need to run anything to use this page. It is not part of the 50
scored questions and is not connected to the
[learning progress](../../docs/progress/README.md) records, so no score is
stored and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written at the level of the general, public Docker
documentation. **Every answer on this page is an explanation only.** No
container was started and no image was pulled or built to write it, so nothing
here has been demonstrated in this repository and no answer claims a local
check. Commands are shown to explain behavior. If you try one, use a Docker
installation that you own, your own throwaway containers and resource names, and
read the command first: never run a cleanup or removal command against names you
did not create. Behavior can differ between Docker versions and between Docker
Engine and Docker Desktop, so check the documentation for the version you use.
See the [verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--images-and-builds) | Multi-stage builds, `.dockerignore`, base images, multi-platform images, `save` and `export` |
| [02](#02--running-containers) | Restart policies, memory limits, stop timeout, `stats`/`top`/`events` and `docker cp` |
| [03](#03--configuration-and-networking) | Environment files, Compose `.env`, network modes, overlay, macvlan and several networks |
| [04](#04--compose-and-operations) | Compose commands, log rotation, project names, rebuilding and `inspect` output |

## 01 · Images and builds

Related: [images and cache station](03-images-and-cache.md),
[Dockerfile station](04-dockerfiles.md) and the
[images and builds concept page](../concepts/images-and-builds.md).

### EXT-01.1 · Why use a multi-stage build?

<details>
<summary>Reveal answer and reasoning</summary>

A multi-stage Dockerfile has several `FROM` lines. Each starts a new stage with a
fresh filesystem. A build stage can hold a compiler, package managers and test
tools, and the final stage copies only the result into a small runtime image with
`COPY --from=builder /path/to/output /app/`. The final image then carries
neither the build tools nor the source, which makes it smaller and gives it
fewer things that can be attacked. You give a stage a name with `FROM ... AS
name`, and `docker build --target name` stops at that stage, which helps when
you want a test or debug image. A file that exists only in an early stage stays
out of the final image unless you copy it forward. The [Go multi-stage lab](../labs/multi-stage-builds/README.md)
shows a compiled example.

</details>

### EXT-01.2 · What does `.dockerignore` do, and why does it matter?

<details>
<summary>Reveal answer and reasoning</summary>

`.dockerignore` is a file at the root of the build context that lists paths to
leave out of the context before it is sent to the builder. A smaller context
makes builds faster and stops files you never meant to ship, such as `.git`,
local environment files, dependency folders or credentials, from being
available to `COPY` or `ADD`. A file that is ignored cannot be copied into the
image, so a "file not found" error from `COPY` can come from this file rather
than from a wrong path. Patterns are relative to the context root, and a line
starting with `!` makes an exception. It filters what the build can see; it does
not remove a file that an earlier layer already contains.

</details>

### EXT-01.3 · How do slim, Alpine and distroless base images differ?

<details>
<summary>Reveal answer and reasoning</summary>

A "slim" variant is usually a trimmed version of the Debian-based image. It keeps
the usual C library (glibc) and drops many extra packages. Alpine is much
smaller and uses a different C library (musl) and package manager, so a prebuilt
binary or Python wheel built for glibc may fail or need compiling. Distroless
images contain the application runtime but no shell and no package manager,
which reduces what an attacker can use. The price is that you cannot `docker
exec` into them with `sh`, so debugging needs another approach. Smallest is not
automatically best: choose by compatibility and maintenance, keep the image
updated and pin the version, as described in the
[registry station](08-registries.md).

</details>

### EXT-01.4 · What is a multi-platform image, and what does `--platform` select?

<details>
<summary>Reveal answer and reasoning</summary>

Images are built for a CPU architecture and operating system, such as
`linux/amd64` or `linux/arm64`. One tag can point to a manifest list (an image
index) that references one image per platform, and the client pulls the entry
that matches its own platform. `--platform` chooses which platform to pull, run
or build for. Running an image for a foreign architecture needs emulation, which
is slower, and a mismatch is a common source of `exec format error`. To build
for several platforms with `docker buildx build --platform linux/amd64,linux/arm64`
you need a builder that supports it, and the result is normally pushed to a
registry as one tag. Whether the multi-platform result can also be kept in the
local image store depends on the image store your Docker uses.

</details>

### EXT-01.5 · How do `docker save` and `docker export` differ?

<details>
<summary>Reveal answer and reasoning</summary>

`docker save` writes one or more **images** to a tar archive, with their layers,
tags and metadata, and `docker load` reads such an archive back. It is the way to
move an image without a registry, for example to a machine with no internet
access. `docker export` writes the flattened filesystem of a **container** to a
tar archive. That archive has no layers, history, `ENV` or `CMD`, and it does not
include data in volumes. `docker import` turns such an archive into a new
image. Because exporting loses the image definition, `save` and `load` are
normally the right pair when you want the same image back, and a Dockerfile in
version control is better still for reproducing it.

</details>

## 02 · Running containers

Related: [lifecycle station](02-lifecycle.md) and
[troubleshooting station](10-troubleshooting.md).

### EXT-02.1 · What do the restart policies do?

<details>
<summary>Reveal answer and reasoning</summary>

`--restart` tells the Docker daemon whether to start a container again after it
exits. `no` (the default) never restarts it. `on-failure` restarts only after a
non-zero exit code, optionally with a maximum such as `on-failure:3`. `always`
restarts it whenever it stops. `unless-stopped` is like `always`, except that a
container you stopped yourself stays stopped after the daemon restarts. A policy
applies only once the container has started successfully, and Docker waits a
short time before restarting again. A policy is not a health check: an unhealthy
container is not restarted just because its health check fails, as the
[concept page](../concepts/images-and-builds.md) notes. A restart loop can hide a crash, so
read the logs instead of only watching the status. In Compose the same setting is
`restart:`.

</details>

### EXT-02.2 · What does a memory limit do, and what does exit code 137 mean?

<details>
<summary>Reveal answer and reasoning</summary>

`--memory 256m` sets a hard memory limit for the container. If a process uses
more than that, the kernel's out-of-memory killer can stop it, and the container
often ends with exit code 137, which is 128 plus signal 9 (SIGKILL). The same
code appears when something else sent SIGKILL, such as `docker kill` or a stop
that ran out of time, so the code alone does not prove an OOM kill. The
container's state in `docker inspect` includes an `OOMKilled` field that tells
you. `--cpus` limits CPU use differently: it slows a container down and does not
kill it. Without limits a container can use as much memory as the host allows.
On Docker Desktop, containers run inside a virtual machine that has its own
memory setting. See the [security notes](../reference/security.md) for the idea
of setting limits for real workloads.

</details>

### EXT-02.3 · What happens during `docker stop`, and why can a container take ten seconds to stop?

<details>
<summary>Reveal answer and reasoning</summary>

`docker stop` sends the container's stop signal, SIGTERM by default or whatever
`STOPSIGNAL` or `--stop-signal` sets, to the main process. If the process is
still running after the grace period, 10 seconds by default and changed with
`-t`, Docker sends SIGKILL. A container that always takes the full ten seconds
often has a main process that never received SIGTERM. A common reason is shell
form such as `CMD app`, which runs the command under `/bin/sh -c`, so the shell
is the main process and may not pass the signal on. Exec form (`CMD ["app"]`),
a script that ends with `exec app`, or `docker run --init` fixes most of these
cases. In Compose the grace period is `stop_grace_period`. Compare the
[Dockerfile station](04-dockerfiles.md) on instruction forms.

</details>

### EXT-02.4 · What do `docker stats`, `docker top` and `docker events` each show?

<details>
<summary>Reveal answer and reasoning</summary>

They answer different questions. `docker stats` shows live resource use of
running containers: CPU, memory against its limit, network and block I/O. Add
`--no-stream` for one reading. `docker top CONTAINER` lists the processes inside
a container as seen from the host, which is useful when the image has no `ps`.
`docker events` streams what the daemon is doing: containers being created,
started, dying, being killed for memory (`oom`), and health status changes. It
can be filtered by type or container and limited with `--since` and `--until`.
Together they tell you how busy it is, what is running and what happened.

</details>

### EXT-02.5 · What does `docker cp` do, and why is it not a way to keep data?

<details>
<summary>Reveal answer and reasoning</summary>

`docker cp` copies files between a container and the local filesystem, in either
direction: `docker cp CONTAINER:/path/in/container ./local` or the reverse. It
works on a stopped container as well as a running one. The CLI documentation
says that files copied into a container are created with the root user's UID and
GID unless you use `-a`, so ownership can surprise the application. A file you
copy **into** a container lands in its writable layer, which is lost when the
container is removed, as the [storage station](06-storage.md) explains. Use
`docker cp` for one-off inspection or extraction, and use a volume, a bind mount
or a rebuilt image for anything that must stay.

</details>

## 03 · Configuration and networking

Related: [networking station](05-networking.md), [Compose station](07-compose.md),
[security station](09-security.md) and the
[networking and storage concept page](../concepts/networking-and-storage.md).

### EXT-03.1 · How do `-e` and `--env-file` set environment variables, and are they safe for secrets?

<details>
<summary>Reveal answer and reasoning</summary>

`docker run -e NAME=value` sets a variable, and `-e NAME` with no value copies it
from the environment of the shell that runs the command. `--env-file FILE` reads
many `KEY=value` lines from a text file, which keeps long commands tidy. Lines
starting with `#` are comments. Check how quotes are handled, because the
parsers of `docker run` and Compose do not treat them identically. Environment
variables are not a secret store: they are visible in `docker inspect`, to every
process in the container and often in logs, so never commit an env file that
contains a real password. See the
[security station](09-security.md) for handling credentials.

</details>

### EXT-03.2 · What is the difference between `environment`, `env_file` and `.env` in Compose?

<details>
<summary>Reveal answer and reasoning</summary>

In a Compose file, `environment:` sets variables inside a service's container
directly, and `env_file:` loads variables from a file into the container. The
file named `.env` in the project directory is different: Compose reads it to fill
in `${VARIABLE}` references **inside the Compose file itself**, such as an image
tag or a port. It is not automatically passed into containers. Defaults and
required values use forms like `${PORT:-8080}` and `${PASSWORD:?must be set}`.
When one variable is set in several places there is a precedence order, so check
the documentation rather than guessing. `docker compose config` prints the file
after interpolation, which is the safest way to see the result. The
[Compose station](07-compose.md) has related questions.

</details>

### EXT-03.3 · What are the bridge, host and none network modes?

<details>
<summary>Reveal answer and reasoning</summary>

With the default **bridge** mode a container gets its own network namespace and
private address on a virtual bridge, and published ports (`-p`) connect it to the
host. In **host** mode the container shares the host's network stack: there is no
network isolation and no port mapping, and ports published with `-p` are
discarded. The container's ports are simply the host's ports, so conflicts are
possible. On Docker Desktop, host mode behaves differently because of the
virtual machine and may need to be enabled. With **none** the container has only
a loopback interface and no outside connection, which suits a job that must be
isolated. In Compose these are `network_mode: host` and `network_mode: none`.

</details>

### EXT-03.4 · What are overlay and macvlan networks for?

<details>
<summary>Reveal answer and reasoning</summary>

An **overlay** network connects containers that run on different Docker hosts, so
they can reach one another by name as if on one network. It is usually created
with Docker Swarm, which is a separate orchestrator from Compose. A **macvlan**
network gives each container its own MAC address and an address on the physical
network, so the container appears as a separate device on the LAN. It needs a
suitable host interface and network settings, and it is used when something
outside the host must reach the container directly. A single host that runs a
Compose project normally needs neither; the default and user-defined bridge
networks are enough.

</details>

### EXT-03.5 · What changes when one container is on two networks?

<details>
<summary>Reveal answer and reasoning</summary>

A container can be connected to several networks, with `docker network connect`
or, in Compose, with a list under `networks:`. It gets one address on each
network and can resolve and reach the containers on every network it is attached
to. Containers that share no network cannot reach each other by name. This is how
a typical layout keeps a database on a private "backend" network that only the
application joins, while the web tier joins both a public "frontend" network and
the backend. Remember that publishing a port is separate: the network decides who
can talk to whom inside Docker, and `-p` decides what the host exposes.

</details>

## 04 · Compose and operations

Related: [Compose station](07-compose.md),
[troubleshooting station](10-troubleshooting.md) and
[daemon operations](../reference/daemon-operations.md).

### EXT-04.1 · What do `compose ps`, `logs`, `exec` and `run` do?

<details>
<summary>Reveal answer and reasoning</summary>

`docker compose ps` lists the containers of the current project and their state.
`docker compose logs` shows service output: add `-f` to follow it, `--tail 50` to
limit it, and a service name to narrow it. `docker compose exec SERVICE CMD` runs
a command inside an already running container of that service, so it fails if the
service is not running, and `sh` works only if the image has a shell.
`docker compose run SERVICE CMD` instead creates a **new** one-off container from
the service definition and, by default, does not publish the ports the service
declares. Use `--rm` so that the one-off container is removed afterwards.

</details>

### EXT-04.2 · Why can container logs fill a disk, and how is rotation set?

<details>
<summary>Reveal answer and reasoning</summary>

The default logging driver, `json-file`, stores each container's standard output
and error as a file on the host, and by default it does not rotate it, so a
chatty container can grow its log without limit. Set `max-size` and `max-file`
for one container with `--log-opt`, or for all new containers in the daemon
configuration, as the [daemon operations page](../reference/daemon-operations.md)
shows. A daemon-wide change applies to containers created afterwards, not to
those that already exist. The `local` driver rotates by default. `docker logs`
works only for some drivers, so check `docker info` for the driver in use before
you rely on it.

</details>

### EXT-04.3 · How does Compose choose a project name, and why does it matter?

<details>
<summary>Reveal answer and reasoning</summary>

By default the project name comes from the name of the directory that holds the
Compose file. It prefixes the names of what Compose creates, so a service `web`
in project `demo` gets a container such as `demo-web-1`, and networks and named
volumes are prefixed in the same way. Change it with `-p`, the `name:` key or
the `COMPOSE_PROJECT_NAME` variable. It matters because two checkouts with the
same directory name use the same project name, so a command in one can recreate
or remove the resources of the other. It also decides which resources a
`docker compose down` touches, which is why a distinct, owned name is safer.

</details>

### EXT-04.4 · After you edit a file, which of `up`, `build`, `pull` and `restart` do you need?

<details>
<summary>Reveal answer and reasoning</summary>

`docker compose restart` stops and starts the **existing** containers with their
current configuration and image, so it does not apply a changed Compose file or a
changed Dockerfile. Editing the Compose file and running `docker compose up -d`
recreates the services whose configuration changed. A change to a Dockerfile or
to files copied into the image needs a new image: `docker compose build`, or
`docker compose up -d --build`, which builds and then recreates the container.
`docker compose pull` fetches newer versions of the images of services that use an
`image:` from a registry, and you still run `up -d` to start containers from
them. Mixing these up is a common reason that a change appears not to apply.

</details>

### EXT-04.5 · How do you read one field with `docker inspect`, and what should you not paste?

<details>
<summary>Reveal answer and reasoning</summary>

`docker inspect NAME` prints a large JSON document. A Go template picks one
field: `docker inspect --format '{{.State.ExitCode}}' NAME`, or
`'{{json .State.Health}}'` for a structured part. This is handy for the exit
code, the `OOMKilled` flag, the health state, mounts or network settings. The
full output also includes the container's environment variables, host paths,
addresses and labels, any of which can hold a credential or an internal detail.
Before sharing it in an issue, a chat or a repository, pick only the fields you
need or redact the rest, in line with the public content rules.

</details>

## Sources

[Multi-stage builds](https://docs.docker.com/build/building/multi-stage/),
[build context and `.dockerignore`](https://docs.docker.com/build/concepts/context/#dockerignore-files),
[multi-platform builds](https://docs.docker.com/build/building/multi-platform/),
[`docker image save`](https://docs.docker.com/reference/cli/docker/image/save/),
[`docker container export`](https://docs.docker.com/reference/cli/docker/container/export/),
[restart policies](https://docs.docker.com/engine/containers/start-containers-automatically/),
[resource constraints](https://docs.docker.com/engine/containers/resource_constraints/),
[`docker run`](https://docs.docker.com/engine/containers/run/),
[`docker container stats`](https://docs.docker.com/reference/cli/docker/container/stats/),
[`docker system events`](https://docs.docker.com/reference/cli/docker/system/events/),
[`docker container cp`](https://docs.docker.com/reference/cli/docker/container/cp/),
[networking overview](https://docs.docker.com/engine/network/),
[Compose environment variables](https://docs.docker.com/compose/how-tos/environment-variables/set-environment-variables/),
[logging configuration](https://docs.docker.com/engine/logging/configure/). Links
were reachable on 2026-12-31. Use the documentation that matches your installed
version.
