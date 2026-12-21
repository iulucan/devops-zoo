# Tested multi-stage builds and container runtime

## Build stages

The Dockerfile has four named stages:

1. `source`: copy the module and Go source into the builder.
2. `test`: run the handler tests.
3. `build`: compile a static, stripped application from the tested stage.
4. Final runtime: copy the binary into distroless and select UID/GID 65532.

Because `build` inherits from `test`, a failed Go test prevents a final image.
Inspect just the testing stage with:

```bash
docker build --target test --progress plain docker/labs/multi-stage-builds
```

The final stage excludes the toolchain. Exec-form ENTRYPOINT starts the binary
directly. `EXPOSE 8080` documents the default; it does not publish a host port.
Both comparison Dockerfiles use Go 1.26 so image comparisons use the same builder
version. Version tags can change upstream; digest pinning is a separate exercise.

See Docker's [multi-stage guide](https://docs.docker.com/build/building/multi-stage/)
and [building practices](https://docs.docker.com/build/building/best-practices/).

## Build context and caching

`.dockerignore` allows only the module files and root Go source files. Lab
notes, logs, and local environment files are excluded. Extend the allow-list
when adding another kind of build input. The small exercise has no external
Go dependencies; a larger module should copy dependency metadata before
frequently changing source and consider cache mounts for dependency downloads.

An unchanged build can reuse test/build layers. Editing Go source invalidates
the relevant layers, so tests rerun before compilation. See Docker's
[cache optimization guide](https://docs.docker.com/build/cache/optimize/).

## Runtime exercise

With Docker running, execute from the repository root:

```bash
bash docker/labs/multi-stage-builds/test_runtime.sh
```

The script builds the image, then runs two disposable containers. One uses the
default port 8080; one overrides `PORT=9090`. Each publishes a random loopback
host port, so the tests do not depend on port 8080 being free on your host.

It checks the application body and `/healthz`, then verifies the read-only root
filesystem, dropped Linux capabilities, no-new-privileges flag, and configured
non-root user. A small writable `/tmp` mount is available if needed. Cleanup
removes only the containers created by this run. The image remains for reuse.

The Go tests verify response behavior without Docker:

```bash
cd docker/labs/multi-stage-builds
go test ./...
```

## CI and troubleshooting

CI builds and loads the image, runs the same smoke script, and retains its
output as `docker-runtime-evidence` for seven days. Successful runtime checks
provide evidence beyond an image build alone.

If the daemon is unavailable, start Docker before running the script. If a
container exits, the script prints its logs. Distroless has no interactive
shell; diagnose using host-side `docker logs`, `docker inspect`, and HTTP
checks. A read-only filesystem failure may indicate an unexpected write path.

`/healthz` proves this small process can answer HTTP; it does not test external
dependencies. The server limits header-read time, but this lab does not add
graceful shutdown or production observability.
