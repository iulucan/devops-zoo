# Local release publication and rollback

The lab layout is intentionally small:

```text
/tmp/devops-linuxops.XXXXXX/
  .linux-devops-owned
  .deploy.lock
  releases/v1/{app.py,VERSION,SHA256SUMS}
  releases/v2/{app.py,VERSION,SHA256SUMS}
  current -> releases/v2
```

The root must be a fresh private directory owned by the invoking non-root user,
with the exact lab marker. The publisher refuses unknown roots, symlinked managed
paths and versions outside `vN`. It is a controlled local fixture, not a security
boundary against someone who owns and edits the directory/scripts.

```bash
# Manual exploration on Linux; keep the resulting root for your lab commands.
owned_root=$(mktemp -d /tmp/devops-linuxops.XXXXXX)
printf 'devops-zoo:linux-ops\n' > "$owned_root/.linux-devops-owned"
bash linux/devops/scripts/release.sh publish "$owned_root" v1 \
  linux/devops/lab/app.py
readlink "$owned_root/current"
bash linux/devops/scripts/release.sh publish "$owned_root" v1 \
  linux/devops/lab/app.py  # result=noop
```

## What the publisher guarantees within this lab

1. Validate arguments/ownership and acquire a nonblocking cooperative lock.
2. Stage the source, check Python syntax, generate version/checksum metadata.
3. Move a new version into the release directory; an existing version must
   have matching metadata/checksum/source. Different bytes under v1 are refused.
4. Create a temporary symlink and rename it over `current` on the same local
   filesystem. A reader sees the old or new pointer; the operation does not
   consist of deleting current and leaving a gap.
5. Report a no-op if the same verified release is already active. Clean stage/
   temporary link files on a failed invocation.

A same-filesystem atomic rename concerns visibility of a directory entry; it
is not a transaction for a whole application/database, cross-filesystem move,
backup or proof of power-loss durability. Source hashes identify bytes and do
not authenticate an untrusted publisher.
[rename semantics](https://manpages.ubuntu.com/manpages/noble/man2/rename.2.html).

## Readiness and rollback are separate steps

Changing `current` does not restart a process that already opened old code.
The verifier deliberately restarts its owned fixture after switching a version.
It checks exact health JSON and version, not only a listening port or HTTP 200.
An unhealthy v3 returns HTTP 503; the verifier stops that fixture and runs:

```bash
bash linux/devops/scripts/release.sh rollback "$owned_root" v2
```

That command requires an existing verified v2. The verifier restarts it and
checks recovered HTTP before reporting success. Repeating the rollback is a
no-op; a missing target fails without changing the active version. The reusable
publisher itself does **not** decide health or perform an implicit rollback.

For real services, plan process reload/restart, readiness, traffic routing,
backward-compatible schema changes and rollback ownership separately. A code
rollback cannot generally undo a destructive database migration. Keep prior
artifacts until the agreed retention point; do not turn cleanup into a global
`rm`/prune operation. The complete verifier finally removes its own root and
processes; the manual root above remains yours to inspect and clean deliberately.
