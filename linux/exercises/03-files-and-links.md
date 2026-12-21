# 03 · Files, search and links

[← Previous](02-terminal-and-paths.md) · [Station map](README.md#station-map) · [Next →](04-text-and-pipelines.md)

> **Goal:** Reason about names, inodes and targets.

[Read the lesson first](../topics/03-files-and-search.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-03.1 · Why quote the pattern in `find . -type f -name "*.txt"`?

<details>
<summary>Reveal answer and reasoning</summary>

find must receive the pattern itself. Without quotes the shell may expand it using files in the current directory before find starts.

</details>

### LNX-03.2 · Does a hard link copy file contents into a second independent file?

<details>
<summary>Reveal answer and reasoning</summary>

No. Both directory entries refer to the same inode on the same filesystem. Changing the content through one name changes what the other name reads.

</details>

### LNX-03.3 · What happens to a symbolic link after its target is removed?

<details>
<summary>Reveal answer and reasoning</summary>

The symbolic link remains but its path no longer resolves. In Bash, -L can be true while -e is false for a dangling symbolic link.

</details>

### LNX-03.4 · Why is `for f in $(find . -type f)` unsafe for arbitrary names?

<details>
<summary>Reveal answer and reasoning</summary>

Command substitution and word splitting lose filename boundaries, including spaces and newlines. Use find -exec with quoted arguments or a null-delimited interface when processing arbitrary paths.

</details>

### LNX-03.5 · What does `find . -type f -name "*.log" -exec wc -l -- {} +` accomplish?

<details>
<summary>Reveal answer and reasoning</summary>

find passes matching paths as separate arguments to wc in batches. wc reports line counts; it does not delete or alter the files.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
printf 'v1\n' > original.txt
ln original.txt hard.txt
ln -s original.txt symbolic.txt
stat -c '%i %n' original.txt hard.txt
rm -- original.txt
cat hard.txt
test -L symbolic.txt && test ! -e symbolic.txt
find . -type f -name '*.txt' -exec wc -l -- {} +
)
```

<details>
<summary>Compare your observation</summary>

Both original names initially share an inode. hard.txt still reads v1 after original.txt is removed; symbolic.txt is dangling. Inode numbers themselves vary.

</details>

## Tip / trick

Inspect the starting directory and print matched paths before adding any destructive find action.

## Record and continue

Record question scores in order for station **03**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.gnu.org/software/coreutils/manual/html_node/ln-invocation.html) · [Project commands](../reference/commands.md)

[← Previous](02-terminal-and-paths.md) · [Next →](04-text-and-pipelines.md)
