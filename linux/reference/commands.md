# Linux command quick reference

[Ordered fundamentals](../README.md) · [Practice lab](../labs/README.md)

| Goal | Reach for |
| --- | --- |
| Distribution / kernel | `cat /etc/os-release` / `uname -srm` |
| Help / command lookup | `man COMMAND`, `help BUILTIN`, `command -v COMMAND` |
| Location / entries | `pwd`, `ls -la`, `cd PATH` |
| Create / copy / rename | `mkdir -p DIR`, `cp -- SOURCE DEST`, `mv -- SOURCE DEST` |
| Find files / literal text | `find DIR -type f -name '*.txt'`, `grep -n -F PATTERN FILE` |
| Read text | `cat FILE`, `head -n 10 FILE`, `tail -n 10 FILE`, `less FILE` |
| Transform / count | `sed -n '1,5p' FILE`, `sort FILE`, `uniq -c`, `wc -l` |
| Streams | `>out`, `>>out`, `2>err`, `>combined 2>&1`, `producer | consumer` |
| Identity / mode | `id`, `ls -l FILE`, `stat FILE`, `chmod 600 FILE`, `umask` |
| Processes / jobs | `ps -ef`, `jobs -l`, `sleep 30 &`, `kill -TERM PID`, `wait PID` |
| Installed package / candidate | `dpkg-query -W PACKAGE`, `apt-cache policy PACKAGE` |
| Addresses / routes / sockets | `ip -brief address`, `ip route`, `ss -lntu` |
| Filesystem / directory usage | `df -h`, `df -i`, `du -sh DIR` |
| Archive / list / extract | `tar -czf A.tar.gz -C DIR .`, `tar -tzf A.tar.gz`, `tar -xzf A.tar.gz -C DIR` |
| Compare / digest | `cmp FILE_A FILE_B`, `sha256sum FILE` |
| systemd VM inspection | `systemctl status UNIT`, `journalctl -u UNIT --since '15 minutes ago'` |

Always quote variable paths: `"$path"`. `--` ends options where supported.
Paths like `/`, `/etc` and a user's home are not scratch directories. Read
permission and ownership errors rather than using recursive mode 777.

| Symptom | Useful distinction |
| --- | --- |
| Command not found | Wrong PATH or package absent; minimal containers omit tools |
| Permission denied | File mode, directory traversal, identity, mount flags, ACL/security policy |
| Script works in Bash, fails under sh | Shell-specific syntax; use the intended interpreter |
| Pipeline hides an earlier failure | Bash's default last-stage status vs `pipefail` |
| grep returned 1 | No match is different from an execution error |
| Data gone after container removal | Container layer vs a separately managed persistent volume |
| systemctl cannot contact system manager | Check whether this is a booted systemd VM or plain container |
| Disk says full | Inspect bytes and inodes, mounts and open deleted files |
| macOS output differs | BSD/GNU options and shell versions differ; verify on Linux |

This reference includes commands beyond the automatic exercise. See each topic
for prerequisites, official manuals and the distinction between tested shell
behavior and unperformed administration. DevOps-specific automation comes later.
