# Docker practice studio

![Docker practice studio: predict, experiment, then explain](assets/practice-studio.svg)

[Project guide](../README.md) · [Quick round](quick-check.md) ·
[Capstone](capstone.md) · [Progress sheet](progress-template.md)

Track your own scores, actual practice and session history in
**[My Learning Progress](../../docs/progress/README.md)**.

**50 core questions · 10 stations · explained answers · practical mini challenges**

Try the question before opening its answer. Each station combines vocabulary,
code interpretation, a small challenge and a practical tip. Questions can be
studied without Docker; run the command challenges only after shared setup.

## Choose a route

| Route | Start | Finish with |
| --- | --- | --- |
| Quick recall | [Ten short scenarios](quick-check.md) | Pick the two weakest stations |
| Guided practice | Station 01 below; continue at your own pace | Explain each answer before revealing it |
| Practical check | [Capstone: healthy inside, broken outside](capstone.md) | Exact HTTP, persistence and owned cleanup evidence |

## Station map

| Station | Open the question page | Focus |
| --- | --- | --- |
| 01 | [Architecture and vocabulary](01-architecture.md) | CLI, daemon, Engine/Desktop/Hub, kernel and contexts |
| 02 | [Container lifecycle](02-lifecycle.md) | run/start/stop/remove, exit and health |
| 03 | [Images and cache](03-images-and-cache.md) | Tags/digests, build context and cache decisions |
| 04 | [Dockerfile reasoning](04-dockerfiles.md) | Instructions, defaults, user and credentials |
| 05 | [Networking](05-networking.md) | Host/container ports, caller perspective and DNS |
| 06 | [Storage](06-storage.md) | Writable layer, volumes, bind mounts and tmpfs |
| 07 | [Compose](07-compose.md) | Service graph, readiness, profiles and cleanup |
| 08 | [Registries](08-registries.md) | Local tags versus publication and content identity |
| 09 | [Security](09-security.md) | UID/rootless, read-only root, mounts and secrets |
| 10 | [Troubleshooting](10-troubleshooting.md) | Evidence-first diagnosis and older tutorials |

## How to use an answer

1. Predict the behavior or write the command in your own words.
2. Open **Reveal answer and reasoning**. Compare the explanation, not just a keyword.
3. For a mini challenge, inspect the actual result before opening its comparison.
4. Record one observation and one misconception in your own progress note.
5. Clean up the exercise's resources before moving on.

<details>
<summary>Self-assessment rubric · 0–2 points per core question</summary>

| Points | What you can do |
| --- | --- |
| 0 | You need the explanation to identify the concept/effect |
| 1 | You get the main result but miss an important condition or reason |
| 2 | You predict correctly and explain why without reading the answer first |

Five questions per station give up to **10 points**; ten stations give up to
**100 points**. Use your weakest topics to choose the next practice session.
A practical task is recorded separately as **not run / observed / reproduced**;
a quiz score does not imply that you executed a Docker exercise.

</details>

## Shared setup

**Skip this section for the question-only route.** For command challenges, use a
Bash shell, an owned local Linux-container Docker Engine, Buildx/Compose and the
repository root. Inspect the context and any `DOCKER_HOST`/`DOCKER_CONTEXT`
overrides before continuing. Resolve an unintended remote endpoint first;
this workbook does not switch contexts or configure your daemon.

```bash
# Run from the devops-zoo repository root in one dedicated Bash session.
test -f docker/labs/web/Dockerfile
docker context show
docker version
docker compose version
export DOCKER_PRACTICE_ID="docker00-$(date +%s)-$$"
export DOCKER_PRACTICE_IMAGE="$DOCKER_PRACTICE_ID:lab"
docker build --pull -t "$DOCKER_PRACTICE_IMAGE" docker/labs/web
```

Keep the exported values in that session. They give the manual exercises a fresh
resource prefix and local image tag. The existing digest-pinned Python fixture
uses UID/GID 10001, HTTP port 8000 and `/data/message.txt`. A network download may
be needed to build it. No Hub account, registry push or cloud resource is needed.

## Cleanup map

Each challenge contains its own cleanup; inspect exact names if you interrupt one.
These objects belong to the prefix you just created, not to a shared application.

| Challenge | Owned resources / cleanup |
| --- | --- |
| Lifecycle | `$DOCKER_PRACTICE_ID-life`; remove that container |
| Networking | `$DOCKER_PRACTICE_ID-web` and `-net`; remove container, then network |
| Storage | `$DOCKER_PRACTICE_ID-data`; remove the volume after the one-off containers exit |
| Compose | Project `$DOCKER_PRACTICE_ID`; use its exact `-p`/`-f` values with down |
| Registries | `$DOCKER_PRACTICE_ID:candidate`; remove that local tag |
| Capstone | `$DOCKER_PRACTICE_ID-cap` and `-cap-data`; follow its cleanup section |

After all resources using the practice image have been removed:

```bash
: "${DOCKER_PRACTICE_IMAGE:?Use the same shared-setup session}"
docker image rm "$DOCKER_PRACTICE_IMAGE"
unset DOCKER_PRACTICE_IMAGE DOCKER_PRACTICE_ID
```

No global prune is needed. Copy the [progress template](progress-template.md)
into a local ignored note or a practice issue if you want persistent checkboxes;
this README does not automatically save a personal score.

## Existing verified lab versus manual practice

The [existing lab driver](../labs/README.md) checks actual CLI/Compose behavior,
HTTP, DNS, writable restrictions, persistence and cleanup in CI. The workbook's
new drills and quiz scores are manual learning activities; they are not silently
executed or automatically graded by opening a page. Track authored material,
CI implementation evidence and your own repetition separately.

For basic subjects the ten stations do not ask about (multi-stage builds,
`.dockerignore`, restart policies, memory limits, `docker cp`, env files, network
modes, log rotation), see the unscored
[extra basic questions](extra-basics.md). They are outside the fifty scored
questions and the progress records.

Compatibility answers were reviewed against the linked official sources on
**2026-11-07**. Use the installed versions and official release notes when old
tutorial advice differs. Each station links its relevant source and project guide.
