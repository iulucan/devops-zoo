# SSH for operational work

SSH has separate questions: which host/address, which identity, whether the host
key is trusted, whether authentication succeeds and what the remote account may
do. A TCP connection alone proves none of the later steps.

```bash
# Parse this fixture and print effective options; no SSH connection is made.
ssh -F linux/devops/examples/ssh_config -G devops-lab
```

The example uses documentation address `training-node.example.invalid` and user `operator`, not a
real server/account configured by this project. It enables `BatchMode`, limits
connection setup with `ConnectTimeout`, selects identities explicitly, requires
host-key checking and disables agent forwarding. More-specific Host entries
belong before broad defaults because the first obtained value commonly wins.
[OpenSSH client config](https://man.openbsd.org/ssh_config).

## When a real connection is separately authorized

- Obtain the host-key fingerprint through an independently trusted channel.
  `ssh-keyscan` collects a key; it does not establish that the key is authentic.
  Investigate a changed fingerprint instead of reflexively deleting known_hosts.
- Use a dedicated account and least privilege, scoped keys/agent lifetimes and
  a deliberate secret store. Never commit a private key or passphrase.
- `BatchMode=yes` avoids password/confirmation prompts hanging automation. A
  connection timeout is not the same as a time budget for the remote command.
- A jump host uses `ProxyJump`; client identity and target identity still need
  verification. Agent forwarding exposes an authentication capability to the
  remote environment and should be enabled only for a justified use case.
- File transfer and a remote service restart are separate changes with separate
  validation/rollback steps. Do not infer success from copying a file alone.

```bash
# Reference shape only; do not run against this placeholder as an exercise:
# ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=yes \
#   VERIFIED_HOST 'id'
```

`ssh -vv` can help distinguish configuration, transport, key negotiation and
authentication failures, but verbose output can expose host/account/path details.
Sanitize logs. Server settings live in sshd_config, distinct from client config;
validate any proposed server change and preserve a working session/recovery path
before a real reload. This lab does not edit sshd or verify remote authentication.
[ssh](https://man.openbsd.org/ssh) ·
[ssh-keyscan](https://man.openbsd.org/ssh-keyscan) ·
[Server configuration](https://man.openbsd.org/sshd_config).
