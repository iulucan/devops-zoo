# Terminal, help, paths and quoting

A command line commonly has a program, options and arguments. Paths beginning
with `/` are absolute; relative paths are resolved from the current directory.
`.` means this directory, `..` its parent, and `~` expands to your home in
appropriate shell contexts. A path beginning with a dot is conventionally hidden.

```bash
pwd
ls -la
cd /tmp
cd ..
cd -                    # return to the previous directory
command -v bash         # which executable would be selected?
type cd                 # cd is normally a shell builtin
bash --version
man ls                  # may require manpages in a minimal image
help cd                 # Bash builtin help
ls --help               # GNU utility help; not universal on BSD/macOS
```

`PATH` is the command-search list. A script in the current directory usually
requires `./script.sh`; the directory is not automatically trusted through PATH.
Do not add arbitrary writable directories to the front of PATH.

```bash
name='hello world'
printf '%s\n' "$name"    # one argument; expansions happen
printf '%s\n' '$name'    # literal dollar sign and name
mkdir -p './practice with spaces'
cd './practice with spaces'
```

Quote variable expansions used as paths: `"$path"`. Unquoted expansions can
split words and expand wildcard characters. `*` is expanded by the shell before
the program receives arguments; single quotes usually prevent that expansion.
Use `--` where supported when a filename might look like an option:
`ls -- '-example'`. Prefer `printf` when exact output matters.

`Ctrl+C` usually interrupts the foreground process; `Ctrl+D` signals end-of-input
in common terminal use. Tab completion and history save typing, but history can
retain secrets. Avoid placing passwords/tokens in commands.
[Debian terminal tutorial](https://www.debian.org/doc/manuals/debian-reference/ch01.en.html) ·
[Bash manual](https://manpages.ubuntu.com/manpages/noble/man1/bash.1.html).
