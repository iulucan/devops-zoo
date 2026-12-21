# Images, Dockerfiles and builds

An image reference looks like `registry/namespace/name:tag` or
`registry/namespace/name@sha256:...`. A tag is a movable name. A digest identifies
content. A multi-platform index points to separate platform manifests: the index
digest and the locally selected image/config ID are different identifiers.
[Image reference](https://docs.docker.com/reference/cli/docker/image/pull/).

## Dockerfile instructions

| Instruction | Purpose / common misunderstanding |
| --- | --- |
| `FROM` | Base image or new build stage; pin a reviewed digest for reproducibility |
| `WORKDIR` | Working directory for later instructions and default execution |
| `COPY` | Copy selected context files; prefer explicit sources |
| `ADD` | Additional archive/remote-source features; choose deliberately |
| `RUN` | Execute during build; not each time a container starts |
| `ENV NAME=value` | Persist default environment; not a secret store |
| `ARG` | Build input; do not use it for credentials |
| `USER` | Default runtime user; choose a non-root identity |
| `EXPOSE` | Document a container port; does not publish it on the host |
| `ENTRYPOINT` | Main executable; runtime arguments usually append to it |
| `CMD` | Default command/arguments; arguments after the image can replace them |
| `HEALTHCHECK` | Define a health probe; unhealthy alone does not restart a container |
| `LABEL` | Metadata; use this instead of deprecated `MAINTAINER` |
| `VOLUME` | Declare a mount location; not a host-path backup strategy |

Use exec-form JSON for the main command, such as `CMD ["python", "app.py"]`, so
an extra shell does not sit between the runtime and application signals.
[Dockerfile reference](https://docs.docker.com/reference/dockerfile/).

## Build context, layers and cache

```bash
# Run from repository root; the final argument is the context.
docker build --pull -t docker-foundations:lab docker/labs/web
docker image inspect docker-foundations:lab
docker image history docker-foundations:lab
# Buildx with the docker driver can load a local result explicitly:
docker buildx build --load -t docker-foundations:lab docker/labs/web
```

A changed instruction or relevant input can invalidate its cache and dependent
steps. Put stable dependency manifests before frequently changing application
source. `.dockerignore` filters context; removing a secret in a later layer does
not erase it from earlier layers. Cache reuse is an optimization, not proof that
a build is patched or correct. `--no-cache` rebuilds steps; `--pull` checks the
referenced base. Neither advances a pinned digest to a newer digest.
[Cache invalidation](https://docs.docker.com/build/cache/invalidation/).

BuildKit is the build backend; Buildx is the CLI build interface. For multi-stage
builds, copy only runtime outputs from a build stage. This small Python lab needs
no compiler stage; the [existing Go lab](../labs/multi-stage-builds/README.md)
provides a genuine compiled multistage example. Keep contexts small and refresh
reviewed pins through tested updates.
[Build practices](https://docs.docker.com/build/building/best-practices/).

```bash
# Example of producing registry output; do not run until publication is intended.
# docker buildx build --platform linux/amd64,linux/arm64 \
#   -t iulucan/docker-foundations:0.1.0 --push docker/labs/web
```

Multi-platform building can use native builders or emulation. This project's CI
verifies Linux amd64 only; an index containing arm64 is not an arm64 test.
[Multi-platform builds](https://docs.docker.com/build/building/multi-platform/).
