# 09 · Storage, archives and checksums

[← Previous](08-networking.md) · [Station map](README.md#station-map) · [Next →](10-services-and-logs.md)

> **Goal:** Verify restored bytes before trusting a backup.

[Read the lesson first](../topics/09-storage-and-archives.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-09.1 · What differs between df and du?

<details>
<summary>Reveal answer and reasoning</summary>

df reports filesystem space accounting; du estimates usage reachable through the supplied directory tree. Open deleted files, metadata, reserved space and mount boundaries can make their totals differ.

</details>

### LNX-09.2 · Can a filesystem refuse new files when df -h still shows free bytes?

<details>
<summary>Reveal answer and reasoning</summary>

Yes. Inode exhaustion, quotas, permissions or other filesystem limits can prevent creation. Inspect df -i and the actual error as well as available bytes.

</details>

### LNX-09.3 · What does `tar -czf backup.tar.gz -C source .` archive?

<details>
<summary>Reveal answer and reasoning</summary>

The contents below source, using relative archive member names. -C changes tar's directory for the following member operand; the archive itself is written at the supplied output path.

</details>

### LNX-09.4 · Does a matching SHA-256 prove the file is trustworthy?

<details>
<summary>Reveal answer and reasoning</summary>

It proves equality to the compared digest with the usual hash assumptions, not who supplied that digest. Authenticity requires a trusted reference or signature verification.

</details>

### LNX-09.5 · Why list an archive and restore into a new empty directory first?

<details>
<summary>Reveal answer and reasoning</summary>

You can inspect member names and compare restored files without overwriting a working tree. Treat unknown archives as untrusted input; this workbook extracts only the archive it just created.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
mkdir source restored
printf 'verified release\n' > source/note.txt
tar -czf backup.tar.gz -C source .
tar -tzf backup.tar.gz
tar -xzf backup.tar.gz -C restored
cmp source/note.txt restored/note.txt
sha256sum source/note.txt restored/note.txt
df -h .
df -i .
)
```

<details>
<summary>Compare your observation</summary>

cmp succeeds and both files have the same digest. Filesystem capacity and inode values vary; do not compare them to a fixed answer.

</details>

## Tip / trick

A created archive is only a backup candidate until a restore has been checked. Retain the expected digest through a trusted channel.

## Record and continue

Record question scores in order for station **09**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.gnu.org/software/tar/manual/html_node/Tutorial.html) · [Project commands](../reference/commands.md)

[← Previous](08-networking.md) · [Next →](10-services-and-logs.md)
