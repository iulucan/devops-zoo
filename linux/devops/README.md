# Linux for DevOps: operations block

Continue after [general Linux fundamentals](../README.md). Learn repeatable
operations and diagnosis through one bounded local publication/health/rollback
exercise and practical references. No remote server or production account is needed.

| Read | Focus |
| --- | --- |
| [Reliable Bash](guides/automation.md) | Inputs, exit contracts, traps, locks, time limits and secrets |
| [Release and rollback](guides/releases.md) | Staging, immutable versions, atomic pointer and readiness |
| [Services, logs and schedules](guides/services.md) | systemd state, journal, timers and offline validation |
| [SSH operations](guides/ssh.md) | Client config, identity, host keys and bounded automation |
| [Layered diagnostics](guides/diagnostics.md) | Processes, CPU/memory, storage, sockets, DNS/TLS/HTTP |
| [Incident and command quick reference](guides/runbook.md) | Observe → isolate → recover → verify |

## Run the lab

On a disposable **Ubuntu 24.04 Linux** environment, as a non-root user, from the
repository root:

```bash
python3 linux/devops/lab/verify_operations.py
```

Required existing tools: Bash, GNU coreutils (including timeout/mv), util-linux
flock, Python 3.10+, OpenSSH client, iproute2 ss, procps ps and systemd-analyze.
The script does not install them. Linux CI uses the Ubuntu 24.04 hosted runner;
macOS is rejected before temporary deployment/process creation. Docker is not
needed for this new lab. The separate general Linux matrix still tests its own
Ubuntu/Debian shell exercise; it is not Debian validation of this operations lab.

The verifier creates an owned `/tmp/devops-linuxops.*` root and publishes a
Python HTTP fixture into `releases/vN`. It checks immutable contents, a genuine
unchanged rerun, invalid/unowned targets, actual lock contention and syntax
failure cleanup. It starts only its own loopback processes, checks v1/v2,
rejects a wrong version despite HTTP 200, observes unhealthy v3 and explicitly
rolls back to v2, restarts the fixture and verifies recovered HTTP. It also
checks timeout exit 124, local process/listener/resource inspection, offline
SSH policy, service/timer validation and final child/directory cleanup.

Outcome logs and `summary.json` go under ignored `.lab-output/linux-devops/`.
CI independently checks the summary against unique named PASS outcomes and
retains only this nonsecret evidence for seven days. Payloads, release contents,
SSH keys and home directories are not uploaded. The HTTP fixture and offline
configs contain no credentials; read and sanitize logs before reusing these
patterns with real applications.

## Boundaries of the exercise

`release.sh` publishes files and changes a symlink; it does not reload a running
process. The **verifier** stops/starts its owned HTTP fixture and invokes the
explicit rollback after a failed health check. There is no automatic production
deployment, database migration or traffic switch. Offline SSH/systemd checks do
not prove authentication, running services, security enforcement or a fired timer.
No sudo, host package/account/config changes, system-unit activation or external
SSH connection occurs. Use separately scoped VM/remote exercises for those.

Official references were checked **2026-11-05**. Commands and semantics depend
on tool/distribution versions; this block records what its actual CI validates.
