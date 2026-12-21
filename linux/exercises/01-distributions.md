# 01 · Kernel and distributions

[← Workbook](README.md) · [Station map](README.md#station-map) · [Next →](02-terminal-and-paths.md)

> **Goal:** Identify the environment before choosing commands.

[Read the lesson first](../topics/01-distributions.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-01.1 · Are Ubuntu, Debian, Bash and the Linux kernel the same thing?

<details>
<summary>Reveal answer and reasoning</summary>

The kernel manages processes, memory and devices. Debian and Ubuntu distribute a kernel plus user-space packages and policies. Bash is one shell that can run on Linux and other operating systems.

</details>

### LNX-01.2 · What do `uname -s` and `cat /etc/os-release` tell you?

<details>
<summary>Reveal answer and reasoning</summary>

`uname -s` identifies the kernel family. The release file describes the distribution user space. A Linux container can report Debian while sharing a host kernel built for another environment.

</details>

### LNX-01.3 · Does `bash --version` on macOS prove a Linux lab was executed?

<details>
<summary>Reveal answer and reasoning</summary>

No. Bash also runs on macOS, where many utilities are BSD implementations. This workbook targets Bash and GNU tools on Ubuntu/Debian Linux.

</details>

### LNX-01.4 · Why can a minimal container fail to run `systemctl` even though `uname -s` says Linux?

<details>
<summary>Reveal answer and reasoning</summary>

A Linux kernel does not imply a booted systemd service manager. Minimal containers commonly run an application directly; use a disposable booted VM for host service practice.

</details>

### LNX-01.5 · Should you paste a distribution upgrade command from an old tutorial?

<details>
<summary>Reveal answer and reasoning</summary>

First check the installed release, supported upgrade path and current distribution documentation. Package names, repositories and release support change; an upgrade is a separate administrative change.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
uname -s
cat /etc/os-release
bash --version | head -n 1
stat --version | head -n 1
)
```

<details>
<summary>Compare your observation</summary>

Record the kernel family, distribution ID/version and whether stat is GNU. In a container these identify different layers; no particular host kernel version is required.

</details>

## Tip / trick

Keep distribution identity separate from kernel identity when reading a CI log.

## Record and continue

Record question scores in order for station **01**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.freedesktop.org/software/systemd/man/latest/os-release.html) · [Project commands](../reference/commands.md)

[← Workbook](README.md) · [Next →](02-terminal-and-paths.md)
