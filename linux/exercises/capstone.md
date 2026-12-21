# Capstone · recover a release report

[Workbook](README.md) · [Permissions](05-permissions.md) · [Streams](04-text-and-pipelines.md) · [Worksheet](progress-template.md)

> **Scenario:** a release job exits 23 and leaves the previous report in place.
> Diagnose the evidence, repair the smallest owned resource and verify recovery.

This is a local file-report fixture, not a deployed application or systemd
service. Use Bash/GNU tools on Ubuntu/Debian as a non-root user. No daemon,
package installation, external request or privileged command is needed.

## Predict first

The job reads `version.txt` containing `v1`, counts three newline-terminated
records in `items.txt`, and writes `report.txt`. The output is owned by the
current user, mode **400**, and initially contains `previous report`.

```bash
if ! printf 'release=%s count=%s\n' "$version" "$count" > report.txt; then
    printf 'ERROR report output is not writable\n' >&2
    exit 23
fi
```

1. Which operation fails before printf writes the new report?
2. Should the previous content be truncated by this failed write-open?
3. Which evidence separates an output permission problem from missing inputs?
4. What minimum mode permits this owner to read and write the report?
5. Which exact output and status would demonstrate recovery?

<details>
<summary>Diagnosis and smallest repair</summary>

The shell cannot open the existing file for writing as this non-root owner.
The failed open leaves its previous contents intact. Inspect identity, file and
parent directory permissions, the error log and the actual exit status. In this
controlled fixture, the parent permits traversal and the input reads succeed.
Use `chmod 600 report.txt` to restore owner read/write while keeping group and
other access absent. The successful job exits zero and writes exactly
`release=v1 count=3` followed by a newline. Broadening every file to 777 or
rerunning as root obscures the cause and changes the access contract.

</details>

## Independent manual round

Run this complete setup block in a dedicated Bash session. It creates a fresh
temporary directory; retain its printed path if you interrupt the session.

```bash
set -eu
test "$(uname -s)" = Linux
test "$(id -u)" -ne 0
capstone_work=$(mktemp -d /tmp/linux-manual-capstone.XXXXXX)
trap 'cd /; rm -rf -- "$capstone_work"' EXIT
cd "$capstone_work"
printf 'Workspace: %s\n' "$capstone_work"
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
if bash report.sh >broken.out 2>broken.log; then
    printf 'Unexpected success; inspect your user and permissions\n'
else
    printf 'Broken exit: %s\n' "$?"
fi
id
stat -c '%a %U %n' . report.txt
cat broken.log
cat report.txt
```

Predict the repair before revealing the solution above. Apply it **only inside
this workspace**, rerun the job, capture its status, and compare the content.
Record your evidence before exiting the dedicated shell; its EXIT trap removes
only this new workspace. Run `test ! -e /tmp/YOUR-EXACT-PRINTED-PATH` from the
parent shell to confirm cleanup, replacing the entire example path.

<details>
<summary>Recovery commands for the same dedicated shell</summary>

```bash
chmod 600 report.txt
if bash report.sh >recovered.out 2>recovered.log; then
    printf 'Recovered exit: 0\n'
else
    printf 'Recovered exit: %s\n' "$?"
fi
test "$(cat report.txt)" = 'release=v1 count=3'
test ! -s recovered.log
stat -c '%a %n' report.txt
cat recovered.out
```

</details>

## Repeatable implementation check

From the repository root in a separate Linux session:

```bash
bash linux/exercises/capstone.sh
```

The driver creates its own workspace, asserts exit 23 and preserved content,
repairs only the output mode, asserts exact recovery and verifies cleanup before
emitting one `LINUX_CAPSTONE` JSON summary. CI runs this on both existing
Ubuntu/Debian images with no network and no privileges. Passing the driver
demonstrates fixture behavior; mark personal practice `observed` if following
the solution and `reproduced` only after explaining and repeating independently.

[Record your evidence](progress-template.md) · [Linux charts](../../docs/progress/linux.md)
