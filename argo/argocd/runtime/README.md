# Argo CD Core runtime lab

A disposable lab for public Git reconciliation, app-of-apps, HTTP checks, manual
drift detection/repair, AppProject denial and recovery through a real Git revert.
The public source needs no Git credentials; this lab does not prove private-repository authentication.

## Verification boundary

The [runtime recipe](../../../github-actions/workflow-examples/argocd-live.yml)
is preserved as a reference and is not enabled in public Actions. Its scripts
require isolated Linux amd64 CI, local Docker and a disposable kind cluster.
No live runtime pass is claimed for this public copy. Review logs/artifact
handling before enabling it; raw diagnostics can contain environment details.

## Source map

| File | Role |
| --- | --- |
| [revisions.json](revisions.json) | This repository's exact healthy, broken and reverted commits |
| [desired/](desired/configmap.yaml) | Public-safe workload fixtures |
| [parent.yaml](parent.yaml) | Parent Application with the bootstrap chart source |
| [bootstrap-chart/](bootstrap-chart/Chart.yaml) | Restricted manual child Application |
| [verify_live.py](verify_live.py) | Actual sync, drift, failure, HTTP, recovery and cleanup checks |
| [support.py](support.py) | Owned cluster helpers; public Git without a credential Secret |
| [test_source_contracts.py](test_source_contracts.py) | Offline history and Helm contracts |
| [core-lock.json](core-lock.json) | Pinned Core release and checked download digest |

```bash
# Requires Git history, Helm and the YAML dependency.
python3 -m unittest discover -s argo/argocd/runtime -p test_source_contracts.py -v
```

A live run applies the healthy fixture, detects/repairs replica drift, rejects a
forbidden destination, selects a real broken commit that exits 42, and selects
its revert to restore HTTP. Manual sync policy deliberately exposes each step.
Application deletion omits finalizers; the lab checks that workloads survive,
then explicitly removes its owned namespace and cluster. Cleanup runs on failure too.

[Public Git and Core](public-git-and-core.md) · [Fault and recovery](fault-and-recovery.md) ·
[Troubleshooting](troubleshooting.md)
