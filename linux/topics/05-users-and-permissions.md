# Users, groups, permissions and umask

A process runs with user/group identities. File mode bits separately describe
owner, group and other access. Names are mapped to numeric UID/GID; a container
can use a numeric UID with no named account entry.

```bash
id
whoami                         # can fail for an unnamed numeric container UID
getent passwd                  # account lookup; do not edit passwd files by hand
getent group
ls -ld .
stat --format='%U %G %a %n' FILE
```

For a regular file, `r/w/x` means read/write/execute. For a directory, these
mean list names/change directory entries/traverse. Deleting a filename mainly
depends on its parent directory's permissions, not only the file's own mode.
ACLs and security modules can add further constraints.

| Mode | Typical meaning |
| --- | --- |
| `600` | Owner reads/writes; group/others have no mode-bit access |
| `640` | Owner reads/writes; group reads |
| `644` | Owner reads/writes; everyone else reads |
| `700` | Owner-only directory access or executable access |
| `750` | Owner full; group read/execute |
| `755` | Owner full; others read/execute |

```bash
printf 'private note\n' > private.txt
chmod 600 private.txt
chmod u+x script.sh            # only when this is your intended executable
umask                          # inspect current creation mask
(umask 077; : > new-private.txt; mkdir new-private-dir)
```

Umask removes requested permission bits; it does not grant executable bits to
ordinary newly created files. In the lab, umask 077 yields 600 files and 700
directories. Avoid blanket `chmod -R 777`. `chown` changes ownership and often
requires privilege; this exercise does not change owners or system accounts.

`sudo` runs authorized commands under another identity. Understand the specific
operation and target first; avoid a permanent root shell. Account creation,
sudo policy, ACLs and privileged administration belong to later VM practice.
[chmod](https://manpages.ubuntu.com/manpages/noble/man1/chmod.1.html) ·
[Ubuntu user management](https://ubuntu.com/server/docs/how-to/security/user-management/).
