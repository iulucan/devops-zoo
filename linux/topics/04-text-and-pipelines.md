# Text, streams, redirection and pipelines

Programs commonly read standard input (descriptor 0), write standard output (1)
and report diagnostics on standard error (2). The shell can redirect these
streams independently. `>` truncates/creates a file; `>>` appends.

```bash
printf 'pear\napple\npear\n' > fruit.txt
cat fruit.txt
head -n 2 fruit.txt
tail -n 1 fruit.txt
sort fruit.txt | uniq -c
wc -l < fruit.txt
grep -n -F 'pear' fruit.txt
sed -n '1,2p' fruit.txt
printf 'date\n' >> fruit.txt
```

`grep -F` searches a literal pattern. Without `-F`, patterns may be regular
expressions. `uniq` groups adjacent repeated lines; sort first when you want
counts across the whole file. `wc -l` counts newline characters, not arbitrary
unterminated text records.
[grep](https://manpages.ubuntu.com/manpages/noble/man1/grep.1.html) ·
[sort](https://manpages.ubuntu.com/manpages/noble/man1/sort.1.html) ·
[sed](https://manpages.ubuntu.com/manpages/noble/man1/sed.1.html).

```bash
bash -c 'printf "out\n"; printf "err\n" >&2' >out.txt 2>err.txt
bash -c 'printf "out\n"; printf "err\n" >&2' >both.txt 2>&1
```

Redirections are processed left to right: `2>&1 >out.txt` differs from
`>out.txt 2>&1`. `|` normally connects stdout to the next command; it does not
silently include stderr.

```bash
if grep -q -F 'missing' fruit.txt; then
  printf 'found\n'
else
  result=$?
  printf 'grep exit: %s\n' "$result"
fi
```

Exit status 0 conventionally means success. For grep, 1 means no match and 2
normally means error; check the command's contract. `$?` is replaced by each
subsequent command's status, so capture it immediately. Bash normally reports
a pipeline's last command status; `set -o pipefail` makes a failing earlier
stage visible. `set -e` has contextual exceptions and is not a substitute for
handling expected failures. The lab tests these outcomes explicitly.
[Bash execution/streams](https://manpages.ubuntu.com/manpages/noble/man1/bash.1.html).
