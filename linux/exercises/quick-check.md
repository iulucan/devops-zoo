# Linux · quick recall

[Workbook](README.md) · [Full station map](README.md#station-map)

Predict one observation and choose one evidence command for each situation.
These ten extra prompts do not contribute to the fifty-question score.

## 01 · Kernel and distributions

Your container reports Debian but uname shows a kernel build associated with another host environment. Is that a contradiction?

<details>
<summary>Check the reasoning</summary>

No. The distribution describes container user space; uname describes the shared kernel. Compare /etc/os-release with uname -s and uname -r.

[Revisit the five scored questions](01-distributions.md).

</details>

## 02 · Terminal, paths and quoting

A copy command fails only when a release directory contains spaces. What should you inspect first?

<details>
<summary>Check the reasoning</summary>

Inspect quoting and argument boundaries. Quote each expanded path and use a constant printf format; reproducing the case in a private directory is enough.

[Revisit the five scored questions](02-terminal-and-paths.md).

</details>

## 03 · Files, search and links

A shortcut stops working after its target is renamed, but another filename still reads the contents. Which link types fit?

<details>
<summary>Check the reasoning</summary>

The broken shortcut can be a symbolic link to the old path. A hard link continues referring to the inode through its own remaining name.

[Revisit the five scored questions](03-files-and-links.md).

</details>

## 04 · Text, streams and exit codes

A build pipeline is green even though the first command failed. What Bash option changes pipeline status?

<details>
<summary>Check the reasoning</summary>

pipefail makes the pipeline status reflect the rightmost failing command. Still handle expected statuses explicitly and inspect both streams.

[Revisit the five scored questions](04-text-and-pipelines.md).

</details>

## 05 · Users, permissions and umask

A new secret file is mode 644 although you expected 600. Will changing umask fix this existing file?

<details>
<summary>Check the reasoning</summary>

No. umask affects requested permissions when new objects are created. Apply the appropriate owned-file mode explicitly and verify actual access.

[Revisit the five scored questions](05-permissions.md).

</details>

## 06 · Processes, signals and jobs

Your terminal has several sleep processes. How can the exercise stop only its own?

<details>
<summary>Check the reasoning</summary>

Capture $! immediately after launching the owned child, signal that PID in the same session and wait for it. Avoid name-wide kill patterns.

[Revisit the five scored questions](06-processes.md).

</details>

## 07 · Packages and updates

apt-cache shows no candidate for a package. Does that prove the package cannot exist?

<details>
<summary>Check the reasoning</summary>

No. Configured repositories and local index freshness constrain the view. Inspect the configuration and metadata before planning a privileged update.

[Revisit the five scored questions](07-packages.md).

</details>

## 08 · Network inspection

DNS resolves a hostname but curl gets connection refused. Which layer is the next useful check?

<details>
<summary>Check the reasoning</summary>

Inspect the intended address/port and listener from the caller namespace. Name resolution succeeded; the refusal concerns the connection stage.

[Revisit the five scored questions](08-networking.md).

</details>

## 09 · Storage, archives and checksums

Your archive command succeeded. What additional observation makes the backup useful evidence?

<details>
<summary>Check the reasoning</summary>

Restore the self-created archive into an empty owned directory and compare expected files, contents and trusted checksums.

[Revisit the five scored questions](09-storage.md).

</details>

## 10 · Services, logs and diagnosis

systemctl says active but users receive an HTTP error. Has service inspection proved application health?

<details>
<summary>Check the reasoning</summary>

No. Inspect the actual bounded application response and relevant logs; current process state and application correctness are separate observations.

[Revisit the five scored questions](10-services-and-logs.md).

</details>
