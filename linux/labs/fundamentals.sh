#!/usr/bin/env bash
# Bounded Ubuntu/Debian exercise: no sudo, installations, external hosts or services.
set -euo pipefail
export LC_ALL=C

[[ $(uname -s) == Linux ]] || { printf 'Use Ubuntu/Debian Linux; macOS/BSD is not this lab.\n' >&2; exit 1; }
[[ $(id -u) -ne 0 ]] || { printf 'Run this exercise as a non-root user.\n' >&2; exit 1; }
source /etc/os-release
[[ $ID == ubuntu || $ID == debian ]] || { printf 'This exercise targets Ubuntu/Debian.\n' >&2; exit 1; }
if [[ -n ${EXPECTED_OS:-} ]]; then
  [[ $ID == "$EXPECTED_OS" ]] || { printf 'Unexpected distribution identity.\n' >&2; exit 1; }
fi
for utility in stat find grep sort uniq wc tar gzip sha256sum cmp dpkg-query apt-cache; do
  command -v "$utility" >/dev/null
done
stat --version | grep -q -F 'GNU coreutils'

checks=0
child=''
scratch=$(mktemp -d /tmp/devops-linux.XXXXXX)
pass() { printf 'PASS %s\n' "$1"; checks=$((checks + 1)); }
finish() {
  result=$?
  trap - EXIT
  if [[ -n $child ]]; then
    kill -TERM "$child" 2>/dev/null || true
    wait "$child" 2>/dev/null || true
  fi
  cd /
  rm -rf -- "$scratch"
  [[ ! -e $scratch ]] || { printf 'Cleanup failed\n' >&2; exit 1; }
  if [[ $result -eq 0 ]]; then
    printf 'PASS owned process and temporary directory cleanup\n'
    printf 'LINUX_SUMMARY {"os_id":"%s","version_id":"%s","uid":%s,"checks":%s,"cleanup_verified":true}\n' \
      "$ID" "$VERSION_ID" "$(id -u)" "$checks"
  fi
  exit "$result"
}
trap finish EXIT

printf 'Distribution: %s %s; kernel: %s; Bash: %s\n' "$ID" "$VERSION_ID" "$(uname -r)" "$BASH_VERSION"
pass distribution-identity
pass non-root-identity
cd "$scratch"
mkdir 'notes with spaces'
printf 'hello\n' > 'notes with spaces/first.txt'
cp -- 'notes with spaces/first.txt' copy.txt
mv -- copy.txt renamed.txt
cmp 'notes with spaces/first.txt' renamed.txt
[[ $(pwd) == "$scratch" ]]
pass quoted-path-copy-move
[[ $(find . -type f -name '*.txt' | wc -l) -eq 2 ]]
pass find-file-pattern
printf 'pear\napple\npear\n' > fruit.txt
[[ $(grep -F -c 'pear' fruit.txt) -eq 2 ]]
[[ $(sort fruit.txt | uniq | wc -l) -eq 2 ]]
[[ $(sed -n '2p' fruit.txt) == apple ]]
pass text-filter-sort-count
if bash -c 'printf "out\n"; printf "err\n" >&2; exit 7' >out.txt 2>err.txt; then
  printf 'Expected fixture exit 7\n' >&2; exit 1
else
  status=$?
fi
[[ $status -eq 7 && $(cat out.txt) == out && $(cat err.txt) == err ]]
pass separate-streams-and-exit-seven
if grep -q -F missing fruit.txt; then
  printf 'Unexpected match\n' >&2; exit 1
else
  status=$?
fi
[[ $status -eq 1 ]]
pass grep-no-match-exit-one
set +o pipefail
if false | true; then :; else exit 1; fi
set -o pipefail
if false | true; then exit 1; else status=$?; fi
[[ $status -eq 1 ]]
pass pipeline-status-with-and-without-pipefail
printf 'private\n' > private.txt
chmod 600 private.txt
[[ $(stat -c %a private.txt) == 600 ]]
pass explicit-private-file-mode
(umask 077; : > masked.txt; mkdir masked-dir)
[[ $(stat -c %a masked.txt) == 600 && $(stat -c %a masked-dir) == 700 ]]
pass umask-file-and-directory-modes
chmod 400 private.txt
if (printf 'forbidden\n' >> private.txt) 2>write-error.txt; then
  printf 'Unexpected write permission\n' >&2; exit 1
fi
[[ $(cat private.txt) == private && -s write-error.txt ]]
pass actual-denied-write-preserves-content
ln renamed.txt hard.txt
[[ $(stat -c %i hard.txt) == "$(stat -c %i renamed.txt)" ]]
rm -- renamed.txt
[[ $(cat hard.txt) == hello ]]
pass hard-link-survives-other-name-removal
ln -s 'notes with spaces/first.txt' symbolic.txt
[[ $(cat symbolic.txt) == hello ]]
rm -- 'notes with spaces/first.txt'
[[ -L symbolic.txt && ! -e symbolic.txt ]]
pass dangling-symbolic-link
mkdir source restored
printf 'archive practice\n' > source/note.txt
tar -czf notes.tar.gz -C source .
tar -tzf notes.tar.gz | grep -q -F './note.txt'
tar -xzf notes.tar.gz -C restored
cmp source/note.txt restored/note.txt
[[ $(sha256sum source/note.txt | cut -d ' ' -f 1) == "$(sha256sum restored/note.txt | cut -d ' ' -f 1)" ]]
pass archive-roundtrip-and-checksum
sleep 30 &
child=$!
# Bash may still be preparing the asynchronous child immediately after $!.
# Wait for exec(sleep) before TERM so the test cannot race child signal setup.
child_command=''
for attempt in {1..100}; do
  if IFS= read -r child_command < "/proc/$child/comm" && [[ $child_command == sleep ]]; then
    break
  fi
  sleep 0.01
done
[[ $child_command == sleep ]]
kill -0 "$child"
kill -TERM "$child"
if wait "$child"; then exit 1; else status=$?; fi
child=''
[[ $status -eq 143 ]]
pass owned-child-signal-and-wait
export LAB_COLOR=blue
[[ $(bash -c 'printf "%s" "$LAB_COLOR"') == blue ]]
pass exported-variable-inheritance
[[ $(dpkg-query -W -f='${db:Status-Status}' bash) == installed ]]
apt-cache policy bash > package-policy.txt
grep -q -F 'Installed:' package-policy.txt
pass installed-package-read-queries
