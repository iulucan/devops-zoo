# Operational runbook and quick reference

## Readiness failure after a change

1. Identify the affected app/version, time window, caller and recent change.
2. Inspect its state/exit, recent relevant logs, actual listener and health body.
3. Preserve the evidence needed to explain the failure; sanitize credentials.
4. Choose the smallest tested recovery. A known release rollback needs a viable
   prior artifact and compatible data; verify the recovered application afterward.
5. Record the trigger, checks, recovery and remaining uncertainty in the issue.

```mermaid
flowchart LR
  A[Validate candidate] --> B[Publish atomic pointer]
  B --> C[Restart or reload owned app]
  C --> D{Expected health and version?}
  D -->|yes| E[Record verified result]
  D -->|no| F[Select known prior version]
  F --> G[Explicit rollback and restart]
  G --> H[Verify recovered health]
```

This diagram describes the local lab's verifier. The reusable publisher handles
file publication/rollback only; it does not operate a real service or traffic router.

| Need | Command / check |
| --- | --- |
| Full bounded exercise | `python3 linux/devops/lab/verify_operations.py` |
| Release syntax | `bash -n linux/devops/scripts/release.sh` |
| Publish fixture | `bash .../scripts/release.sh publish "$owned_root" v1 .../lab/app.py` |
| Inspect active pointer | `readlink "$owned_root/current"` |
| Roll back existing version | `bash .../scripts/release.sh rollback "$owned_root" v1` |
| Probe local health/version | `python3 .../scripts/probe.py http://127.0.0.1:PORT/healthz v1` |
| Whole-command budget | `timeout --kill-after=1s 5s COMMAND` |
| Offline SSH config | `ssh -F linux/devops/examples/ssh_config -G devops-lab` |
| Offline unit/timer validation | `systemd-analyze --man=no verify FILE.service FILE.timer` |
| Service exit/state on VM | `systemctl show UNIT -p Result -p ExecMainStatus -p ActiveState` |
| Recent unit logs | `journalctl -u UNIT --since '15 minutes ago' --no-pager` |
| Listener/process | `ss -ltn` / `ps -p PID -o pid,ppid,comm,stat` |
| Space/inodes | `df -h PATH` / `df -i PATH` |

`...` is a path placeholder, not an executable path to copy literally. Full
publisher setup is in the [release guide](releases.md). The probe is intentionally
loopback-only; SSH examples use documentation addresses. Commands referencing
real units, accounts, disks and external hosts require their own scoped exercise.

| Observed result | Interpretation / next step |
| --- | --- |
| Publisher exit 64 | Invalid input/root/ownership; inspect the supplied private lab root |
| Publisher exit 65 | Missing/corrupt/changed immutable release; preserve prior state and inspect |
| Publisher exit 75 | Another cooperative writer holds the lock; wait/diagnose, do not remove it |
| Syntax validation failure | Candidate refused and staging cleaned; active pointer preserved |
| `result=noop` | Verified desired version is already selected; lab checks bytes and mtimes |
| Probe exit 1 | Bounded attempts did not find exact health/version; inspect the app |
| Probe exit 2 | Invalid URL/version/options; remote hosts are refused before connection |
| GNU timeout 124 | Command exceeded the ordinary timeout; distinguish other exit statuses |
| SSH -G succeeds | Effective client configuration parsed; no remote login established |
| systemd verify succeeds | Unit definitions validated; no service/timer runtime proven |

Avoid blind restarts, recursive chmod 777, clearing lock files, disabling TLS/
host-key checks and dumping secrets into diagnostic artifacts. The lab retains
controlled fixture logs only and checks child/path cleanup before success.
