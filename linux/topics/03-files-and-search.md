# Files, directories, search and links

Learn the location before modifying it. `/etc` holds system configuration,
`/home` ordinary home directories, `/var` variable data, `/tmp` temporary data,
`/usr` much installed software, `/proc` process/kernel views and `/dev` device
interfaces. Modern systems may merge `/bin` and `/sbin` into `/usr` paths.
[Filesystem hierarchy](https://manpages.ubuntu.com/manpages/noble/man7/hier.7.html).

Use only your own fresh practice directory in these examples:

```bash
scratch=$(mktemp -d /tmp/linux-practice.XXXXXX)
cd "$scratch"
mkdir -p notes backup
printf 'hello\n' > 'notes/first note.txt'
cp -- 'notes/first note.txt' backup/copy.txt
mv -- backup/copy.txt backup/renamed.txt
ls -la notes backup
find . -type f -name '*.txt' -print
find . -type f -name '*.txt' -exec grep -nH -F 'hello' {} +
```

Quote the `find` name pattern so your current shell does not expand it first.
Use null-separated interfaces for arbitrary filenames, such as `find ... -print0`
and compatible `xargs -0`. Do not parse `ls` output into shell loops.
[Find reference](https://manpages.ubuntu.com/manpages/noble/man1/find.1.html).

```bash
ln 'notes/first note.txt' hard.txt
ln -s 'notes/first note.txt' symbolic.txt
stat --format='%i %h %n' 'notes/first note.txt' hard.txt
readlink symbolic.txt
```

A hard link names the same inode; a symbolic link stores a path to its target.
Removing one hard-link name does not remove the other name's data. A symlink
can become dangling when its target path disappears. Hard links generally
cannot cross filesystems.
[ln reference](https://manpages.ubuntu.com/manpages/noble/man1/ln.1.html).

`rm` normally bypasses a desktop trash folder. Preview paths and prefer scoped
operations; practice `rm -- backup/renamed.txt` rather than recursive removal
of guessed directories. The automatic lab removes only the directory it created.
