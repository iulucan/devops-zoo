# Capstone · valid checksum, wrong source

[Workbook](README.md) · [Artifacts](08-artifacts-and-cache.md) · [Outputs](07-outputs-and-reuse.md) · [Worksheet](progress-template.md)

> A downstream job received an internally consistent candidate. Its source
> revision differs from the revision you intended to release. Should it pass?

This exercise uses a **local text candidate**, a two-file checksum manifest and
an exact expected revision. It models the integrity/identity boundary without
building a binary, downloading a GitHub artifact or deploying anything. Python
3.10+ and a checkout of this repository are sufficient. No credentials or
network requests are involved.

## Predict the four outcomes

| Phase | Candidate / metadata | Your prediction |
| --- | --- | --- |
| Baseline | Original bytes, expected revision, matching manifest | Accept / reject? |
| Stale source | Different revision; manifest refreshed to match it | Which gate fails? |
| Corruption | Expected revision, changed candidate bytes, original digest | Which gate fails? |
| Recovery | Exact original candidate restored with expected revision | What receipt is returned? |

<details>
<summary>Reveal the diagnosis</summary>

The baseline is accepted. The stale candidate passes its own checksum comparison
but fails **source_mismatch**. The corrupted candidate fails **digest_mismatch**.
Restoring the original bytes and intended revision recovers acceptance and returns
the expected revision as the receipt. Recalculating a digest for unwanted bytes
would merely describe different content; it would not repair the candidate.

</details>

## Inspect, then run

Read [capstone.py](capstone.py), especially the order in `verify`: fixed manifest
shape → per-file integrity → exact source → expected payload. Missing files,
invalid JSON and unexpected exceptions are errors; they are not accepted as
the intended rejection. `require_rejection` demands the precise expected reason.

From the repository root:

```bash
python3 github-actions/exercises/capstone.py
cat .lab-output/actions-workbook/capstone.json
```

The default expected identity is your checkout's HEAD. CI supplies its tested
event revision explicitly; a PR merge revision can differ from its source head.
An explicit local exercise identity can also be supplied:

```bash
python3 github-actions/exercises/capstone.py \
  --expected-source aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
```

That all-`a` value is a format fixture, not a claim that such a commit exists.
The driver uses a new temporary workspace, removes it and only then reports
`cleanup_verified: true`. It retains the nonsecret summary in ignored
`.lab-output/actions-workbook/`. Repeating the driver replaces this diagnostic
summary; it does not modify the personal learning record.

## Independent round

Before rerunning, explain why these repairs differ:

1. Selecting the candidate from the intended source run.
2. Editing the expected revision to accept whatever was downloaded.
3. Rebuilding from a branch name that may have moved.
4. Rehashing a corrupted file instead of restoring the reviewed candidate.

Only the first preserves the original candidate selection contract. A rebuild
needs its own source identity and verification. Practice changing the fixture
only in a disposable copy if you want to explore another case; keep normal
quality gates blocking and compare actual reasons rather than any nonzero exit.

## Follow the actual GitHub pipeline

The real [Actions lab](../docs/actions-lab.md) builds the Go service once, records
its tested source and hashes, uploads it and invokes a verifier on a fresh runner.
The [reusable workflow](../../.github/workflows/reusable-artifact-verify.yml)
downloads it, validates metadata and checks actual HTTP without rebuilding.
The caller compares `verified_source_sha` with its expected tested revision.

Inspect a real run from this repository with the GitHub UI or read-only CLI:

```bash
gh run list --repo iulucan/devops-zoo --workflow cicd-learning.yml --limit 5
gh run view RUN_ID --repo iulucan/devops-zoo
gh run download RUN_ID --repo iulucan/devops-zoo \
  --dir .lab-output/actions-run-RUN_ID
```

Replace both RUN_ID occurrences with your chosen run. Downloads may expire;
choose a fresh output directory. Confirm matrix success, candidate packaging,
downloaded-artifact HTTP and returned-output checks. The workbook's local summary
is distinct from those real workflow results and demonstrates no deployment.

## Record what you reproduced

Keep the expected source, both exact rejection reasons, recovered receipt and
cleanup result in your [worksheet](progress-template.md). Use `observed` after
following the explanation and `reproduced` only after predicting and repeating
the case independently. [Charts](../../docs/progress/github-actions.md) receive
only the assessment you explicitly record.

References: [passing job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs),
[storing and sharing workflow data](https://docs.github.com/en/actions/how-tos/writing-workflows/choosing-what-your-workflow-does/storing-and-sharing-data-from-a-workflow).
