# Linux practice studio

![Linux practice studio: identify, predict, experiment, explain](assets/practice-studio.svg)

[Linux project](../README.md) · [Quick recall](quick-check.md) · [Capstone](capstone.md) · [Worksheet](progress-template.md) · [My Learning Progress](../../docs/progress/linux.md)

**10 stations · 50 core questions · explained answers · 10 bounded mini challenges**

Build the foundations before automating a host. Start with a prediction, reveal
the reasoning, run a small experiment and write one observation. Hidden answers
keep the pages compact; every graphic has a text alternative and tables provide
the station map and scoring rules.

## Choose a route

| Time / intent | Route |
| --- | --- |
| Five-minute recall | [Ten scenarios](quick-check.md); revisit two weak stations |
| Guided practice | Work through the station map in order |
| Diagnose and recover | [Broken release report capstone](capstone.md) |
| Track growth | [Private worksheet](progress-template.md) and [published charts](../../docs/progress/linux.md) |

## Station map

| Station | Question page | Outcome |
| --- | --- | --- |
| 01 | [Kernel and distributions](01-distributions.md) | Identify the environment before choosing commands. |
| 02 | [Terminal, paths and quoting](02-terminal-and-paths.md) | Predict expansion before executing a command. |
| 03 | [Files, search and links](03-files-and-links.md) | Reason about names, inodes and targets. |
| 04 | [Text, streams and exit codes](04-text-and-pipelines.md) | Check failure propagation as well as printed output. |
| 05 | [Users, permissions and umask](05-permissions.md) | Explain access instead of reaching for chmod 777. |
| 06 | [Processes, signals and jobs](06-processes.md) | Act only on the child process you created. |
| 07 | [Packages and updates](07-packages.md) | Distinguish metadata, installation and release upgrades. |
| 08 | [Network inspection](08-networking.md) | Separate name resolution, reachability and application behavior. |
| 09 | [Storage, archives and checksums](09-storage.md) | Verify restored bytes before trusting a backup. |
| 10 | [Services, logs and diagnosis](10-services-and-logs.md) | Choose an inspection step from the evidence. |

## Before running commands

Question-only study needs no Linux runtime. Command drills target **Bash with
GNU utilities on Ubuntu/Debian**, using a non-root user. Use an owned disposable
Linux VM; the existing [container lab guide](../labs/README.md) is an alternative
for the isolated fundamentals driver. macOS Bash alone is not a Linux environment.

Each mini challenge is an independent subshell with a fresh `mktemp` directory
and an EXIT cleanup trap. Run the whole block. It neither installs packages nor
changes users, host services, network configuration or Docker contexts. Network
inspection commands are optional when their tools are missing. Read inspection
output locally; do not publish machine-specific details or credentials.

The process challenge signals only its own child. The capstone needs Bash/GNU
tools and no daemon, internet request or administrative privilege. Interrupting
with an uncatchable signal can prevent cleanup; inspect the exact temporary
path before manually removing anything left from your own session.

## Score your explanation

| Score | Meaning |
| --- | --- |
| `null` | Not assessed |
| 0 | Needed the answer to identify the behavior |
| 1 | Main idea correct; needed a hint or missed a condition |
| 2 | Predicted and explained independently |

Five questions per station give 10 points; ten stations give **100 points**.
Practice is separate: **not run → observed with guidance → reproduced
independently**. A perfect quiz does not imply that a command was executed.
Quick-recall questions are extra prompts, outside the fifty scored questions.

Create a private draft from the repository root:

```bash
python3 scripts/record_learning_session.py prepare \
  --project linux --id linux-first-pass --date YYYY-MM-DD
```

Replace the date with your real assessment date, edit the ignored draft, then
follow the [recording guide](../../docs/progress/automation.md#linux-example).
Opening a page or passing CI never fills in personal scores.

## What is verified

The existing [Ubuntu/Debian lab](../labs/README.md) verifies isolated shell/file
behavior in CI. The workbook capstone has a separate deterministic Linux runner.
Its checks demonstrate fixture behavior, not your independent practice. Host
systemd management, external DNS/TLS, package upgrades and VM configuration
remain separate activities; the synthetic log challenge is explicitly a model.

Sources: [Bash manual](https://www.gnu.org/software/bash/manual/bash.html),
[GNU Coreutils](https://www.gnu.org/software/coreutils/manual/),
[Debian package reference](https://www.debian.org/doc/manuals/debian-reference/ch02.en.html),
[systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html).
Reference review: **2026-11-13**; use documentation matching your installed tools.

For basic subjects the ten stations do not ask about (account files, `su` and
`sudo`, special mode bits, `awk`, `nice`, `ulimit`, `fstab`, `cron`, SSH keys),
see the unscored [extra basic questions](extra-basics.md). They are outside the
fifty scored questions and the progress records.

Continue after the foundations with [Linux for DevOps](../devops/README.md).
