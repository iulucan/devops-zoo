# 04 · Text, streams and exit codes

[← Previous](03-files-and-links.md) · [Station map](README.md#station-map) · [Next →](05-permissions.md)

> **Goal:** Check failure propagation as well as printed output.

[Read the lesson first](../topics/04-text-and-pipelines.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-04.1 · What do `>out.txt 2>err.txt` redirect?

<details>
<summary>Reveal answer and reasoning</summary>

File descriptor 1 (standard output) goes to out.txt and descriptor 2 (standard error) goes to err.txt. > truncates an existing file; >> appends.

</details>

### LNX-04.2 · How do `command >all.txt 2>&1` and `command 2>&1 >out.txt` differ?

<details>
<summary>Reveal answer and reasoning</summary>

Redirections are processed left to right. The first sends both streams to all.txt. The second duplicates the original stdout destination for stderr, then changes stdout only.

</details>

### LNX-04.3 · Why can `false | true` return zero?

<details>
<summary>Reveal answer and reasoning</summary>

Without pipefail, Bash uses the final command status. With pipefail, the status is the rightmost nonzero command status, or zero when all succeed.

</details>

### LNX-04.4 · Does `grep -F missing file.txt` returning 1 mean a syntax error?

<details>
<summary>Reveal answer and reasoning</summary>

It means no matching line. Zero means a match; 2 normally indicates an error. Handle expected no-match explicitly rather than masking every failure with || true.

</details>

### LNX-04.5 · Why use `sort file.txt | uniq -c` when counting duplicates?

<details>
<summary>Reveal answer and reasoning</summary>

uniq groups adjacent equal lines only. Sorting makes equal lines adjacent. Locale affects ordering, so set LC_ALL=C when a deterministic byte-oriented comparison is intended.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
printf 'pear\napple\npear\n' > fruit.txt
LC_ALL=C sort fruit.txt | uniq -c
set +o pipefail
if false | true; then printf 'last-command status: success\n'; fi
set -o pipefail
if false | true; then exit 1; else printf 'pipefail status: %s\n' "$?"; fi
if grep -F absent fruit.txt; then exit 1; else printf 'grep status: %s\n' "$?"; fi
)
```

<details>
<summary>Compare your observation</summary>

The counts are one apple and two pears. The default pipeline succeeds; pipefail reports 1; grep reports 1 for the expected absent text.

</details>

## Tip / trick

Capture `$?` immediately: the next command replaces it. `set -e` has conditional and pipeline exceptions; it is not complete error handling.

## Record and continue

Record question scores in order for station **04**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.gnu.org/software/bash/manual/bash.html#Pipelines) · [Project commands](../reference/commands.md)

[← Previous](03-files-and-links.md) · [Next →](05-permissions.md)
