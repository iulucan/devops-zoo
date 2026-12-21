# 05 · Users, permissions and umask

[← Previous](04-text-and-pipelines.md) · [Station map](README.md#station-map) · [Next →](06-processes.md)

> **Goal:** Explain access instead of reaching for chmod 777.

[Read the lesson first](../topics/05-users-and-permissions.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-05.1 · What does `chmod 640 report.txt` grant?

<details>
<summary>Reveal answer and reasoning</summary>

The owner gets read/write, the owning group read, and other users no access. Directory traversal and ACLs may also affect whether someone can reach the file.

</details>

### LNX-05.2 · How does execute permission differ on a directory and an ordinary file?

<details>
<summary>Reveal answer and reasoning</summary>

On a directory it permits search/traversal of known entries. Directory read permission lists names. On a regular file, execute permission participates in whether the file can be executed.

</details>

### LNX-05.3 · With umask 077, what modes normally result from creating a file and a directory?

<details>
<summary>Reveal answer and reasoning</summary>

For tools requesting the usual base modes 666 and 777, the results are 600 and 700. umask removes requested permission bits; it does not add execute permission to a normal new file or change existing files.

</details>

### LNX-05.4 · Does a read-only file prevent its owner from deleting the filename?

<details>
<summary>Reveal answer and reasoning</summary>

Not necessarily. Removing a directory entry depends mainly on parent directory write/search permissions and restrictions such as the sticky bit. File write permission controls changing file contents.

</details>

### LNX-05.5 · Why test a denied write as a non-root user?

<details>
<summary>Reveal answer and reasoning</summary>

Privileged processes can bypass ordinary discretionary access checks. A test running as root may succeed despite a mode that denies an ordinary user; inspect identity and actual outcome.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
test "$(id -u)" -ne 0 || { printf 'Use a non-root user\n' >&2; exit 1; }
umask 077
printf 'private\n' > private.txt
mkdir private-dir
stat -c '%a %n' private.txt private-dir
chmod 400 private.txt
if (printf 'unexpected\n' >> private.txt) 2>error.txt; then exit 1; fi
cat private.txt
test -s error.txt
)
```

<details>
<summary>Compare your observation</summary>

Modes are 600 and 700 before chmod. The append fails and the contents remain private. This is an actual access test, not just a mode listing.

</details>

## Tip / trick

Use `id`, parent directory permissions and applicable ACLs to diagnose access. Broad permission changes hide the underlying ownership problem.

## Record and continue

Record question scores in order for station **05**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.gnu.org/software/coreutils/manual/html_node/File-permissions.html) · [Project commands](../reference/commands.md)

[← Previous](04-text-and-pipelines.md) · [Next →](06-processes.md)
