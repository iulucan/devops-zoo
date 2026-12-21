# 09 · Permissions and untrusted inputs

[← Previous](08-artifacts-and-cache.md) · [Station map](README.md#station-map) · [Next →](10-diagnosis-and-delivery.md)

> **Goal:** Treat event text as data and keep verification permissions small.

[Lesson](../docs/security-and-delivery.md) · **5 questions / 10 points**

Explain your prediction before revealing an answer. Mini challenges are separate evidence from question scores.

### GHA-09.1 · What does a top-level `permissions: contents: read` aim to restrict?

<details>
<summary>Reveal answer and reasoning</summary>

It limits the workflow token's requested repository permissions; unspecified permissions are generally set to none when an explicit permissions map is used. Grant extra capability only to a job that needs it, within repository/event policy.

</details>

### GHA-09.2 · Why avoid inserting `${{ github.event.pull_request.title }}` directly into a shell script?

<details>
<summary>Reveal answer and reasoning</summary>

An attacker-controlled title can alter generated shell source. Pass it through an environment variable and quote its expansion as data; do not eval it or execute it as a command.

</details>

### GHA-09.3 · Why pin third-party actions to a full commit SHA?

<details>
<summary>Reveal answer and reasoning</summary>

It fixes the referenced action revision more precisely than a movable tag. Review the action and maintain updates; pinning does not make malicious code safe or audit its dependencies for you.

</details>

### GHA-09.4 · Does pull_request_target make it safe to execute the PR head with privileged credentials?

<details>
<summary>Reveal answer and reasoning</summary>

No. That event has a different trusted-base context and can expose elevated capabilities. Running untrusted PR code or artifacts with those capabilities can cross the intended trust boundary.

</details>

### GHA-09.5 · Does OIDC eliminate authorization policy?

<details>
<summary>Reveal answer and reasoning</summary>

No. It can exchange a workload identity for short-lived credentials, but the cloud trust policy must restrict repository, ref/environment and audience as appropriate. A token request permission alone is not a deployment authorization.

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
export PR_TITLE='$(touch should-not-exist)'
printf 'Title as data: %s\n' "$PR_TITLE" > title.txt
test ! -e should-not-exist
python3 - <<'PY'
from pathlib import Path
assert Path('title.txt').read_text()=='Title as data: $(touch should-not-exist)\n'
print('Untrusted command-shaped text stayed literal; no command was evaluated.')
PY
)
```

<details>
<summary>Compare your observation</summary>

The title is printed literally and no should-not-exist file is created. This demonstrates quoted data handling, not a complete audit of an Actions workflow.

</details>

## Tip / trick

Use fixed command structure and quoted arguments. Automatic secret masking is a backup; avoid printing tokens and full environment/context dumps.

## Record and continue

Question IDs **GHA-09.1–.5** correspond to station **09** in the [worksheet](progress-template.md) and [GitHub Actions charts](../../docs/progress/github-actions.md). Score each as `null` / `0` / `1` / `2`; track practice as `not_run` / `observed` / `reproduced`.

[Official reference](https://docs.github.com/en/actions/reference/security/secure-use) · [Project cheat sheet](../docs/commands.md)

[← Previous](08-artifacts-and-cache.md) · [Next →](10-diagnosis-and-delivery.md)
