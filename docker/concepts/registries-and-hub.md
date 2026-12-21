# Docker Hub and registries

Docker Hub hosts image repositories. Pulling downloads image content to the
selected daemon; building/tagging locally does not upload anything. For example,
`python:3.14-slim` uses the Docker Official Image namespace on Docker Hub.
Official/Verified Publisher badges help establish the publisher; still review
image documentation, supported platforms, update activity and vulnerabilities.
[Trusted image sources](https://docs.docker.com/docker-hub/image-library/trusted-content/).

| Identifier | What it means |
| --- | --- |
| `iulucan/docker-foundations` | Namespace/repository example, not a local directory |
| `:0.1.0` | Release tag; immutable only if registry policy or workflow enforces it |
| `:latest` | Ordinary mutable tag, not automatic proof of newest/safest |
| `@sha256:...` | Exact content digest; updates require selecting a new digest |
| Local image ID | Config/content identifier; not interchangeable with an index digest |

```bash
# Read-only inspection: no publication or running daemon required for imagetools.
docker buildx imagetools inspect python:3.14-slim
# Local tag creation only, after building the manual lab image:
docker tag docker-foundations:lab iulucan/docker-foundations:0.1.0
docker image ls iulucan/docker-foundations
```

## Optional publication exercise

The commands below are reference only; this implementation does not log in,
create a Hub repository or push. Verify account ownership and visibility before
publishing. The namespace is an example; this GitHub account does not establish
that the same Docker Hub namespace belongs to you.

```bash
# Once the intended Docker Hub namespace is verified:
# docker login --username VERIFIED_HUB_USERNAME
# docker tag docker-foundations:lab VERIFIED_HUB_NAMESPACE/docker-foundations:0.1.0
# docker push VERIFIED_HUB_NAMESPACE/docker-foundations:0.1.0
# docker logout
```

Use interactive login or a scoped access token via `--password-stdin` in an
authorized automation workflow; never embed credentials in commands, Dockerfiles
or Git. Use a credential helper rather than assuming the Docker config file
is encrypted. Check current [Hub usage limits](https://docs.docker.com/docker-hub/usage/)
instead of memorizing quotas that may change. Authentication failures, pull
limits and an absent tag need different fixes.
[Login reference](https://docs.docker.com/reference/cli/docker/login/).

After a permitted push, inspect the remote digest and pull by that digest in a
fresh environment before calling it verified. Digest matching establishes
content identity, not independent publisher trust or absence of vulnerabilities.
[Push workflow](https://docs.docker.com/docker-hub/repos/manage/hub-images/push/).
For a local registry exercise see [Registry practice](../README.md);
its local-only older registry setup is separate from this new runtime lab.
