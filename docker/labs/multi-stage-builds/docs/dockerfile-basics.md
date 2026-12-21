# Dockerfile basics and image structure

Start here before the [multi-stage runtime lab](tested-runtime.md). This lesson
uses a small static page so you can focus on Docker rather than application code.
Run commands from the repository root unless a section says otherwise.

## Build your first image

The runnable example is in [`../basics/Dockerfile`](../basics/Dockerfile):

```dockerfile
FROM busybox:1.37.0
WORKDIR /site
COPY index.html ./index.html
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["httpd"]
CMD ["-f", "-p", "8080", "-h", "/site"]
```

```bash
docker build -t dockerfile-basics:lab docker/labs/multi-stage-builds/basics
docker run --rm -p 127.0.0.1:8080:8080 dockerfile-basics:lab
```

Open `http://localhost:8080` in another terminal or browser. Expect the heading
**Hello from a Docker image**. Stop the foreground container with Ctrl+C.
`-f` keeps httpd in the foreground; a container needs a running main process.

The example uses a numeric non-root UID/GID and a port above 1024. It is a
learning server, not a complete production web-server configuration. See the
official [Dockerfile overview](https://docs.docker.com/build/concepts/dockerfile/).

## Instructions you will use often

| Instruction | Purpose | Example or observation |
|---|---|---|
| `FROM` | Choose the starting image/stage | `FROM busybox:1.37.0` |
| `WORKDIR` | Set the directory for later operations | `WORKDIR /site` |
| `COPY` | Bring files from the build context into the image | `COPY index.html ./index.html` |
| `RUN` | Execute a build-time step | The Go example runs `go test` and `go build` |
| `USER` | Set the default runtime identity | `USER 10001:10001` |
| `EXPOSE` | Describe a container port | Does not publish a host port |
| `ENTRYPOINT` | Select the program | `httpd` in this example |
| `CMD` | Supply the default command/arguments | Arguments passed to httpd here |
| `ENV` | Supply environment defaults | Runtime `-e` can override them |
| `ARG` | Supply build-time variables | Pass with `docker build --build-arg` |

`RUN` happens while building; the startup instructions apply when the container
runs. Exec-form arrays avoid adding an implicit shell. They do not expand
`$VARIABLE` like a shell command. See the
[Dockerfile reference](https://docs.docker.com/reference/dockerfile/).

## ENTRYPOINT and CMD experiment

Arguments after the image replace its CMD arguments and retain its ENTRYPOINT:

```bash
docker run --rm -p 127.0.0.1:9090:9090 dockerfile-basics:lab \
  -f -p 9090 -h /site
```

This runs `httpd -f -p 9090 -h /site`. Changing `-p` in the Docker command's
publish flag alone does not change the server's listening port.

Override the entrypoint when you want another program:

```bash
docker run --rm --entrypoint id dockerfile-basics:lab -u
```

Expect `10001`. This works because BusyBox contains `id`; the separate
distroless Go image has a different set of available programs.

## What is inside an image?

An image describes ordered filesystem layers plus configuration, such as the
default user, working directory, entrypoint, and arguments. A platform manifest
refers to the configuration and layer blobs. A multi-platform image can have an
index that selects a platform-specific manifest.
See Docker's [single-platform and multi-platform image structure](https://docs.docker.com/build/building/multi-platform/).

```mermaid
flowchart TD
    D[Dockerfile] --> B[Build]
    C[Build context] --> B
    B --> I[Image: layers and configuration]
    I --> A[Container A]
    I --> E[Container B]
```

Image layers are immutable. Ordinary containers add their own writable layer;
they can share the image without changing it. A read-only runtime restricts
writes to the root filesystem. Volumes and tmpfs mounts have separate lifetimes
and write behavior. See Docker's
[image layers lesson](https://docs.docker.com/get-started/docker-concepts/building-images/understanding-image-layers/).

Inspect this actual image:

```bash
docker image inspect dockerfile-basics:lab --format '{{json .Config}}'
docker image inspect dockerfile-basics:lab --format '{{json .RootFS.Layers}}'
docker image history dockerfile-basics:lab --no-trunc
```

Find the configured user and startup arguments. Compare history entries with
filesystem layer IDs: metadata instructions can appear in history without
adding a filesystem-change layer. Do not count Dockerfile lines to predict
the number of layers. See the [inspect](https://docs.docker.com/reference/cli/docker/image/inspect/)
and [history](https://docs.docker.com/reference/cli/docker/image/history/) references.

Tags such as `:lab` are movable names. An image ID is Docker's local image
identifier; a registry digest identifies referenced registry content. Treat them
as different identifiers and inspect the relevant field for your task.

## Build context and cache experiments

The final path in `docker build` selects the context. `COPY` resolves sources
from that context, not from your terminal's current directory or the Dockerfile's
location. The basics directory has its own `.dockerignore` and allows only the
page. Choosing the larger Go project as its context would use different ignore
rules and fail to supply the intended input. See
[build context](https://docs.docker.com/build/concepts/context/).

Repeat this command twice and observe the build output:

```bash
docker build --progress plain -t dockerfile-basics:lab docker/labs/multi-stage-builds/basics
```

With a suitable existing cache, unchanged steps can be reused. Edit the page,
rebuild, and recreate the container to see the new content. Rebuilding a tag
does not update a running container automatically. The copied page is an image
snapshot, not a bind mount of the source file.

For larger applications, put stable dependency metadata before frequently
changed source. A changed input invalidates dependent build steps. Use cache
mounts for appropriate package/build caches rather than copying caches into
the final image. See [cache optimization](https://docs.docker.com/build/cache/optimize/).

## Practical best practices and tips

- Keep build contexts small; exclude local credentials, logs, and generated files.
- Use `COPY` for ordinary local files. Choose `ADD` when its extra behavior is needed.
- Keep build tools in builder stages and copy only required runtime artifacts.
- Run with an appropriate non-root user and give it the permissions it needs.
- Prefer meaningful version tags; use digest pinning when immutability is needed.
  Rebuild and update pinned dependencies deliberately.
- Use `--pull` to refresh base references. `--no-cache` rebuilds steps but does
  not itself guarantee a freshly pulled base image.
- Keep package index updates and installation together in a build step when
  using a package manager. Remove temporary data in that same step where possible.
- Do not put secrets in `ARG`, `ENV`, or copied files. Use build secret mounts
  when a build needs credentials. Deleting a secret in a later layer does not
  remove it from earlier image content.
- Test the running image as well as the application source. A successful build
  alone does not establish that the published ports or startup arguments work.

See Docker's [building best practices](https://docs.docker.com/build/building/best-practices/).

## Verify and troubleshoot

```bash
bash docker/labs/multi-stage-builds/basics/test_runtime.sh
```

The script checks image configuration, filesystem-layer presence, the exact
served page, the actual runtime UID, and both default/overridden arguments. It
uses random loopback host ports and removes its own disposable containers.
CI runs it and retains `dockerfile-basics-evidence` for seven days.

| Symptom | First check |
|---|---|
| Cannot connect to Docker | Start the Docker daemon |
| COPY input missing | Check the context path and its `.dockerignore` |
| Host port already allocated | Choose another host port or use the smoke script |
| Container exits immediately | Check `docker logs` and the startup arguments |
| Old content after rebuilding | Recreate the container from the new image |
| Permission denied | Check USER, file modes, and the listening port |

The smoke test leaves the image available for further inspection after its
containers have been removed.
