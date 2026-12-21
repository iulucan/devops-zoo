# 01 · Architecture and vocabulary

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Separate the client, daemon, image, container and registry.
>
> **Round:** D00-01.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-01.1 · Image or container?

A teammate says: “I built a container, so it is now running.” What two operations are being confused?

<details>
<summary>Reveal answer and reasoning</summary>

A build produces an **image**. A run creates and starts a **container** from an image. A successful build alone creates no running application. An image can create many containers with different runtime settings.

</details>

### D00-01.2 · CLI installed, server unavailable

You see a client version from `docker --version`, but the server part of `docker version` fails. Is the application image necessarily broken?

<details>
<summary>Reveal answer and reasoning</summary>

No. First inspect the selected Engine endpoint and daemon availability. A client binary can be installed while its server is stopped, inaccessible or remote. Diagnose the client/server connection before rebuilding an image.

</details>

### D00-01.3 · Engine, Desktop or Hub?

Match these jobs: manage containers, provide a desktop development environment, and distribute images.

<details>
<summary>Reveal answer and reasoning</summary>

**Engine/daemon:** manage Docker objects and expose the API. **Desktop:** package development tooling and a managed container environment. **Hub:** host image repositories. A Hub account is not needed merely to inspect a local image or read this workbook.

</details>

### D00-01.4 · Which kernel?

Does every Linux container boot its own Linux kernel? What changes on a macOS laptop?

<details>
<summary>Reveal answer and reasoning</summary>

Linux containers normally share the kernel of their Linux host. Docker Desktop uses a Linux VM on macOS, so the containers share that VM’s kernel. A container filesystem is not a complete independently booted VM.

</details>

### D00-01.5 · Whose files?

Your CLI selects a remote daemon. A bind mount refers to `/work/fixture`. Which machine must have that path?

<details>
<summary>Reveal answer and reasoning</summary>

The daemon host resolves the bind source. A path on the CLI machine is not automatically a path on a remote server. This workbook’s manual exercises assume an owned **local Linux-container Engine**; inspect context/environment selection before proceeding.

</details>

## Mini challenge

Read these commands before running them; they do not switch contexts:

```bash
docker context show
docker context inspect
docker version
```

<details>
<summary>Compare your observation and cleanup</summary>

Identify the client, selected endpoint and server availability. A server connection failure is a useful diagnostic result, not a reason to edit a Dockerfile. Do not include endpoint credentials or full personal configuration in your progress note.

</details>

> [!TIP]
> Use the client/server distinction as your first troubleshooting branch. Desktop, dockerd, containerd and Hub solve different problems.

## Read further

- [Architecture notes](../concepts/architecture.md)
- [Docker architecture](https://docs.docker.com/get-started/docker-overview/)
- [Contexts](https://docs.docker.com/engine/manage-resources/contexts/)

---

[Practice studio](README.md) · [02 →](02-lifecycle.md)
