# Basic network inspection

An interface connects a system to a network; an IP address identifies it on a
network, routes select a next hop, DNS maps names, and transport ports identify
service endpoints. A successful DNS lookup is not proof an HTTP service works.

| Question | Linux command (if installed) |
| --- | --- |
| Interfaces/addresses | `ip -brief address` |
| Routes | `ip route` |
| Listening TCP/UDP sockets | `ss -lntu` |
| Name resolution via system lookup | `getent hosts localhost` |
| systemd-resolved status | `resolvectl status` (when that service is used) |
| View resolver configuration | `cat /etc/resolv.conf` |
| HTTP response | `curl --fail --show-error --max-time 5 http://127.0.0.1:PORT/` |

`ip`/`ss` are modern Linux inspection tools; older tutorials often use
`ifconfig`/`netstat`, commonly from the optional net-tools package. Their absence
from a minimal install does not mean networking is broken.
[ip reference](https://manpages.ubuntu.com/manpages/noble/man8/ip.8.html) ·
[ss reference](https://manpages.ubuntu.com/manpages/noble/man8/ss.8.html).

`127.0.0.1` is IPv4 loopback; `::1` is IPv6 loopback. A service listening only on
loopback has different reachability from one listening on all interfaces.
Inside a container, localhost belongs to that container's network namespace.
`ping` uses ICMP behavior and can be blocked independently of an otherwise
working TCP service. Inspect the actual protocol/port you need.

Troubleshoot in layers: interface/address → route → name lookup → socket/port →
application response. Read diagnostics before changing firewall or DNS settings.
On Ubuntu, Netplan/systemd-resolved details depend on the installation; do not
replace generated configuration blindly.
[Ubuntu networking](https://ubuntu.com/server/docs/how-to/networking/).

These are general inspection references. The isolated shell exercise runs
with Docker `--network none`, makes no external requests and does not validate
VM network configuration, DNS servers, firewalls or a listening application.
Use [Docker's separate runtime lab](../../docker/labs/README.md) for
already-tested container DNS/HTTP practice.
