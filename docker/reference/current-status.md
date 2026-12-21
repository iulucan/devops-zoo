# Current status and older tutorials

Checked **2026-11-01** against the linked official documentation. A component
can be deprecated (still present but being phased out), removed (unavailable
in a specified release), or simply an alternative. Always check the version
you actually run with `docker version`, `docker compose version` and your
Kubernetes server version. This is a dated reference, not an auto-updating feed.

## Kubernetes did not remove Docker images

Kubernetes deprecated its built-in dockershim integration in 1.20 and removed
it in **1.24**. Docker Engine does not implement CRI directly; nodes using it
need an adapter such as **cri-dockerd**, or a different CRI runtime such as
containerd/CRI-O. Docker-built compatible images still run on those runtimes.
Docker Engine and `dockerd` remain usable, including for local development.
See the [Kubernetes FAQ](https://kubernetes.io/blog/2022/02/17/dockershim-faq/)
and [current runtime guide](https://kubernetes.io/docs/setup/production-environment/container-runtimes/).

```mermaid
flowchart LR
  K[kubelet] --> C[CRI]
  C --> D[containerd / CRI-O]
  C --> A[cri-dockerd adapter]
  A --> E[Docker Engine]
```

For an actual migration, inspect node runtime versions, privileged agents,
Docker socket dependencies and runtime-specific monitoring. Coordinate changes
through the cluster's supported upgrade procedure; this project performs no
node migration. [Migration impact checklist](https://kubernetes.io/docs/tasks/administer-cluster/migrating-from-dockershim/check-if-dockershim-removal-affects-you).

## Replace the old pattern deliberately

| Older tutorial / component | Status checked | Current approach |
| --- | --- | --- |
| Kubernetes in-tree dockershim | Removed in Kubernetes 1.24 | A supported CRI runtime; adapter for Engine when needed |
| Docker Engine / `dockerd` | Still in use; not removed by dockershim changes | Use supported Engine/platform releases |
| Compose v1 Python implementation | Retired | Current Compose plugin: `docker compose` |
| Compose file `version: '3.8'` | Top-level `version` is obsolete/informational | Use current Compose Specification without this field |
| Legacy Linux builder / fallback | Deprecated since Engine 23.0 | Install Buildx; use BuildKit |
| Dockerfile `MAINTAINER` | Deprecated | Metadata via `LABEL` |
| Dockerfile `ENV KEY value` | Deprecated syntax | `ENV KEY=value` |
| Image manifest v2 schema 1 | Support removed in Engine 28.2 | Rebuild/use current OCI or schema 2 images |
| `docker daemon` subcommand | Removed in Engine 17.12 | Daemon binary is `dockerd`; use the platform service manager |
| Docker Toolbox / Docker Machine | Retired legacy products | Supported Desktop or Engine installation |

Sources: [Engine deprecations](https://docs.docker.com/engine/deprecated/),
[retired products](https://docs.docker.com/retired/),
[Compose history](https://docs.docker.com/compose/intro/history/),
[Compose version field](https://docs.docker.com/reference/compose-file/version-and-name/).
A `docker-compose` executable name alone may be a compatibility wrapper: inspect
its version before concluding it is the retired v1 implementation.

## Changes that are not a retirement

The containerd image store is the default for **fresh Docker Engine 29+ installs**;
upgraded installations can retain the classic store. Do not infer the backend
from Engine version alone or confuse this store with Kubernetes CRI integration.
Inspect `docker info` and follow the [image-store guide](https://docs.docker.com/engine/storage/containerd/)
before changing a real daemon. Existing image visibility/storage can differ
between stores; this project does not switch them.

Classic standalone Swarm and Docker Engine's Swarm mode are different products.
Do not interpret retired Classic Swarm as proof that all Swarm mode is gone.
Use the [retired-products page](https://docs.docker.com/retired/) and
[current Swarm-mode docs](https://docs.docker.com/engine/swarm/) for context.

## Keep this page current

When updating a pin or statement, record the date, official source, affected
version and replacement; distinguish deprecation from removal. Test this lab
on the target Engine/Compose versions, review retained evidence and open a
focused PR. Do not silently rewrite an old runtime result as newly tested.
