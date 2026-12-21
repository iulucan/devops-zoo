# Storage, archives and checksums

| Need | Inspect |
| --- | --- |
| Mounted filesystem capacity | `df -h` |
| Directory usage estimate | `du -sh DIRECTORY` |
| Inode capacity | `df -i` |
| Block-device layout | `lsblk -f` (may be limited in containers) |
| Mounted filesystems | `findmnt` |
| File details | `stat FILE` |

`df` describes filesystem-wide capacity; `du` walks visible directory entries.
Their numbers need not match, for example when deleted files remain open.
A filesystem can run out of inodes even with free data blocks. Container mounts
and shared kernels do not represent a full VM's disk layout.
[df](https://manpages.ubuntu.com/manpages/noble/man1/df.1.html) ·
[du](https://manpages.ubuntu.com/manpages/noble/man1/du.1.html).

Work inside a scratch directory you own:

```bash
mkdir -p source restored
printf 'archive practice\n' > source/note.txt
tar -czf notes.tar.gz -C source .
tar -tzf notes.tar.gz                 # inspect before extracting
tar -xzf notes.tar.gz -C restored
cmp source/note.txt restored/note.txt
sha256sum source/note.txt restored/note.txt
```

`tar` creates an archive; gzip compresses it. A checksum detects byte differences
against an expected value; an attacker supplying both a file and checksum can
replace both, so it is not independent proof of authenticity. Only extract
trusted archives into an intended directory and inspect paths/ownership effects.
The lab archives only its own known files and compares restored bytes.
[tar](https://manpages.ubuntu.com/manpages/noble/man1/tar.1.html) ·
[sha256sum](https://manpages.ubuntu.com/manpages/noble/man1/sha256sum.1.html).

Partitioning, formatting, changing mounts and resizing disks can destroy data.
They are outside this first general exercise. Practice them later on disposable
VM disks with a clear recovery plan, not by copying commands onto the laptop.
