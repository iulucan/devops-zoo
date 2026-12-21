# Layered operational diagnostics

Capture the symptom, timestamp/timezone, affected scope and recent change first.
Prefer a few targeted read-only observations to collecting a full environment
or restarting everything. Decide what a result proves before acting on it.

## Process, CPU and memory

```bash
# Replace PID with the owned/authorized process; omit full arguments by default.
ps -p PID -o pid,ppid,comm,stat,etimes,%cpu,rss
uptime
vmstat 1 5
free -h
cat /proc/pressure/cpu
cat /proc/pressure/memory
```

Use interval samples and a baseline. Load average is not CPU percentage; blocked
work can contribute. In vmstat, the first report generally summarizes since boot,
while subsequent reports describe sampling intervals. RSS is one memory measure,
not all resources attributable to a service. `MemAvailable` estimates usable headroom;
a small `MemFree` alone does not prove an incident.
[vmstat](https://manpages.ubuntu.com/manpages/noble/man8/vmstat.8.html) ·
[Memory fields](https://manpages.ubuntu.com/manpages/noble/man5/proc_meminfo.5.html).

A container's host-level `/proc` observations can differ from its cgroup limits.
Identify its actual cgroup before reading `memory.current`, `memory.max` or
`memory.events`. A value of `max` differs from a numeric cap; an OOM counter and
application exit need correlation. Do not change resource limits as an untested
response to a single snapshot.
[Kernel cgroup v2](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html).

## Storage and permissions

```bash
df -h PATH
df -i PATH
du -sh DIRECTORY
stat PATH
namei -l PATH                 # directory-by-directory access inspection
# If installed/authorized: lsof +L1   # open files whose names were removed
```

Check the correct filesystem, bytes and inodes, mount flags, runtime UID/GID,
parent-directory access and a service's sandbox. Open deleted files can retain
space; rotating/deleting a log does not necessarily make its process close it.
Archive/checksum/restore practice is in the [general storage guide](../../topics/09-storage-and-archives.md).

## DNS, transport, TLS and HTTP

```bash
ip -brief address
ip route
getent hosts HOST
ss -ltn
curl --fail --show-error --connect-timeout 2 --max-time 5 \
  http://127.0.0.1:PORT/healthz
```

A route, DNS lookup, TCP listener, TLS handshake and application readiness are
separate observations. HTTP 200 can still be the wrong version or payload.
Check the expected response and version. For HTTPS, inspect hostname, trust chain
and system clock; bypassing certificate verification hides evidence instead of
establishing a valid endpoint. HTTP/socket timeouts and total-command deadlines
also have different semantics.
[ss](https://manpages.ubuntu.com/manpages/noble/man8/ss.8.html) ·
[curl](https://manpages.ubuntu.com/manpages/noble/man1/curl.1.html).

The [probe](../scripts/probe.py) only accepts `http://127.0.0.1:PORT/healthz`,
disables environment proxies and redirects, limits attempts/socket wait and
checks exact JSON/version. It is a local fixture helper, not a general URL monitor.
Wrap it with GNU timeout for a separate overall wall-clock budget if needed.
CI checks one owned process/listener and basic resource-read availability;
it does not validate a real performance incident, external DNS/TLS or OOM recovery.
