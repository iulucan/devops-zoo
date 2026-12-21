# 08 · Artifacts, checksums and caches

[← Previous](07-outputs-and-reuse.md) · [Station map](README.md#station-map) · [Next →](09-security.md)

> **Goal:** Verify the candidate you downloaded, independently of build caches.

[Lesson](../docs/pipeline-design.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-08.1 · When would you use an artifact instead of a dependency cache?

<details>
<summary>Reveal answer and reasoning</summary>

Use an artifact to transfer or retain a specific run's candidate or evidence. A dependency cache accelerates reusable downloads/build inputs and must tolerate misses. Neither should store secrets.

</details>

### GHA-08.2 · Does a cache hit prove the tests ran or that a binary is current?

<details>
<summary>Reveal answer and reasoning</summary>

No. Cached data is an optimization. Run the required tests and verify the actual candidate even on a cache hit; fallback keys may restore data from a different dependency state.

</details>

### GHA-08.3 · Why name an artifact with run ID and attempt?

<details>
<summary>Reveal answer and reasoning</summary>

It distinguishes candidates from separate runs and reruns. The consumer must still select the intended artifact and verify recorded source identity and content.

</details>

### GHA-08.4 · If checksums match but source-revision.txt belongs to another run, should verification pass?

<details>
<summary>Reveal answer and reasoning</summary>

No. Checksums test integrity relative to a supplied manifest. They do not prove the candidate belongs to the expected source or that the manifest has a trusted origin.

</details>

### GHA-08.5 · Why can a historical CI evidence link outlive its artifact download?

<details>
<summary>Reveal answer and reasoning</summary>

Artifacts have retention periods and may expire or be deleted. Keep a small durable result description and run link; do not promise indefinite access to transient binaries/logs.

</details>

## Mini challenge

Run the complete block from the repository root in Bash with Python 3.10+ and Git 2.28+. It uses a fresh disposable workspace, makes no network request and never pushes a local commit.

```bash
(
set -eu
repo_root=$PWD
test -f "$repo_root/CONTRIBUTING.md"
work=$(mktemp -d "${TMPDIR:-/tmp}/actions-practice.XXXXXX")
trap 'cd /; rm -rf -- "$work"' EXIT
cd "$work"
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path
candidate=Path('candidate.txt')
candidate.write_bytes(b'checked candidate\n')
expected=sha256(candidate.read_bytes()).hexdigest()
candidate.write_bytes(b'changed candidate\n')
assert sha256(candidate.read_bytes()).hexdigest()!=expected
print('Corruption detected against the original digest.')
print('A digest comparison alone does not authenticate its source.')
PY
)
```

<details>
<summary>Compare your observation</summary>

The changed bytes no longer match the saved digest. The capstone adds the separate source-identity gate, including a stale candidate whose own checksums are internally consistent.

</details>

## Tip / trick

Build a release candidate once, transfer that candidate explicitly and verify it before promotion. A rebuild is another candidate unless reproducibility is demonstrated.

## Record and continue

Question IDs **GHA-08.1–.5** correspond to station **08** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/concepts/workflows-and-actions/dependency-caching) · [Project cheat sheet](../docs/commands.md)

[← Previous](07-outputs-and-reuse.md) · [Next →](09-security.md)
