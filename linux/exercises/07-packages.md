# 07 · Packages and updates

[← Previous](06-processes.md) · [Station map](README.md#station-map) · [Next →](08-networking.md)

> **Goal:** Distinguish metadata, installation and release upgrades.

[Read the lesson first](../topics/07-package-management.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-07.1 · Does `apt update` upgrade installed packages?

<details>
<summary>Reveal answer and reasoning</summary>

It refreshes package index metadata from configured repositories. It does not itself upgrade installed packages. It is a privileged/network operation and is not part of these read-only drills.

</details>

### LNX-07.2 · How do dpkg and APT differ?

<details>
<summary>Reveal answer and reasoning</summary>

dpkg manages Debian package files and installed package state. APT resolves repository candidates and dependencies and coordinates package operations using lower-level tools.

</details>

### LNX-07.3 · Which commands inspect the installed Bash package without installing anything?

<details>
<summary>Reveal answer and reasoning</summary>

`dpkg-query -W bash` reads installed package data. `apt-cache policy bash` shows installed/candidate information from local metadata; stale or missing indexes limit the candidate information.

</details>

### LNX-07.4 · Should an automation script parse the interactive output of apt?

<details>
<summary>Reveal answer and reasoning</summary>

Use the documented scripting interfaces, such as apt-get for package operations and explicit dpkg-query formats for installed state. apt is primarily an interactive interface and its output may change.

</details>

### LNX-07.5 · Is `apt upgrade` interchangeable with a supported Ubuntu release upgrade?

<details>
<summary>Reveal answer and reasoning</summary>

No. Updating packages within configured repositories differs from moving to another distribution release. Follow the distribution upgrade documentation and review repositories/backups before such a change.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
dpkg-query -W -f='${Package} ${Version} ${db:Status-Status}\n' bash
apt-cache policy bash
dpkg-query -L bash | head -n 8
)
```

<details>
<summary>Compare your observation</summary>

Bash should be installed. Record its actual version; the workbook does not assume a specific candidate version or refresh the network indexes.

</details>

## Tip / trick

Review candidate origins before installing. Do not add an arbitrary repository just to make an old tutorial command succeed.

## Record and continue

Record question scores in order for station **07**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.debian.org/doc/manuals/debian-reference/ch02.en.html) · [Project commands](../reference/commands.md)

[← Previous](06-processes.md) · [Next →](08-networking.md)
