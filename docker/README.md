# Docker foundations

Start here, then continue with [multistage builds](labs/multi-stage-builds/README.md)
and [registry practice](README.md).
This project combines short references with an isolated HTTP/network/storage lab.

[![Docker practice studio: predict, experiment and explain](exercises/assets/practice-studio.svg)](exercises/README.md)

**Ready to practice?** Open the [question-and-answer workbook](exercises/README.md),
try the [quick recall round](exercises/quick-check.md), or diagnose the
[bounded capstone](exercises/capstone.md). Answers stay collapsed until you reveal them.

| Step | Learn / practice |
| --- | --- |
| 01 | [Engine, daemon, Desktop, containers and runtimes](concepts/architecture.md) |
| 02 | [Images, Dockerfiles, BuildKit and cache](concepts/images-and-builds.md) |
| 03 | [Ports, DNS, volumes and bind mounts](concepts/networking-and-storage.md) |
| 04 | [Docker Hub, tags, digests and sharing](concepts/registries-and-hub.md) |
| 05 | [CLI and Compose hands-on](labs/README.md) |
| 06 | [Commands and troubleshooting](reference/commands.md) |
| 07 | [Security and practical habits](reference/security.md) |
| 08 | [Daemon diagnostics and configuration](reference/daemon-operations.md) |
| 09 | [What changed: deprecated vs removed vs supported](reference/current-status.md) |
| 10 | [50-question practice studio, mini challenges and self-assessment](exercises/README.md) |
| 11 | [20 extra unscored questions on subjects the stations do not cover](exercises/extra-basics.md) |

Prerequisites: a running Linux-container Docker Engine (Desktop is one option),
Buildx, the `docker compose` plugin and Python 3.10+ for the verification driver.
Install using [official platform instructions](https://docs.docker.com/engine/install/)
or [Docker Desktop](https://docs.docker.com/desktop/). No Hub account is required
to run this lab, although registry rate limits and availability still apply.

From the repository root:

```bash
docker version
docker info
docker buildx version
docker compose version
python3 docker/labs/verify_runtime.py
```

The driver builds a digest-pinned, non-root Python image and exercises CLI
lifecycle, health/HTTP, runtime restrictions, DNS, volume persistence, a read-only
bind mount, command override, Compose readiness and scoped cleanup. It creates
unique lab resource names and never runs global prune or publishes an image.
Reports go to ignored `.lab-output/docker-foundations/`. Read the
[lab guide](labs/README.md) before manual cleanup commands.

Current-status references were checked **2026-11-01**. They are dated learning
notes, not a promise about future releases. Real registry publication and
Kubernetes migration are separate exercises; this lab does neither.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [concepts/](concepts) | Architecture, images/builds, networking/storage and registries |
| [exercises/README.md](exercises/README.md) | Question/answer stations, quick recall, capstone and personal progress template |
| [exercises/extra-basics.md](exercises/extra-basics.md) | 20 unscored, explanation-only questions on extra basics (not part of the 100 points) |
| [labs/README.md](labs/README.md) | Owned CLI/Compose HTTP, network and persistence exercise |
| [reference/](reference) | Commands, security, daemon operations and dated compatibility |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
