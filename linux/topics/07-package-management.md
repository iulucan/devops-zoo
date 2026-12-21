# Packages and updates

A package manager installs and tracks software through configured repositories.
On Ubuntu/Debian, `dpkg` works with installed `.deb` packages and APT resolves
repository dependencies. Do not combine random Ubuntu/Debian release sources.

| Need | Read/query command |
| --- | --- |
| Installed Bash package | `dpkg-query -W bash` |
| Files owned by Bash package | `dpkg -L bash` |
| Package owning a path | `dpkg -S /bin/bash` (path can vary with usr merge) |
| Candidate/installed version | `apt-cache policy bash` |
| Interactive search / description | `apt search bash` / `apt show bash` |
| Simulate installation | `apt-get --simulate install PACKAGE` |

`apt update` refreshes repository metadata; it does not itself upgrade installed
packages. `apt upgrade` changes installed versions. A distribution-release
upgrade is a different operation. Use apt's human interface interactively and
apt-get/apt-cache interfaces where a stable automation contract is needed.
[Debian package reference](https://www.debian.org/doc/manuals/debian-reference/ch02.en.html).

The following are **manual VM examples**, not actions performed by this lab:

```bash
# Inspect the plan/prompts on your disposable VM before confirming.
# sudo apt update
# sudo apt install tree
# sudo apt upgrade
# sudo apt remove tree
```

`remove` and `purge` differ in configuration handling; neither should be assumed
to remove arbitrary user-created data. Inspect proposed dependency removals
before using autoremove. Do not delete package-manager lock files to bypass a
running package operation. Diagnose the process and follow distribution recovery
guidance. Use trusted, correctly signed repositories; disabling signature checks
is not a normal fix.
[Ubuntu package management](https://ubuntu.com/server/docs/how-to/software/package-management/).

The automatic exercise only queries already installed Bash and APT metadata.
It never calls sudo, refreshes package lists, installs/removes packages or
changes your host. Minimal images can lack man, editor, network and process
utilities; a missing command is not proof Linux lacks that capability.
