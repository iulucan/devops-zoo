# Networking and storage

## Ports and names

`EXPOSE 8000` is metadata. `-p 127.0.0.1:8080:8000` forwards host loopback 8080
to container 8000. Binding only to loopback avoids publishing the lab on every
host interface. `-p 127.0.0.1::8000` asks Docker to allocate a host port; inspect
it using `docker port CONTAINER 8000/tcp`. The app must listen on `0.0.0.0`
inside its container, not only its own loopback.
[Publishing ports](https://docs.docker.com/get-started/docker-concepts/running-containers/publishing-ports/).

On a user-defined bridge, containers can resolve network aliases/container
names through Docker DNS. Inside the probe, `http://web:8000` refers to the
app; `localhost` refers to the probe itself. The default bridge has different
name-resolution behavior. This exercise does not need `--link`, host networking
or fixed container IPs.
[Bridge network docs](https://docs.docker.com/engine/network/drivers/bridge/).

```bash
docker network ls
docker network inspect NETWORK
docker port CONTAINER
docker exec CONTAINER python -c "import socket; print(socket.gethostbyname('web'))"
```

Bridge networks are local to a daemon. Compose's service-name DNS is for
containers sharing its network; your host browser usually uses the published
loopback address instead.

## Where does a file live?

| Storage | Lifetime / use |
| --- | --- |
| Image layer | Image content; shared read-only layers |
| Container writable layer | Tied to that container; lost on removal |
| Named volume | Daemon-managed data; persists after a container is removed |
| Bind mount | A particular path on the daemon host; useful for fixtures/source |
| tmpfs | Memory-backed temporary filesystem on supported Linux setups |

An empty named volume normally receives the image's pre-existing content at
the mount point. A nonempty mounted volume hides the image's files there.
The lab uses this behavior to seed `/data/message.txt` with a non-root owner.
Recreating the container preserves the modified volume file; removing the
volume deletes that persistent data. A volume is not a backup.
[Volumes](https://docs.docker.com/engine/storage/volumes/).

For bind mounts, prefer explicit `--mount type=bind,src=...,dst=...,readonly`
when supplying a fixture. A missing source should be investigated rather than
silently replaced by a directory. A remote daemon needs the source on its host;
Desktop mediates host-file sharing. Read-only protects the mounted data from
container writes, while an ordinary bind mount is writable by default.
[Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/).

```bash
docker volume ls
docker volume inspect VOLUME
docker inspect CONTAINER --format '{{json .Mounts}}'
docker system df
```

Use `--read-only` for the container root filesystem and explicitly provide the
writable mounts the app needs. This lab uses `/data` for persistent data and
`/tmp` as tmpfs. Cleanup removes only this run's resources; it leaves existing
images and build cache alone apart from removing its own image tag.
