# 08 · Network inspection

[← Previous](07-packages.md) · [Station map](README.md#station-map) · [Next →](09-storage.md)

> **Goal:** Separate name resolution, reachability and application behavior.

[Read the lesson first](../topics/08-networking.md) · **5 questions / 10 points**

Try each answer before revealing its explanation. Scores measure your explanation; running the mini challenge is recorded separately.

### LNX-08.1 · Does a successful DNS lookup prove an HTTP service works?

<details>
<summary>Reveal answer and reasoning</summary>

No. Resolution, routing, TCP connection, TLS and the HTTP response are separate stages. Test the actual endpoint and protocol after identifying which stage failed.

</details>

### LNX-08.2 · What does a listener bound to 127.0.0.1 mean?

<details>
<summary>Reveal answer and reasoning</summary>

It accepts connections through IPv4 loopback in that network namespace. It is not automatically reachable via an external interface or another container namespace.

</details>

### LNX-08.3 · What do `ip route` and `ss -lntu` inspect?

<details>
<summary>Reveal answer and reasoning</summary>

ip route shows routing information. ss with these options lists listening TCP/UDP sockets numerically. Neither command by itself proves an application returns a correct response.

</details>

### LNX-08.4 · If ping fails, must HTTPS also fail?

<details>
<summary>Reveal answer and reasoning</summary>

No. ICMP can be filtered independently of TCP/HTTPS. Use a bounded request to the intended service rather than treating ping as a universal health test.

</details>

### LNX-08.5 · Are ifconfig and netstat absent because networking support was removed?

<details>
<summary>Reveal answer and reasoning</summary>

Often they simply belong to the optional net-tools package. ip and ss are common modern Linux alternatives. Tool availability depends on the image/package set.

</details>

## Mini challenge

Run on Ubuntu/Debian in Bash as a non-root user. This complete block creates a fresh private workspace, then removes only that workspace on exit. Inspection commands read local environment data; redact it before sharing.

```bash
(
set -eu
work=$(mktemp -d /tmp/linux-practice.XXXXXX)
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
# Keep environment-specific addresses in the private scratch directory.
cat /etc/hosts > hosts.txt
cat /etc/resolv.conf > resolver.txt
test -s hosts.txt
if command -v getent >/dev/null; then getent hosts localhost > local-lookup.txt; fi
if command -v ip >/dev/null; then ip -brief address > interfaces.txt; ip route > routes.txt; fi
if command -v ss >/dev/null; then ss -lntu > sockets.txt; fi
printf 'Local network inspection completed; address values are not printed.\n'
)
```

<details>
<summary>Compare your observation</summary>

Local inspection writes only temporary files and prints no environment-specific
address values into CI logs. Optional tools may be absent. For an interactive
private VM session, inspect the scratch files before leaving the subshell; its
EXIT trap removes them. This performs no external request, firewall edit or DNS
server validation.

</details>

## Tip / trick

On a disposable VM with curl installed, use `curl --fail --show-error --max-time 5 URL` for an explicitly chosen endpoint. A timeout and an HTTP error indicate different failure stages.

## Record and continue

Record question scores in order for station **08**: `null` / `0` / `1` / `2`. Mark the mini challenge `not_run`, `observed` or `reproduced` from what you actually did. [Worksheet](progress-template.md) · [Linux charts](../../docs/progress/linux.md).

[Official reference](https://manpages.ubuntu.com/manpages/noble/man8/ss.8.html) · [Project commands](../reference/commands.md)

[← Previous](07-packages.md) · [Next →](09-storage.md)
