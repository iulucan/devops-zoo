# 02 · Terminal, paths and quoting

[← Previous](01-distributions.md) · [Station map](README.md#station-map) · [Next →](03-files-and-links.md)

> **Goal:** Predict expansion before executing a command.

[Read the lesson first](../topics/02-terminal-and-paths.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-02.1 · With `name="release notes"`, why does `mkdir "$name"` create one directory?

<details>
<summary>Reveal answer and reasoning</summary>

Double quotes keep the expanded value as one argument. Unquoted expansion can split it into words and expand wildcard characters.

</details>

### LNX-02.2 · What differs between `printf "%s\n" '$HOME'` and `printf "%s\n" "$HOME"`?

<details>
<summary>Reveal answer and reasoning</summary>

Single quotes print the literal $HOME. Double quotes allow variable expansion while preserving the result as one argument. Use a constant printf format rather than treating input as a format string.

</details>

### LNX-02.3 · Does `cd` in a script change the terminal that launched it?

<details>
<summary>Reveal answer and reasoning</summary>

An executed script runs in another process and cannot change its parent working directory. Sourcing a file executes in the current shell and can change that shell; source only trusted content.

</details>

### LNX-02.4 · Why use `cp -- "$source" "$destination"`?

<details>
<summary>Reveal answer and reasoning</summary>

Quoting preserves each path. The -- terminates option parsing for this utility, so a source beginning with a hyphen is treated as a path rather than an option.

</details>

### LNX-02.5 · What is inherited by a child after `color=blue` versus `export color=blue`?

<details>
<summary>Reveal answer and reasoning</summary>

An ordinary shell variable is local to that shell. Export marks it for the environment of subsequently launched child processes. A child cannot update the parent environment.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
mkdir 'release notes'
printf 'v1\n' > 'release notes/version.txt'
path='release notes/version.txt'
printf 'Path: %s\n' "$path"
cat -- "$path"
export PRACTICE_COLOR=blue
bash -c 'printf "Child: %s\n" "$PRACTICE_COLOR"'
)
```

<details>
<summary>Compare your observation</summary>

One directory contains version.txt with v1. The child prints blue. The enclosing subshell keeps its exports and working directory out of your terminal.

</details>

## Tip / trick

Use `type COMMAND` and `help cd` to distinguish shell builtins from external programs.

## Record and continue

Record question scores in order for station **02**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.gnu.org/software/bash/manual/bash.html#Quoting) · [Project commands](../reference/commands.md)

[← Previous](01-distributions.md) · [Next →](03-files-and-links.md)
