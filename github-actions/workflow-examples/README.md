# Runtime workflow recipes

These files are learning references, not enabled GitHub Actions workflows.
They preserve the Docker, Linux, Terraform, Ansible, Kubernetes, Helm, Jenkins,
Argo and monitoring runtime recipes alongside their executable lab scripts.

## Before enabling a recipe

1. Read the owning topic's prerequisites, resource scope and cleanup.
2. Review trigger permissions, tool downloads and the artifact allowlist.
3. Keep raw network output, controller events, state/plans and environment details private.
4. Export a small allowlisted summary rather than an entire report directory.
5. Place a reviewed copy in `.github/workflows/`; fix same-repository reusable paths if needed.
6. Execute on disposable infrastructure and inspect the retained output.

A workflow filename mentioned in a topic guide refers to the recipe here unless
it is present in `.github/workflows/`. `gh workflow run` commands only work after
that recipe has been deliberately enabled. No runtime result is implied by copying a file.
