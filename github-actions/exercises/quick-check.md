# GitHub + Actions · quick recall

[Workbook](README.md) · [Capstone](capstone.md)

Ten extra prompts; these do not add to the fifty scored questions.

## 01 · Git snapshots and staging

The file says v3 but the proposed commit shows v2. Is Git losing edits?

<details>
<summary>Compare your reasoning</summary>

Check git diff, git diff --cached, HEAD and the index. The staged snapshot can differ from the working file; review and stage the intended version.

[Revisit the station](01-git-and-staging.md).

</details>

## 02 · Branches, merges and recovery

A shared release commit needs undoing without erasing history. What do you propose?

<details>
<summary>Compare your reasoning</summary>

Create and test a deliberate revert. Source rollback and already-executed deployment side effects need separate verification.

[Revisit the station](02-branches-and-recovery.md).

</details>

## 03 · Issues, PRs and review

A PR was approved yesterday, then received another commit. What remains to inspect?

<details>
<summary>Compare your reasoning</summary>

Check the exact current head, its relevant checks and the repository review rules. An old approval is not evidence that the new code passed.

[Revisit the station](03-pull-requests.md).

</details>

## 04 · CI concepts and job dependencies

Packaging is skipped after a red test. Should packaging be made unconditional?

<details>
<summary>Compare your reasoning</summary>

Diagnose the first failing test. A skipped dependent job normally preserves the quality gate; unconditional packaging can hide the underlying failure.

[Revisit the station](04-jobs-and-dependencies.md).

</details>

## 05 · Events, contexts and expressions

The PR head SHA differs from the artifact source file. Is the artifact necessarily wrong?

<details>
<summary>Compare your reasoning</summary>

First identify the tested event revision and checkout. A PR merge ref can differ from the source head; choose and compare the intended identity explicitly.

[Revisit the station](05-events-and-contexts.md).

</details>

## 06 · Matrices, timeouts and concurrency

One matrix entry fails but the others keep running. Was failure ignored?

<details>
<summary>Compare your reasoning</summary>

Not necessarily. fail-fast false permits the remaining entries to finish while the failed result remains failed.

[Revisit the station](06-matrix-and-design.md).

</details>

## 07 · Outputs and reusable workflows

The reusable verifier is green but its output is empty. Where do you inspect?

<details>
<summary>Compare your reasoning</summary>

Trace the step output and its job output, workflow_call mapping and caller reference. A passing internal command does not automatically publish an output.

[Revisit the station](07-outputs-and-reuse.md).

</details>

## 08 · Artifacts, checksums and caches

The candidate has valid checksums but belongs to yesterday's run. Promote it?

<details>
<summary>Compare your reasoning</summary>

Reject it when the source identity differs from the expected candidate. Checksums alone cannot establish the intended revision.

[Revisit the station](08-artifacts-and-cache.md).

</details>

## 09 · Permissions and untrusted inputs

A PR title contains command substitution syntax. How should a logging step handle it?

<details>
<summary>Compare your reasoning</summary>

Keep it in a quoted environment-variable expansion used as data. Do not interpolate it into generated shell source or eval it.

[Revisit the station](09-security.md).

</details>

## 10 · Failure diagnosis and delivery boundaries

A smoke test is green. Where is the evidence that production changed?

<details>
<summary>Compare your reasoning</summary>

A smoke test establishes only its tested endpoint/candidate. Find explicit release/deployment/environment evidence before claiming production changed.

[Revisit the station](10-diagnosis-and-delivery.md).

</details>
