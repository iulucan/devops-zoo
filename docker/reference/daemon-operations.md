# Docker daemon and Desktop operations

`dockerd` is the daemon process; `docker` is its client. On a Linux server
installed with Engine/systemd, start troubleshooting with read-only diagnostics:

```bash
docker context show
docker version
docker info
systemctl status docker --no-pager
journalctl -u docker --since '15 minutes ago' --no-pager
```

These service commands are Linux/systemd examples, not Docker Desktop commands.
For a rootless systemd setup, inspect the user service with `systemctl --user`.
On macOS, start/check the Docker Desktop application and wait until Engine is
ready; installing only the CLI does not provide a running Linux daemon.
[Daemon overview](https://docs.docker.com/engine/daemon/).

Engine's regular Linux config normally uses `/etc/docker/daemon.json`; rootless
mode normally uses `~/.config/docker/daemon.json` (or `XDG_CONFIG_HOME`). Desktop
has its own settings/Engine configuration UI. Do not overwrite one environment's
configuration with a snippet intended for another.
[Official configuration locations](https://docs.docker.com/engine/daemon/).

For example, a disposable Linux configuration proposal might contain:

```json
{
  "log-driver": "json-file",
  "log-opts": {"max-size": "10m", "max-file": "3"}
}
```

Save a proposal to a separate file and validate it on the target installation:
`dockerd --validate --config-file ./daemon.example.json`. This validates options;
it does not apply the configuration. Duplicate settings in service flags and
JSON can prevent daemon startup. Review existing configuration, expected
container effects and an explicit restart/rollback plan before real changes.
[Daemon options](https://docs.docker.com/reference/cli/dockerd/).

An unauthenticated TCP API is not a convenience endpoint to enable for this lab.
Use an appropriate authenticated SSH/TLS context for a separately authorized
remote daemon. Access to the socket and membership of the Docker group can grant
extensive host privileges; do not solve permissions with `chmod 666`.
[Daemon access security](https://docs.docker.com/engine/security/).

The current project only reads version/context information and manages its own
lab objects. No service restart, daemon-config change or Desktop installation
was performed or tested by this implementation.
