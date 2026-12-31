# Linux · extra basic questions and answers

[Linux project](../README.md) · [Practice studio](README.md) · [Topic lessons](../README.md#folder-and-entry-point-guide) · [Command cheat sheet](../reference/commands.md) · [Linux for DevOps](../devops/README.md) · [Verification boundaries](../../docs/lab-evidence.md)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions cover basic Linux subjects that the ten
[practice stations](README.md) do not ask about. They add to the stations and do
not replace them. You do not need to run anything to use this page. It is not
part of the 50 scored questions and is not connected to the
[learning progress](../../docs/progress/README.md) records, so no score is
stored and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written at the level of the general, public Linux
documentation. **Every answer on this page is an explanation only.** No Linux
host, container or image was used to write it, and the author's machine is
macOS, which is not Linux. Nothing here has been demonstrated in this
repository, and no answer claims a local check. Commands are shown to explain
behavior; if you try one, use a disposable Linux VM that you own, a non-root
user and your own scratch files. Be especially careful with the privileged
commands in sections 01 and 04. Behavior can differ between distributions and
versions, so check the manual pages of the system you actually use. See the
[verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--identity-ownership-and-privilege) | Account files, `su` and `sudo`, ownership, special mode bits and ACLs |
| [02](#02--shell-and-text-tools) | Aliases, startup files, brace expansion, `cut`, `tr`, `awk` and here-documents |
| [03](#03--processes-and-limits) | Niceness, `ulimit`, zombies, surviving a closed terminal and signals |
| [04](#04--resources-names-mounts-and-scheduled-work) | Load and memory, `dig` and `getent`, `fstab`, `cron` and SSH keys |

## 01 · Identity, ownership and privilege

Related: [permissions station](05-permissions.md) and the
[users and permissions lesson](../topics/05-users-and-permissions.md).

### EXT-01.1 · What do the fields of a line in `/etc/passwd` mean, and where is the password?

<details>
<summary>Reveal answer and reasoning</summary>

Each line describes one account in seven fields separated by colons: login
name, a password placeholder, the numeric user ID, the primary group ID, a
comment (often the full name), the home directory and the login shell. On a
modern system the placeholder is normally `x`, which means the password hash is
kept in `/etc/shadow`. That file is restricted to privileged users, while
`/etc/passwd` has to be readable by ordinary programs that map IDs to names.
Group membership is listed in `/etc/group`. To look an account up the way the
system does, including accounts that do not live in local files, use
`getent passwd NAME` instead of reading the file directly.

</details>

### EXT-01.2 · How do `su` and `sudo` differ?

<details>
<summary>Reveal answer and reasoning</summary>

`su` switches to another user, root by default, and normally asks for **that**
user's password. `su -` also starts a login shell with that user's environment,
and the whole shell then runs with those privileges until you exit. `sudo` runs
one command with another user's privileges (root by default) according to a
policy in `sudoers`, and by default it asks for **your own** password. Because
each command is a separate action, `sudo` leaves a clearer record and gives
smaller, more specific rights. Edit the policy with `visudo`, which checks the
syntax before saving, because a broken `sudoers` file can lock you out of
administration.

</details>

### EXT-01.3 · What do `chown`, `chgrp` and `chmod` each change, and what is the risk of `-R`?

<details>
<summary>Reveal answer and reasoning</summary>

`chown` changes the owner, and `chown user:group file` can change the group in
the same call. `chgrp` changes only the group. `chmod` changes the permission
bits and leaves ownership alone. On Linux an ordinary user cannot give a file
to someone else, so changing the owner normally needs root, while the owner may
change the group to one they belong to. With `-R` the change walks a whole
tree: a wrong path, an unexpected symbolic link or a typo in a variable such as
an empty `$DIR/` can change far more than intended. Check the target first, for
example with `ls -ld`, and be careful with `-R` on `/`, home directories and
system paths.

</details>

### EXT-01.4 · What do the setuid and setgid bits do?

<details>
<summary>Reveal answer and reasoning</summary>

On an executable file, setuid makes the program run with the **file owner's**
effective user ID instead of the caller's, and setgid does the same for the
group. That is how an ordinary user can run a tool such as `passwd`, which has
to update a protected file. In `ls -l` they appear as `s` in the execute
position, for example `-rwsr-xr-x`. On a directory, setgid makes new files
inherit the directory's group, which is useful for shared project folders. The
bits are a security-sensitive feature: a setuid program owned by root runs with
full privileges, so such files should be few, well understood and never made
from your own scripts. Linux also ignores setuid on interpreted scripts.

</details>

### EXT-01.5 · What do the sticky bit and POSIX ACLs add to the ordinary mode bits?

<details>
<summary>Reveal answer and reasoning</summary>

The sticky bit on a directory means that, although several users may be able to
write in it, a file inside can be renamed or deleted only by its owner, the
directory's owner or root. This is why a shared directory such as `/tmp` can
be world-writable without letting users remove each other's files. It shows as
`t` at the end of the mode, as in `drwxrwxrwt`, or as the leading `1` in
`1777`. An access control list (ACL) adds permissions for specific extra users
or groups, which the three owner, group and other classes cannot express. View
them with `getfacl`, change them with `setfacl`, and look for a `+` after the
mode in `ls -l`. The filesystem must support ACLs, and plain mode bits are
usually enough for basic work.

</details>

## 02 · Shell and text tools

Related: [terminal station](02-terminal-and-paths.md) and
[text station](04-text-and-pipelines.md).

### EXT-02.1 · What is an alias, and when is a function or script a better choice?

<details>
<summary>Reveal answer and reasoning</summary>

An alias is a short text replacement for the first word of a command, such as
`alias ll='ls -l'`. It is meant for interactive use, takes no arguments in the
middle of the replacement and is normally not expanded in non-interactive
scripts. A shell function can take arguments and contain logic, and a script is
a separate program that other tools can run. Use `type name` to see whether a
name is an alias, a function, a builtin or a file. An alias only exists in the
shell where it was defined unless you put it in a startup file.

</details>

### EXT-02.2 · Which startup file should hold a setting: `~/.bashrc` or `~/.profile`?

<details>
<summary>Reveal answer and reasoning</summary>

Bash reads different files depending on how it starts. A **login** shell reads
`/etc/profile`, then the first of `~/.bash_profile`, `~/.bash_login` and
`~/.profile` that exists. An **interactive shell that is not a login shell**,
such as a new terminal window on many desktops, reads `~/.bashrc`. As a rough
rule, put environment variables that every session should inherit in the login
file and put aliases, prompt settings and functions in `~/.bashrc`. The default
`~/.profile` on Debian and Ubuntu also loads `~/.bashrc` for Bash, which hides
the difference for many users. A script does not read either file by default,
so it must not rely on aliases or variables defined there.

</details>

### EXT-02.3 · How does brace expansion differ from globbing?

<details>
<summary>Reveal answer and reasoning</summary>

Brace expansion **generates** words from a pattern whether or not any file
exists: `echo file{1,2,3}.txt` gives three names and `{1..3}` gives a sequence.
Globbing **matches** names that already exist, so `*.txt` expands to the files
that are there, and to itself unchanged if there are none (in default Bash).
Bash performs brace expansion first, then variable and other expansions, then
globbing. Quoting turns both off. Brace expansion is a Bash feature, not part of
POSIX `sh`, so a script that starts with `#!/bin/sh` should not depend on it.

</details>

### EXT-02.4 · When would you use `cut`, `tr` or `awk`?

<details>
<summary>Reveal answer and reasoning</summary>

`cut` selects fields by a single delimiter character, or characters by
position: `cut -d: -f1 file` prints the first colon-separated field. It treats
every delimiter separately, so repeated spaces make empty fields. `tr` works on
single characters read from standard input only, to translate or delete them,
for example turning lowercase into uppercase. It does not take file names.
`awk` reads records and fields and can test conditions and calculate, such as
`awk -F: '$3 >= 1000 {print $1}' /etc/passwd`, which would list names whose
third field is at least 1000. By default `awk` splits on runs of spaces and tabs.
Use the simplest tool that works; the `awk` on a system may be `mawk` or `gawk`,
so keep to common features if portability matters.

</details>

### EXT-02.5 · What does quoting the delimiter of a here-document change?

<details>
<summary>Reveal answer and reasoning</summary>

A here-document feeds the lines up to a delimiter word to a command's standard
input: `cat <<EOF`. If the delimiter is **unquoted**, the shell expands
variables, command substitutions and backslash sequences inside the body. If it
is **quoted**, as in `<<'EOF'`, the body is passed exactly as written, which is
what you want when generating a file that itself contains `$` signs, such as a
script or configuration template. With `<<-` the shell removes leading tab
characters from the body, which allows indented code. The closing delimiter
must stand alone on its line.

</details>

## 03 · Processes and limits

Related: [processes station](06-processes.md) and the
[processes lesson](../topics/06-processes-and-jobs.md).

### EXT-03.1 · What is niceness, and what do `nice` and `renice` change?

<details>
<summary>Reveal answer and reasoning</summary>

Niceness is a hint to the scheduler about how willing a process is to give up
the CPU. It ranges from -20 (highest priority) to 19 (lowest); the default is
normally 0 and children inherit it. A **higher** number means a nicer process
that yields more. `nice -n 10 command` starts a command with a higher value,
and `renice -n 5 -p PID` changes a running process. An ordinary user can only
make their own processes nicer, and only root can lower a value. Niceness
matters only while processes compete for CPU time: it does not limit memory or
disk use, and it does not make a program faster when the CPU is idle.

</details>

### EXT-03.2 · What does `ulimit` control, and what are soft and hard limits?

<details>
<summary>Reveal answer and reasoning</summary>

`ulimit` is a shell builtin that shows or sets per-process resource limits,
such as the number of open files (`-n`), the maximum file size or the number of
processes. Each limit has a **soft** value, which the kernel enforces, and a
**hard** value, which is the ceiling for the soft one. A process may raise its
soft limit up to the hard limit, and an unprivileged process cannot raise the
hard limit once lowered. A change applies to that shell and the children it
starts afterward, not to processes already running. Settings that should
survive a login or reboot live elsewhere, for example in PAM limits
configuration or in a systemd unit's limit directives. A "too many open files"
error often points to this limit.

</details>

### EXT-03.3 · What is a zombie process, and can you kill it?

<details>
<summary>Reveal answer and reasoning</summary>

A zombie is a process that has already exited but whose parent has not yet
collected its exit status with `wait`. It uses no CPU and almost no memory, only
an entry in the process table, and `ps` shows it with state `Z` and often
`<defunct>`. You cannot kill it with any signal because it is already dead. The
fix is on the parent: make the program reap its children, or restart or stop
the parent. When the parent exits, the orphans are adopted by the init process
(PID 1), which reaps them. A few zombies are harmless; a steadily growing number
means a bug in the parent that should be fixed.

</details>

### EXT-03.4 · How can a long-running command survive a closed terminal?

<details>
<summary>Reveal answer and reasoning</summary>

Putting a command in the background with `&` does not by itself protect it:
closing the terminal sends a hangup (SIGHUP) to the shell, and background jobs
can end with it. `nohup command &` starts the command with SIGHUP ignored and
sends its output to `nohup.out` unless you redirect it. A terminal multiplexer
such as `tmux` or `screen` keeps a session alive on the machine so that you can
detach and reattach. For something that must keep running unattended or start
after a reboot, use a service manager such as systemd, which restarts it and
collects its logs, rather than a session trick. Treat the exact hangup behavior
as depending on the shell settings and terminal.

</details>

### EXT-03.5 · Which signal does Ctrl+C send, and which signals cannot be caught?

<details>
<summary>Reveal answer and reasoning</summary>

Ctrl+C asks the terminal to send SIGINT (interrupt) to the foreground process
group. Ctrl+Z sends SIGTSTP, which suspends the job so that `bg` or `fg` can
continue it with SIGCONT. SIGHUP means the terminal hung up, and by convention
many daemons re-read their configuration on it, though that is up to each
program. SIGTERM is the polite request to stop and can be caught for a clean
shutdown. SIGKILL and SIGSTOP cannot be caught, blocked or ignored, which is why
SIGKILL is a last resort: the process gets no chance to clean up. The manual page
`signal(7)` lists them all, and `kill -l` shows the names on your system.

</details>

## 04 · Resources, names, mounts and scheduled work

Related: [networking station](08-networking.md),
[storage station](09-storage.md) and [services station](10-services-and-logs.md).

### EXT-04.1 · What do load average and the `free` output tell you, and where do OOM kills show up?

<details>
<summary>Reveal answer and reasoning</summary>

The three load average numbers (from `uptime`) are averages over one, five and
fifteen minutes of tasks that were running, ready to run or, on Linux, waiting
in uninterruptible I/O. Compare them with the number of CPUs (`nproc`): a load
well above the CPU count means work is queued, but a high load with idle CPUs
can mean slow storage. In `free -h` the **available** column estimates memory
that new programs can use, including reclaimable cache, so a small **free** value
is normal on a healthy machine. Heavy use of swap while memory is short suggests
memory pressure. If the kernel's out-of-memory killer ends a process, the event
is recorded in the kernel log, readable with `dmesg` or `journalctl -k`, which
may need privileges on your system.

</details>

### EXT-04.2 · How do `dig` and `getent hosts` differ when you debug a name?

<details>
<summary>Reveal answer and reasoning</summary>

`dig` sends a DNS query directly to a DNS server and shows the full answer, so
it tells you what DNS says. It does not consult `/etc/hosts`. `getent hosts
NAME` asks the system's name service switch, following the order configured in
`/etc/nsswitch.conf`, which usually includes `/etc/hosts` and then DNS, so it
shows what most programs would receive. The two can disagree, for example when
a local `/etc/hosts` entry overrides DNS. `dig` is often in an optional package
(`dnsutils` or `bind9-dnsutils` on Debian and Ubuntu) and may be missing. Using
both separates "does DNS answer?" from "what does the application see?", which
fits the name resolution step of [the networking station](08-networking.md).

</details>

### EXT-04.3 · What does `/etc/fstab` do, and why can a wrong line block a boot?

<details>
<summary>Reveal answer and reasoning</summary>

`/etc/fstab` lists the filesystems to mount at boot in six fields: device
(often `UUID=...`), mount point, filesystem type, options, a dump flag and a
check order. A device path such as `/dev/sdb1` can change between boots, so
identifying disks by UUID is steadier. If a required entry points to a device
that is missing, the boot can stop in an emergency mode; the `nofail` option
tells the system to continue without a non-essential mount. Read the file
before editing it, keep a copy, and verify the change before you reboot, for
example with `findmnt --verify` where your `util-linux` has it. A filesystem
check, `fsck`, belongs on an **unmounted** filesystem, and running it on one
that is mounted read-write can corrupt it. Practice only on a disposable VM.

</details>

### EXT-04.4 · What is a crontab line made of, and why does a cron job behave differently from your shell?

<details>
<summary>Reveal answer and reasoning</summary>

A crontab line has five time fields (minute, hour, day of month, month, day of
week) followed by the command, for example `30 2 * * 1 /path/to/script` for
02:30 every Monday. List your table with `crontab -l` and edit it with
`crontab -e`. Cron starts the command without a terminal, from a minimal
environment: a short `PATH`, no aliases, no variables from your startup files,
and usually `/bin/sh` rather than Bash. So use absolute paths, set what you need
in the script and redirect output to a log, since unhandled output may be mailed
or lost. A literal `%` in a crontab command has a special meaning and must be
escaped. A systemd timer is the other common way to schedule work; see the
[timer example](../devops/examples/linux-devops-fixture.timer).

</details>

### EXT-04.5 · Which half of an SSH key pair is secret, and where does the other half go?

<details>
<summary>Reveal answer and reasoning</summary>

`ssh-keygen -t ed25519` creates a key pair. The **private** key stays on your
own machine and is protected by file permissions and, ideally, a passphrase;
never copy it into a repository, a ticket or a chat. The **public** key, the
file ending in `.pub`, is safe to share and is appended as one line to
`~/.ssh/authorized_keys` of the account you want to log in to on the server. The
server checks the signature your client makes with the private key. The SSH
server is strict about permissions: the `~/.ssh` directory and
`authorized_keys` must not be writable by other users, and commonly the modes
are `700` and `600`. If key login fails, those permissions and the server's log
are the first places to look. See the
[SSH guide](../devops/guides/ssh.md) for more.

</details>

## Sources

[Bash manual](https://www.gnu.org/software/bash/manual/bash.html),
[GNU awk manual](https://www.gnu.org/software/gawk/manual/gawk.html),
[passwd(5)](https://man7.org/linux/man-pages/man5/passwd.5.html),
[sudoers(5)](https://man7.org/linux/man-pages/man5/sudoers.5.html),
[signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html),
[nice(1)](https://man7.org/linux/man-pages/man1/nice.1.html),
[setrlimit(2)](https://man7.org/linux/man-pages/man2/setrlimit.2.html),
[fstab(5)](https://man7.org/linux/man-pages/man5/fstab.5.html),
[crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html),
[ssh-keygen(1)](https://man7.org/linux/man-pages/man1/ssh-keygen.1.html). Links were
reachable on 2026-12-31. Use the manual pages that match your installed tools.
