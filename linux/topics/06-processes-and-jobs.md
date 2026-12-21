# Processes, signals and shell jobs

A process has a PID, parent, identity and state. A shell job is the shell's
record of a process or pipeline it started; job numbers such as `%1` are not
system-wide PIDs. Foreground jobs normally receive terminal input/signals.

```bash
ps -ef
ps -p $$ -o pid,ppid,stat,comm
sleep 30 &
child=$!
jobs -l
kill -TERM "$child"
if wait "$child"; then
  printf 'child exited successfully\n'
else
  result=$?
  printf 'child exit: %s\n' "$result"
fi
```

Only signal the child you just started in this example. `kill` sends a signal;
it is not synonymous with an immediate forced kill. SIGTERM normally requests
termination; SIGKILL cannot be handled and should not be the default. `wait`
collects a child's result and lets a script avoid leaving it behind.
[Process signals](https://manpages.ubuntu.com/manpages/noble/man1/kill.1.html).

In an interactive job-control shell, `Ctrl+Z` suspends a foreground job;
`bg` resumes a stopped job in the background and `fg` brings it foreground.
This differs from `Ctrl+C`, which usually interrupts the foreground job.
`jobs` only knows the current shell's jobs. A background process is not a
reliable service-supervision strategy.
[Bash job control](https://manpages.ubuntu.com/manpages/noble/man1/bash.1.html).

For general inspection, `top`, `free -h` and `uptime` can help, when installed.
Load average is not the same as CPU percentage. Minimal containers may omit
`ps`, `top` or a login shell; tools can be installed later in a disposable VM.
The lab uses one owned child only and tests signal/wait behavior, not host
resource tuning or real service management.
[ps](https://manpages.ubuntu.com/manpages/noble/man1/ps.1.html) ·
[free](https://manpages.ubuntu.com/manpages/noble/man1/free.1.html).
