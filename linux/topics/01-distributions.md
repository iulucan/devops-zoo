# Kernel, distributions, Ubuntu and Debian

The kernel manages processes, memory, devices and networking. A distribution
combines a kernel, libraries, utilities, package repositories and policies into
a usable operating system. A terminal is an interface; a shell interprets
commands. Bash is one shell, not the kernel or the whole distribution.

| Family / example | Package ecosystem / useful distinction |
| --- | --- |
| Debian | `.deb`, dpkg/APT; community distribution with stable/testing/unstable channels |
| Ubuntu | Debian-derived; `.deb`, dpkg/APT; its own repositories and release/support policy |
| Fedora / RHEL family | RPM packages and DNF; release/support policies vary by product |
| Alpine | apk, musl and BusyBox; common minimal-container differences |
| Arch | pacman; rolling-release workflow |

Ubuntu and Debian share many commands but are not interchangeable repository
sources. Do not mix their package repositories. `testing` and `unstable` are
Debian development channels, not labels to choose automatically for a beginner.
[Debian introduction](https://www.debian.org/intro/about) ·
[Debian releases](https://www.debian.org/releases/).

As checked 2026-11-05, Debian 13 **trixie** is stable; Ubuntu **26.04 LTS** is
an LTS release. This lab intentionally uses supported Ubuntu **24.04 LTS** and
Debian 13 userspaces. LTS means a release/support model, not that every package
has the same coverage forever. Consult the current support tables for your
release, repository and subscription rather than copying an EOL date blindly.
[Ubuntu release cycle](https://ubuntu.com/about/release-cycle).

```bash
cat /etc/os-release       # distribution/userspace identity
uname -srm                # kernel name/release/architecture
printf '%s\n' "$SHELL"    # often the login shell, not proof of the active shell
printf '%s\n' "$BASH_VERSION"  # Bash-only variable, when actually running Bash
```

Inside a container, `/etc/os-release` describes the image's userspace while
`uname` reports the shared kernel. A successful Debian-container test is not a
Debian kernel installation/boot test. Use a VM when learning boot, storage
partitioning, service supervision or system upgrades.

Other-family references: [Fedora docs](https://docs.fedoraproject.org/) ·
[Alpine package management](https://wiki.alpinelinux.org/wiki/Alpine_Package_Keeper) ·
[Arch pacman](https://wiki.archlinux.org/title/Pacman).
