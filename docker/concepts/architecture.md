# Architecture and vocabulary

| Term | Meaning |
| --- | --- |
| Image | Packaged filesystem layers plus runtime metadata; source for containers |
| Container | An instance of an image, with a process, writable layer and runtime settings |
| Dockerfile | Build instructions; not the running container |
| Build context | Files made available to a build, filtered by `.dockerignore` |
| Registry / repository | Image distribution service / named collection of image references |
| Docker CLI | `docker`: client sending requests to the selected Engine endpoint |
| Docker Engine | Container-management platform exposing the Engine API |
| Docker daemon | `dockerd`: long-running server managing Docker objects |
| Docker Desktop | Desktop application bundling tooling and a managed environment for containers |
| Docker Hub | Hosted registry service; distinct from your local image cache |

A CLI can exist while the daemon is stopped, or connect to a remote daemon.
`docker --version` proves only client installation. `docker version` shows
client/server details; `docker info` checks the selected server.
[Official architecture](https://docs.docker.com/get-started/docker-overview/).

```mermaid
flowchart LR
  CLI[Docker CLI] --> API[Engine API / dockerd]
  API --> CD[containerd]
  CD --> OCI[OCI runtime such as runc]
  OCI --> PROC[Container processes]
  API <--> REG[Registry such as Docker Hub]
```

`containerd` handles lower-level container/image lifecycle. An OCI runtime such
as `runc` creates the isolated process environment. Do not interchange these
names with `dockerd`. See [containerd's architecture](https://containerd.io/docs/).
Linux containers share the host Linux kernel; they do not each boot a full guest
OS. Namespaces separate views; cgroups account for and limit resources. Isolation
is not an absolute security boundary. On macOS, Linux containers use a Linux VM;
macOS host paths and the VM's paths are different environments.
[Docker Desktop VM details](https://docs.docker.com/desktop/troubleshoot-and-support/faqs/general/).

## Desktop, Linux Engine and contexts

Desktop is convenient for local work; Linux servers can run Engine without a
Desktop GUI. Follow supported-platform installation instructions. Desktop's
licensing and OS support have their own requirements; check the current
[Mac installation page](https://docs.docker.com/desktop/setup/install/mac-install/)
and [subscription terms](https://docs.docker.com/subscription/desktop-license/).
This project does not change your daemon, context or Desktop settings.

```bash
docker context ls
docker context show
docker context inspect
docker version
docker info
```

Inspect before switching contexts: containers, images, volumes and published
ports belong to the selected daemon. `DOCKER_HOST` / `DOCKER_CONTEXT` can affect
selection. A remote daemon resolves bind-mount paths on its own host.
[Context documentation](https://docs.docker.com/engine/manage-resources/contexts/).

## Docker and Kubernetes

A typical Kubernetes node uses kubelet → CRI → containerd or CRI-O → OCI runtime.
Docker Engine needs a CRI adapter such as `cri-dockerd` when used as that node
runtime. You can still develop/build Docker images locally for a Kubernetes
cluster using containerd. Docker Desktop's local Kubernetes is another setup;
removing Kubernetes' in-tree dockershim did not remove Desktop.
See the [dated compatibility notes](../reference/current-status.md).
