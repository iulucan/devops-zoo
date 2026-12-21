# Services, logs and schedules

A healthy service has more evidence than an existing PID. A useful order is:
unit definition → current state/exit → recent journal → actual socket →
application health/version → downstream dependencies.

```bash
# Reference commands for your own booted systemd VM; replace UNIT.
systemctl show UNIT -p ActiveState -p SubState -p Result -p ExecMainStatus
systemctl status UNIT --no-pager
systemctl cat UNIT
journalctl -u UNIT --since '15 minutes ago' --no-pager
journalctl -u UNIT -b -p warning --no-pager
```

`daemon-reload` rereads changed unit definitions; `reload UNIT` asks an application
with reload support to reload its own config. `restart UNIT` starts a new process
lifecycle. Enabling a unit changes activation configuration; it does not prove
it is active or ready. A systemd `Type=exec` start proves successful execution,
not an application-specific readiness condition; `Type=notify` needs actual
notification support. Bound restart behavior; avoid an endless restart storm.
[Service options](https://manpages.ubuntu.com/manpages/noble/man5/systemd.service.5.html).

Use explicit working directories/environment and an appropriate identity.
`DynamicUser=yes`, `NoNewPrivileges=yes`, `ProtectSystem=strict` and related
settings have concrete filesystem/runtime effects; validate them against what
the application needs. They do not replace credential handling or an application
security review. The lab's oneshot service uses `/usr/bin/true` solely to verify
unit syntax; it is not a deployment configuration for the HTTP fixture.
[Execution environment](https://manpages.ubuntu.com/manpages/noble/man5/systemd.exec.5.html).

## Offline examples actually checked by CI

```bash
systemd-analyze --man=no verify \
  linux/devops/examples/linux-devops-fixture.service \
  linux/devops/examples/linux-devops-fixture.timer
```

No files are copied into system unit paths, no dynamic user is created and no
unit/timer is started by this command. Validation does not prove a successful
service start, sandbox enforcement, journal ingestion or timer activation.
[Analyze/verify](https://manpages.ubuntu.com/manpages/noble/man1/systemd-analyze.1.html).

The timer pairs with its named service. `OnCalendar=hourly` uses a calendar
schedule; `Persistent=true` can catch up a missed calendar activation after an
inactive interval. `RandomizedDelaySec` spreads starts. These settings do not
establish exactly-once execution or replace a cooperative overlap lock.
On a real VM, inspect `systemctl list-timers --all` and the service's journal.
Cron has a smaller environment than an interactive terminal: use explicit PATH,
working directory, logging and time budgets for any separately scoped cron job.
[Timer options](https://manpages.ubuntu.com/manpages/noble/man5/systemd.timer.5.html).
