# Multi-stage Docker build practice

A minimal Go HTTP service built two ways to compare image size.

New to Dockerfiles? Start with [Dockerfile basics and image structure](docs/dockerfile-basics.md)
for a minimal static-site example, instruction explanations, layer inspection,
build-context/cache experiments, and practical best practices from Docker's
official documentation. Continue with the Go multi-stage example below.

| Dockerfile | Runtime base | Included tools |
|---|---|---|
| `Dockerfile.single` | `golang:1.26` | Go toolchain and source |
| `Dockerfile` (multi-stage) | `distroless/static-debian12:nonroot` | Application binary; no build toolchain |

```bash
docker build -f Dockerfile.single -t hello:single .
docker build -t hello:multi .
docker images hello
docker image inspect hello:single hello:multi --format '{{.RepoTags}} {{.Size}}'
docker run --rm -p 8080:8080 hello:multi
curl localhost:8080
curl localhost:8080/healthz
```

## What makes the difference

- The build stage compiles a static binary (`CGO_ENABLED=0`, `-ldflags="-s -w"`).
- The final stage copies only that binary into a distroless image: no shell,
  no package manager, runs as non-root.
- Copying `go.mod` and `main.go` instead of the whole context keeps the build
  cache focused. The source stage now includes Go tests as well.

See the [tested-build and runtime lab](docs/tested-runtime.md) for stage
targets, build-context rules, non-root/read-only checks, custom ports, and CI
evidence. Measure sizes from your own build; they vary by base image and platform.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [Dockerfile](Dockerfile) | Tested multi-stage Go build |
| [Dockerfile.single](Dockerfile.single) | Single-stage comparison |
| [main.go](main.go) | Go HTTP service; main_test.go contains handler tests |
| [basics/](basics) | Minimal Dockerfile/static-site exercise and verifier |
| [docs/](docs) | Build concepts and constrained runtime guide |
| [test_runtime.sh](test_runtime.sh) | Read-only/non-root image HTTP verifier |

[Project catalogue](../../../PROJECT_INDEX.md) · [Every file](../../../docs/structure/file-index.md) · [Folder conventions](../../../docs/structure/README.md)
