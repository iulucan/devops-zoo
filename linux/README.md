# Linux fundamentals

General Linux knowledge first; continue with the
[DevOps operations block](devops/README.md) for automation and operational practice.
Read a topic, predict a command's output, then repeat the bounded practice lab.
Repository notes are in English; no prior Linux administration is assumed.

| Order | Topic |
| --- | --- |
| 01 | [Kernel, distributions, Ubuntu and Debian](topics/01-distributions.md) |
| 02 | [Terminal, help, paths and quoting](topics/02-terminal-and-paths.md) |
| 03 | [Files, directories, search and links](topics/03-files-and-search.md) |
| 04 | [Text, streams, redirection and pipelines](topics/04-text-and-pipelines.md) |
| 05 | [Users, groups, permissions and umask](topics/05-users-and-permissions.md) |
| 06 | [Processes, signals and shell jobs](topics/06-processes-and-jobs.md) |
| 07 | [Packages and updates](topics/07-package-management.md) |
| 08 | [Basic network inspection](topics/08-networking.md) |
| 09 | [Storage, archives and checksums](topics/09-storage-and-archives.md) |
| 10 | [Service and log inspection](topics/10-services-and-logs.md) |
| Exercises | [Practice studio: 50 questions, mini challenges and recovery capstone](exercises/README.md) |
| Extra questions | [20 unscored basics the stations do not cover](exercises/extra-basics.md) |
| Practice | [Isolated Ubuntu/Debian exercise](labs/README.md) |
| Lookup | [Command cheat sheet](reference/commands.md) |
| Continue | [Linux for DevOps: releases, health, rollback, SSH and diagnostics](devops/README.md) |

Use a disposable supported Linux VM for ordinary interactive practice. A Linux
container is sufficient for this project's file/shell exercise; it shares the
host kernel and normally has no systemd service manager. macOS is Unix-like but
is not Linux: its default shell and BSD utilities can differ from GNU/Linux.
Do not infer a Linux test from running `bash` on macOS.

From repository root, on Ubuntu/Debian with Bash/GNU tools, as a non-root user:

```bash
bash linux/labs/fundamentals.sh
```

Or use the pinned Ubuntu/Debian container commands in the [lab guide](labs/README.md).
The lab creates its own temporary directory, starts one owned `sleep` process,
verifies outcomes, and removes its scratch files/process. It does not install
packages, add users, restart services or call remote hosts. The CI matrix
retains a small outcome summary and log for each distribution.

The linked documents also include manual package, network and systemd inspection
commands that are **not** all exercised by this container lab. Privileged
administration and a full booted VM remain separate practice. Official release
references were checked **2026-11-05**; follow supported-release documentation
instead of assuming an old tutorial is still current.

## Folder and entry-point guide

| Entry | Purpose |
| --- | --- |
| [exercises/README.md](exercises/README.md) | Scored question/answer workbook, capstone and personal progress |
| [topics/](topics) | Ordered 01–10 general Linux lessons |
| [reference/commands.md](reference/commands.md) | Command lookup with purpose and caveats |
| [exercises/extra-basics.md](exercises/extra-basics.md) | 20 unscored, explanation-only questions on extra basics (not part of the 100 points) |
| [labs/README.md](labs/README.md) | Ubuntu/Debian fundamentals lab and ownership rules |
| [devops/README.md](devops/README.md) | Automation, releases/health/rollback, SSH and diagnostics |

[Project catalogue](../PROJECT_INDEX.md) · [Every file](../docs/structure/file-index.md) · [Folder conventions](../docs/structure/README.md)
