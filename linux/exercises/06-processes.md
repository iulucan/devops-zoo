# 06 · Processes, signals and jobs

[← Previous](05-permissions.md) · [Station map](README.md#station-map) · [Next →](07-packages.md)

> **Goal:** Act only on the child process you created.

[Read the lesson first](../topics/06-processes-and-jobs.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-06.1 · What does `$!` mean immediately after `sleep 30 &`?

<details>
<summary>Reveal answer and reasoning</summary>

It is the process ID of the most recently started asynchronous command. Capture it immediately so you can signal and wait for that exact owned process.

</details>

### LNX-06.2 · What does `kill -0 "$pid"` prove?

<details>
<summary>Reveal answer and reasoning</summary>

It checks whether signaling that PID is permitted and whether the PID exists at that instant. It sends no signal, does not prove application health, and can race with process exit.

</details>

### LNX-06.3 · Why try TERM before KILL?

<details>
<summary>Reveal answer and reasoning</summary>

TERM can be handled for orderly shutdown. KILL cannot be caught and prevents application cleanup. Neither signal alone proves that persisted application data is consistent.

</details>

### LNX-06.4 · What does Bash wait typically return when a child terminates from SIGTERM (15)?

<details>
<summary>Reveal answer and reasoning</summary>

Bash uses 128 plus the terminating signal number, so 143 in this case. A process can also explicitly exit with a numeric code; interpret it with the surrounding evidence.

</details>

### LNX-06.5 · Does `jobs` list all services on the host?

<details>
<summary>Reveal answer and reasoning</summary>

No. It describes jobs tracked by that interactive shell. Use process/service inspection for broader visibility; avoid broad pkill patterns during a small exercise.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
sleep 30 &
owned_child=$!
trap 'kill -TERM "$owned_child" 2>/dev/null || true; wait "$owned_child" 2>/dev/null || true; cd /; rm -rf -- "$work"' EXIT
child_command=''
for attempt in {1..100}; do
  if IFS= read -r child_command < "/proc/$owned_child/comm" && [[ $child_command == sleep ]]; then
    break
  fi
  sleep 0.01
done
test "$child_command" = sleep
kill -0 "$owned_child"
kill -TERM "$owned_child"
if wait "$owned_child"; then exit 1; else printf 'wait status: %s\n' "$?"; fi
# The child has been reaped; replace the trap so it cannot signal a reused PID.
trap 'cd /; rm -rf -- "$work"' EXIT
)
```

<details>
<summary>Compare your observation</summary>

The owned sleep terminates and wait prints 143. The bounded Linux /proc check waits for the child to execute sleep before sending TERM; immediately after $! the asynchronous child may still be preparing its signal state. No unrelated process is selected. The trap provides cleanup if a step fails.

</details>

## Tip / trick

Retain the owning shell and child PID together. A saved PID from an old session can later belong to a different process.

## Record and continue

Record question scores in order for station **06**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://www.gnu.org/software/bash/manual/bash.html#Signals) · [Project commands](../reference/commands.md)

[← Previous](05-permissions.md) · [Next →](07-packages.md)
