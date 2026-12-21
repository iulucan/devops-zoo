# Workflows security, artifacts and platform boundaries

## Three identities

The submitting client needs permission to create/read Workflow resources. The
controller needs to orchestrate resources in its managed namespace. The task pod
uses its own ServiceAccount. Do not reuse cluster-admin as a task identity.

[rbac.yaml](examples/rbac.yaml) gives `lab-runner` only `create` and `patch` on
`workflowtaskresults.argoproj.io`, the executor reporting permissions used by these
container templates. It grants no Secret reads, Deployment creation or pod
deletions. CI checks allowed and denied permissions using impersonation. More
powerful template types (for example Kubernetes resource operations) need their
own carefully reviewed rules; this minimal role is not universal for every task.

The task runs as UID/GID 10001, drops capabilities, disables privilege escalation
and uses a read-only root filesystem. A mounted emptyDir provides `/tmp` for
output files. `fsGroup` makes shared writable storage usable by the executor.
Resource requests/limits and deadlines keep the toy tasks bounded. Add namespace
ResourceQuota/LimitRange and appropriate network policies for a shared platform.

Do not mount the host Docker socket or privileged Docker-in-Docker into an
untrusted workflow. Choose an isolated supported build method and narrow registry
credentials if you later add image publication. This lab only processes text.

## Parameters, artifacts and credentials

| Data | Appropriate mechanism |
| --- | --- |
| Small nonsecret message/digest | Parameters / captured result files |
| Large generated file/model/test report | Artifact repository, immutable key and checksum |
| Temporary shared file in one task | Mounted volume with explicit ownership |
| Database password / registry token | Secret/secret manager with limited pod access |

Object-store artifacts need an artifact repository configuration and storage
credentials/workload identity. Merely naming an artifact does not configure S3,
MinIO or a bucket. Use per-run object keys, encryption, least-privilege access,
retention and cleanup. Avoid forwarding a secret into an output parameter or
retained evidence. Workflow status and logs are observable execution metadata.

No artifact repository, Workflow archive, Argo Server login, ingress, external
registry or cloud account is created by this lab. Output parameter checks need
none of those services.

Sources: [workflow RBAC](https://argo-workflows.readthedocs.io/en/latest/workflow-rbac/),
[security](https://argo-workflows.readthedocs.io/en/latest/security/),
[artifact repository](https://argo-workflows.readthedocs.io/en/latest/configure-artifact-repository/),
[artifact GC](https://argo-workflows.readthedocs.io/en/latest/walk-through/artifacts/).
