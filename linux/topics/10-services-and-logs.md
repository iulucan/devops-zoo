# Service and log inspection

A running process is not automatically a supervised service. Many Ubuntu/Debian
VM/server installations use systemd as the system/service manager. Its units
can represent services, timers, sockets and other resources.

On a booted systemd VM, start with inspection:

```bash
systemctl --failed --no-pager
systemctl list-units --type=service --state=running --no-pager
systemctl status UNIT --no-pager
systemctl is-active UNIT
systemctl is-enabled UNIT
systemctl cat UNIT
journalctl -u UNIT --since '15 minutes ago' --no-pager
journalctl -b -p warning --no-pager
```

Replace `UNIT` with an actual unit on your own VM. `active` describes current
runtime state; `enabled` describes activation configuration, not current health.
`systemctl status` can return a nonzero exit for an inactive/failed service;
do not treat every nonzero status as an unavailable command.
[systemctl reference](https://manpages.ubuntu.com/manpages/noble/man1/systemctl.1.html).

Journal access depends on privileges/groups and installation. `journalctl -b`
limits to the current boot; `-u` filters by unit. Ordinary file logs may also
exist under `/var/log`; use `tail -n 50 FILE` and `less FILE` for a first look.
Do not assume every application writes both journal and file logs. Redact
credentials and personal data before sharing diagnostics.
[journalctl reference](https://manpages.ubuntu.com/manpages/noble/man1/journalctl.1.html).

Starting/stopping/restarting, enabling units, editing unit files, daemon reloads,
cron/timers and automated service checks belong to later practice. The container
lab here is intentionally a plain Bash process, not a booted systemd environment.
A message saying the system was not booted with systemd is expected in many
minimal containers and does not establish a host-service defect.
