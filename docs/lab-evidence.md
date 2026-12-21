# Verification boundaries

DevOps Zoo starts with fresh Git history. Old private issue discussions, CI runs,
artifacts and internal audit reports are not evidence for this public repository.

## Enabled checks

- Repository catalogue, file links, Python/JSON/YAML/shell syntax and source policy.
- Learning-record validation and deterministic chart generation; no scores are fabricated.
- Helm chart/unit contracts, Kubernetes manifest validation and Docker application checks.
- Go tests, a candidate package, downloaded-artifact HTTP checks and reusable workflow outputs.

The current PR's Checks tab records results for its exact source revision.
A passing syntax or template check does not demonstrate a running cluster.

## Runtime exercises

The [workflow examples](../github-actions/workflow-examples/README.md) preserve
per-topic recipes for disposable Docker/kind/Terraform/Ansible/Jenkins labs.
They are outside `.github/workflows/` and do not run automatically. Review their
output and artifact handling before enabling a recipe on public infrastructure.
Existing topic notes may describe earlier development experiments; those statements
are background, not claims that these scenarios were rerun in the public copy.

The Argo healthy/fault/revert commits are recreated from public-safe fixtures in
this repository. Offline contracts verify their contents. The public Git exercise
cannot establish private-repository authentication.

## Personal practice

CI outcomes, read documentation and independently completed exercises are different.
Use [progress recording](progress/recording.md) only after a real personal assessment.
The initial public session record is empty.
