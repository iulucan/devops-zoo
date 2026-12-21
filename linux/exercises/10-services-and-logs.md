# 10 · Services, logs and diagnosis

[← Previous](09-storage.md) · [Station map](README.md#station-map) · [Capstone →](capstone.md)

> **Goal:** Choose an inspection step from the evidence.

[Read the lesson first](../topics/10-services-and-logs.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-10.1 · Does enabled mean a systemd service is currently healthy?

<details>
<summary>Reveal answer and reasoning</summary>

No. Enablement describes activation configuration. Runtime active state is separate, and even an active process may return an unhealthy application response.

</details>

### LNX-10.2 · What is the effect of `journalctl -u example.service --since "15 minutes ago" --no-pager`?

<details>
<summary>Reveal answer and reasoning</summary>

It filters accessible journal entries by unit and time interval. Visibility depends on permissions and journal retention; no entries does not prove the service produced no errors.

</details>

### LNX-10.3 · Why inspect status and logs before restarting a failing service?

<details>
<summary>Reveal answer and reasoning</summary>

A restart can remove useful transient evidence and briefly hide a recurring cause. Collect the failure state, recent changes and relevant logs before deciding on a repair.

</details>

### LNX-10.4 · Why can `systemctl status UNIT` return nonzero without the command being broken?

<details>
<summary>Reveal answer and reasoning</summary>

Inactive or failed unit states can produce nonzero status. Treat the returned state and output as evidence; distinguish them from an unavailable service manager or invalid invocation.

</details>

### LNX-10.5 · What evidence should a useful troubleshooting note contain?

<details>
<summary>Reveal answer and reasoning</summary>

The expected result, actual result, exact bounded command and exit status, relevant nonsecret log lines, the smallest repair and a repeat verification. Redact credentials and personal data.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
printf 'INFO release=v1\nERROR config missing\nINFO retry scheduled\n' > service.log
tail -n 3 service.log
grep -n -F ERROR service.log
printf 'container-style exercise: no systemd manager required\n'
)
```

<details>
<summary>Compare your observation</summary>

The supplied synthetic file has an ERROR at line 2. This demonstrates filtering only; it is not a real service restart, journal capture or health check.

</details>

## Tip / trick

For a booted owned VM use read-only `systemctl --failed --no-pager` and a real chosen unit. If no systemd manager exists, use the process/application logs for that environment.

## Record and continue

Record question scores in order for station **10**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) · [Project commands](../reference/commands.md)

[← Previous](09-storage.md) · [Capstone →](capstone.md)
