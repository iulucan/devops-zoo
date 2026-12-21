# Reusable workflows: an actual input/output contract

The [caller](../../.github/workflows/cicd-learning.yml) builds one candidate.
The [called workflow](../../.github/workflows/reusable-artifact-verify.yml)
downloads that run's artifact and verifies checksums, source identity and HTTP.
The caller's `receipt` job then compares the returned SHA to its expected source.

> Links above are relative to this document: the executable files are at the
> repository root under `.github/workflows`.

## Read the contract

| Layer | In this repository |
| --- | --- |
| `workflow_call.inputs` | Required string `artifact_name`, required string `expected_source_sha`, boolean `write_summary` |
| Verification step | Validates the SHA shape, checks every checksum, compares source file, runs the binary smoke test |
| Step output | Writes `source_sha` to `GITHUB_OUTPUT` after verification |
| Job output | Maps the verified step value to `verified_source_sha` |
| Workflow output | Maps the job value for the caller |
| Caller | Reads `needs.smoke.outputs.verified_source_sha`; rejects empty/mismatched identity |

```yaml
smoke:
  needs: package
  uses: ./.github/workflows/reusable-artifact-verify.yml
  with:
    artifact_name: hello-linux-amd64-${{ github.run_id }}-${{ github.run_attempt }}
    expected_source_sha: ${{ github.sha }}
    write_summary: true
```

A reusable workflow is called at **job level**. Do not attach `steps` or
`runs-on` to that calling job. A local `./.github/workflows/...` reference uses
the caller's commit. For cross-repository reuse, pin a reviewed full commit SHA.
The called workflow has `on: workflow_call`; manual dispatch is a different event.

## Pick the correct reuse unit

| Unit | Choose it for |
| --- | --- |
| Script in the repo | Testable logic usable locally and in multiple automation systems |
| Composite action | A reusable sequence of steps inside an existing job |
| Reusable workflow | Jobs, runner selection and a declared inputs/secrets/outputs contract |

Permissions can be retained or reduced through a call chain, not increased over
what the caller grants. Explicitly pass required secrets; this verifier needs
none. Avoid broad `secrets: inherit` when an explicit interface is sufficient.
Caller workflow-level `env` is not a general transport mechanism into the callee.
Environment secrets/approvals require careful job-level design; they are not
ordinary `workflow_call` arguments.

## Try a safe failure

On a scratch branch, pass a 40-character all-zero expected SHA. The checksum can
still be valid, but source comparison must fail; the `receipt` job should skip.
Restore the correct input and compare the two run IDs. Do not weaken the verifier
or replace the expected value with whatever the artifact happens to contain.

Checksums detect corruption relative to the manifest in that artifact; an attacker
who can replace all files can replace the manifest too. Source-file equality is a
useful consistency check, not cryptographically signed provenance. Attestations,
trusted build identity and publication policy are separate extensions.

Reference: [official reusable workflows guide](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows).
