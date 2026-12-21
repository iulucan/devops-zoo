#!/usr/bin/env bash
# Disposable fixture: predict a failure, repair the owned file, verify recovery.
set -euo pipefail
export LC_ALL=C
[[ $(uname -s) == Linux ]] || { printf 'Use Ubuntu/Debian Linux.\n' >&2; exit 1; }
[[ $(id -u) -ne 0 ]] || { printf 'Use a non-root user.\n' >&2; exit 1; }
command -v stat >/dev/null
stat --version | grep -q 'GNU coreutils'
work=$(mktemp -d /tmp/linux-capstone.XXXXXX)
finish() {
    result=$?
    trap - EXIT
    cd /
    rm -rf -- "$work"
    [[ ! -e $work ]] || { printf 'Cleanup failed\n' >&2; exit 1; }
    if [[ $result -eq 0 ]]; then
        printf 'LINUX_CAPSTONE {"broken_status":23,"recovered_status":0,"report":"release=v1 count=3","cleanup_verified":true}\n'
    fi
    exit "$result"
}
trap finish EXIT
cd "$work"
printf 'v1\n' > version.txt
printf 'alpha\nbeta\ngamma\n' > items.txt
printf 'previous report\n' > report.txt
chmod 400 report.txt
cat > report.sh <<'BASH'
#!/usr/bin/env bash
set -euo pipefail
version=$(cat version.txt)
count=$(wc -l < items.txt)
if ! printf 'release=%s count=%s\n' "$version" "$count" > report.txt; then
    printf 'ERROR report output is not writable\n' >&2
    exit 23
fi
printf 'INFO report generated\n'
BASH
bash -n report.sh
printf 'Mode before repair: %s\n' "$(stat -c %a report.txt)"
if bash report.sh >broken.out 2>broken.log; then
    printf 'Expected denied write\n' >&2; exit 1
else
    broken_status=$?
fi
[[ $broken_status -eq 23 ]]
grep -F 'ERROR report output is not writable' broken.log
[[ $(cat report.txt) == 'previous report' ]]
printf 'PASS denied write preserved previous report; exit=%s\n' "$broken_status"
# Repair only the owned output file; the fixture never uses sudo or chmod 777.
chmod 600 report.txt
bash report.sh >recovered.out 2>recovered.log
[[ $(stat -c %a report.txt) == 600 ]]
[[ $(cat report.txt) == 'release=v1 count=3' ]]
[[ ! -s recovered.log ]]
grep -F 'INFO report generated' recovered.out
printf 'PASS recovered report: %s\n' "$(cat report.txt)"
