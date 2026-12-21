# General Linux practice lab

The same Bash exercise runs as UID/GID 10001 on Ubuntu 24.04 and Debian 13
containers. It creates a private `/tmp/devops-linux.*` directory and one owned
sleep child; only those scratch resources are changed. Linux/GNU tools are
required; macOS and root execution are rejected before creating the directory.

## Run

On an ordinary Ubuntu/Debian system with the required utilities, as non-root:

```bash
bash linux/labs/fundamentals.sh
```

Or, from the repository root with a **local** Linux-container Docker Engine:

```bash
lab_image='ubuntu:24.04@sha256:fe81560990fae86dc4743202b2cb4d3df98d0bcf949173cecef15ce1127ef852'
# Repeat with Debian instead:
# lab_image='debian:trixie-slim@sha256:a72b4433de1cf7d6bae0c4cee74d0547f58601a643b3375f070c51600d63b6b2'
docker run --rm --init --read-only --network none --user 10001:10001 \
  --cap-drop ALL --security-opt no-new-privileges \
  --tmpfs /tmp:rw,nosuid,nodev,mode=1777 \
  --mount "type=bind,src=$PWD/linux/labs,dst=/lab,readonly" \
  "$lab_image" bash /lab/fundamentals.sh
```

Inspect `docker context show` first; this manual command uses that daemon.
Bind-mount sources must exist on the daemon host. Pulling the image needs
registry connectivity; the running exercise itself has no external network.
No privileged mode, host Docker socket or writable repository mount is needed.
The package tools only inspect installed state; they never refresh/install.

## What must actually pass?

1. Ubuntu/Debian identity and non-root execution.
2. Quoted paths with spaces, copy, move, current directory and file search.
3. Literal filtering, unique sorted records and selected text output.
4. Separated stdout/stderr, expected exit 7, and grep no-match exit 1.
5. Default pipeline behavior compared with explicit pipefail.
6. File mode 600; umask 077 creating 600 files/700 directories.
7. A real denied write to an owned mode-400 file with content preserved.
8. Hard-link inode identity/data after removing the other name; dangling symlink.
9. Trusted archive creation/list/extraction, byte comparison and checksum match.
10. Start one child, signal exactly its PID and wait for Bash's signal exit 143.
11. Exported-variable inheritance and read-only installed-package queries.
12. Reap the child and verify the temporary directory was removed.

The script prints 17 named checks, then cleanup and one `LINUX_SUMMARY` JSON
record only after success. CI independently parses it, checks distro/version,
UID, check count and required PASS lines, and retains only the summary/log for
seven days under `.lab-output/linux/`. Failure exits nonzero and does not emit
a new success summary. Expected command failures are explicitly checked, not
hidden with a blanket success override.

## Explain the result before moving on

- Why does an unquoted variable containing spaces change arguments?
- Why is grep exit 1 expected in one step but not arbitrary failures elsewhere?
- Why can a hard link still read data after a different name is removed?
- Why does umask 077 not make a regular new file executable?
- Why is the displayed kernel not necessarily the distribution's own VM kernel?

This proves general shell/file behavior on two userspaces. It does not prove
full VM boot, GUI behavior, systemd units, host networking, account changes,
package installation/upgrades, disk formatting or DevOps deployment automation.
