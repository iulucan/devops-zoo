# GitHub and GitHub Actions · extra basic questions and answers

[Project guide](../README.md) · [Practice studio](README.md) · [Git essentials](../docs/git-and-repository-basics.md) · [Workflow mechanics](../docs/workflow-mechanics.md) · [Security and delivery](../docs/security-and-delivery.md) · [Verification boundaries](../../docs/lab-evidence.md)

**4 sections · 20 questions · explained answers · unscored**

Answer each question in your own words, then open the explanation and compare.
These questions cover basic Git, GitHub and GitHub Actions subjects that the ten
[practice stations](README.md) do not ask about. They add to the stations and do
not replace them. You do not need to run anything to use this page. It is not
part of the 50 scored questions and is not connected to the
[learning progress](../../docs/progress/README.md) records, so no score is
stored and opening the page proves nothing about your practice.

## How to read the answers

Explanations are written at the level of the general, public Git and GitHub
documentation. Six answers contain a **Checked locally** paragraph: EXT-01.1 to
EXT-01.5 and EXT-02.5. For those, the behavior was really run and observed with
Git 2.50.1 (Apple Git-155) on macOS on 2027-01-01, in disposable repositories
created in a scratch folder outside this repository, with no network access and
with the global and system Git configuration switched off. The folder was deleted
afterwards. That paragraph describes what was seen in those small fixtures, not
how your repository or your Git version behaves.

**Every other answer is an explanation only**, including all of sections 03 and
04 and the GitHub settings in section 02. No workflow was run, no GitHub setting
was opened, and neither `actionlint` nor a local Actions runner was used. Limits,
defaults and the names of settings change over time, so check the official
documentation listed at the end for the current state. Commands are shown to
explain behavior. If you try one, use a disposable repository, and read the
command before you run anything that rewrites history or deletes files. See the
[verification boundaries](../../docs/lab-evidence.md).

| Section | Topic |
| --- | --- |
| [01](#01--git-beyond-the-basics) | `stash`, `reset`, `reflog`, `cherry-pick`, `amend` and rewriting history |
| [02](#02--github-collaboration-and-repository-hygiene) | CODEOWNERS, Dependabot, secret scanning, SSH and tokens, hooks and CI |
| [03](#03--triggers-conditions-and-expressions) | `schedule`, `workflow_run`, status functions, expression functions, `vars` and `secrets` |
| [04](#04--runtime-tokens-logs-containers-and-runners) | `GITHUB_TOKEN`, workflow commands, service containers, runners and debugging |

## 01 · Git beyond the basics

Related: [staging station](01-git-and-staging.md),
[branches and recovery station](02-branches-and-recovery.md) and the
[Git essentials](../docs/git-and-repository-basics.md).

### EXT-01.1 · What does `git stash` do, and are untracked files included?

<details>
<summary>Reveal answer and reasoning</summary>

`git stash` puts your uncommitted changes to tracked files on a shelf and returns
the working tree to the last commit, so you can switch task without committing
half-finished work. `git stash list` shows the shelf. `git stash pop` applies the
newest entry and removes it, while `git stash apply` applies it and keeps it.
By default **untracked** files are left where they are; `-u` (`--include-untracked`)
includes them and `-a` also includes ignored files. A stash lives only in your
own repository and is not pushed. If applying it conflicts with your current
changes, resolve the conflict the same way as after a merge.

**Checked locally** (Git 2.50.1, disposable repository, 2027-01-01): with one
modified tracked file and one new untracked file, plain `git stash` restored the
tracked file to its committed content and left the untracked file in place.
`git stash pop` brought the edit back. After `git stash -u`, the untracked file
was gone from the directory as well, and `git stash pop` restored both and left
an empty stash list.

</details>

### EXT-01.2 · How do `git reset --soft`, `--mixed` and `--hard` differ?

<details>
<summary>Reveal answer and reasoning</summary>

All three move the current branch to another commit, for example `HEAD~1`. They
differ in what else they change. `--soft` moves only the branch, so the changes
of the undone commit stay **staged**. `--mixed`, the default, also resets the
staging area, so those changes stay in the files but are **unstaged**. `--hard`
also resets the working tree to match, so uncommitted changes to tracked files
are **discarded**. Use `git restore` for single files and `git revert` for a
commit that others already have, because `reset` on a pushed branch rewrites
history, as the [recovery station](02-branches-and-recovery.md) discusses.

**Checked locally** (Git 2.50.1, disposable repository, three commits and one
extra uncommitted edit, 2027-01-01): after `reset --soft HEAD~1` the branch
pointed at the second commit, the third commit's change was staged and my edit
was still in the file (status `MM`). After `--mixed` the branch was the same, all
changes were unstaged (status ` M`) and the file content was unchanged. After
`--hard` the file had only the second commit's content, the status was clean and
the uncommitted edit was gone.

</details>

### EXT-01.3 · How can `git reflog` help after a mistaken `reset --hard`, and what can it not recover?

<details>
<summary>Reveal answer and reasoning</summary>

The reflog is a local log of where `HEAD` and your branch tips used to point, so a
commit that a branch no longer reaches is often still findable. `git reflog`
lists the positions as `HEAD@{1}`, `HEAD@{2}` and so on, and `git reset --hard
HEAD@{1}` or `git branch rescue HEAD@{1}` brings the old state back. It has
limits. It exists only in your own repository and is not pushed. Old entries
expire after a configurable time (the documented defaults are measured in weeks
to months, and this was not tested). And it records commits, not edits: changes
that were never committed or stashed are not in it.

**Checked locally** (Git 2.50.1, disposable repository, 2027-01-01): after
`git reset --hard HEAD~2` with an uncommitted edit in the file, `git reflog`
showed the earlier positions. `git reset --hard HEAD@{1}` brought back the two
undone commits. The uncommitted edit was not back.

</details>

### EXT-01.4 · What does `git cherry-pick` do, and does the copy have the same hash?

<details>
<summary>Reveal answer and reasoning</summary>

`git cherry-pick COMMIT` applies the change that one commit introduced onto your
current branch as a **new commit**. Because a commit's hash covers its parent,
time and content, the copy has a different hash even if the message and the
change are the same. The original stays where it was. It is useful for moving a
single fix, such as a hotfix to a release branch, without merging everything
else. `-x` appends a line with the original hash to the message, which helps
tracing. Copies can conflict and can appear twice in history if the branches are
merged later, so prefer a merge when you want the whole branch.

**Checked locally** (Git 2.50.1, disposable repository, 2027-01-01): a commit on
a feature branch was cherry-picked onto `main` with `-x`. The two commits had
different hashes and the same subject, the new message contained a
"cherry picked from commit" line, and the feature branch still had its commit.

</details>

### EXT-01.5 · What happens when you `git commit --amend` a commit you already pushed?

<details>
<summary>Reveal answer and reasoning</summary>

`git commit --amend` does not edit a commit in place. It creates a **new** commit
with a different hash to replace the last one, and `git rebase` rewrites a range
of commits in the same way. Before anyone has your commit, that is harmless. After
you pushed it, your branch and the remote branch have diverged: a normal push is
rejected as non-fast-forward. `git push --force-with-lease` overwrites the remote
branch only if it is still where you last saw it, which is safer than `--force`,
but it still rewrites history for everyone who already fetched it. Use it on a
branch that only you use, such as your own PR branch, never on a shared branch such
as `main`. Protected branches normally forbid it. Compare the
[squash merge question](02-branches-and-recovery.md) in the recovery station.

**Checked locally** (Git 2.50.1, disposable repository with a bare repository in
the scratch folder as the "remote", no network, 2027-01-01): after a push and an
`--amend`, the commit hash changed and the old commit was still in the reflog. A
plain `git push` was rejected as `non-fast-forward`, and `git push
--force-with-lease` was accepted.

</details>

## 02 · GitHub collaboration and repository hygiene

Related: [pull request station](03-pull-requests.md),
[security station](09-security.md) and the
[GitHub collaboration guide](../docs/github-collaboration.md).

### EXT-02.1 · What is a CODEOWNERS file for?

<details>
<summary>Reveal answer and reasoning</summary>

A `CODEOWNERS` file, placed in `.github/`, the repository root or `docs/`, maps
path patterns to people or teams who own those files. When a pull request
changes a matching path, GitHub automatically requests a review from its owners.
If the branch protection rule also requires review from code owners, an approval
from one of them becomes a merge requirement. Where several patterns match, the
last matching one takes precedence. Owners need the right access to the
repository. It routes review requests and can enforce them; it does not make the
review good, and a broad pattern can overload a single team.

</details>

### EXT-02.2 · What does Dependabot do, and how does it relate to pinned actions?

<details>
<summary>Reveal answer and reasoning</summary>

Dependabot opens pull requests that update dependencies. **Version updates** are
configured in `.github/dependabot.yml`, with an entry per package ecosystem, a
directory and a schedule. `github-actions` is one of the ecosystems, so it can
raise PRs for the versions of the actions your workflows use, including actions
pinned to a full commit SHA, which is the practice from the
[security station](09-security.md). **Security updates** are separate: they are
triggered by a published advisory for a dependency you use. A Dependabot PR is an
ordinary PR. Let CI run, read what changed, and do not merge on the name alone.

</details>

### EXT-02.3 · What are secret scanning and push protection?

<details>
<summary>Reveal answer and reasoning</summary>

Secret scanning looks through a repository, including its history, for strings
that match the formats of known credentials and raises an alert. Push
protection works earlier: it checks a push and blocks it if it contains a
supported credential, so the secret never lands, unless the author explicitly
bypasses it with a reason. Which features you get depends on the repository's
visibility and your plan, so check your settings. If a real credential was
committed, revoke or rotate it at the provider first; removing it from the
latest commit does not remove it from history, as the
[staging station](01-git-and-staging.md) shows for `.gitignore`.

</details>

### EXT-02.4 · How do SSH and HTTPS with a token differ for Git authentication?

<details>
<summary>Reveal answer and reasoning</summary>

With **SSH** the remote looks like `git@github.com:OWNER/REPO.git`. You create a key
pair, keep the private key on your machine, ideally protected by a passphrase, and
add only the public key to your GitHub account. With **HTTPS** the remote looks
like `https://github.com/OWNER/REPO.git`, and GitHub no longer accepts an account
password for Git operations, so you authenticate with a personal access token or
through a credential helper such as the GitHub CLI's login. Give a token the
smallest scope and a short expiry, and never paste it into a remote URL, a
script or a chat, because it can end up in `.git/config` and shell history.
`git remote -v` shows which one a clone uses. See the
[SSH key question](../../linux/exercises/extra-basics.md) in the Linux extras for
the key pair itself.

</details>

### EXT-02.5 · Why are local Git hooks not enough to enforce a rule?

<details>
<summary>Reveal answer and reasoning</summary>

A hook such as `pre-commit` is a script in `.git/hooks/`. That directory is
**not part of the repository content**: a new clone does not receive your hooks,
and anyone can skip one with `git commit --no-verify`. Hooks are good for fast
feedback on your own machine, such as formatting or a quick lint. A rule that
must hold for everybody needs to run on the server: a required CI status check
with branch protection decides what can merge. Teams that want shared hooks keep
the scripts in the repository and point `core.hooksPath` at them, which is still
a choice each clone makes.

**Checked locally** (Git 2.50.1, disposable repository, 2027-01-01): a
`pre-commit` hook that exits non-zero blocked a normal `git commit`. The same
commit with `--no-verify` was accepted. A clone of that repository had no
`pre-commit` hook, and the hook file was not among the tracked files.

</details>

## 03 · Triggers, conditions and expressions

Related: [events and contexts station](05-events-and-contexts.md),
[matrix and design station](06-matrix-and-design.md) and the
[workflow mechanics guide](../docs/workflow-mechanics.md).

### EXT-03.1 · How does the `schedule` trigger work, and what surprises people?

<details>
<summary>Reveal answer and reasoning</summary>

`on: schedule:` takes one or more `cron` entries with the standard five fields
(minute, hour, day of month, month, day of week), for example `'30 2 * * 1'` for
02:30 every Monday. Times are **UTC**, not your local time zone. A scheduled run
happens only from the workflow file on the repository's **default branch**, and
it uses the latest commit there. Runs can start late when GitHub is busy, so do
not rely on exact timing, and the shortest supported interval is five minutes.
According to the documentation, scheduled workflows in a public repository can be
disabled automatically after a long period without repository activity. Quote the
cron string in YAML, and give a schedule job a manual `workflow_dispatch` trigger
as well, so you can test it.

</details>

### EXT-03.2 · What does `workflow_run` do, and how does it differ from `needs`?

<details>
<summary>Reveal answer and reasoning</summary>

`on: workflow_run:` starts a workflow when another, named workflow has requested,
started or completed. `needs` is different: it orders **jobs inside one
workflow**. A `workflow_run` workflow is a separate run that receives the
triggering run's details in `github.event.workflow_run`, and it usually starts
with a check such as `github.event.workflow_run.conclusion == 'success'`, because
it also fires when the first workflow failed. The workflow file must exist on the
default branch for the trigger to work. Take care with security: it runs in the
context of the base repository and may have access to secrets and a write token
even when the triggering run came from a fork, so never check out and run
untrusted code from it. Compare the
[reusable workflow station](07-outputs-and-reuse.md), where one workflow calls
another and waits for its result.

</details>

### EXT-03.3 · What do `success()`, `failure()`, `cancelled()` and `always()` decide?

<details>
<summary>Reveal answer and reasoning</summary>

They are status check functions for `if:` conditions. A step or job without an
`if:` behaves as if it said `success()`: it runs only when all previous steps or
needed jobs succeeded. `failure()` is true when a previous step or needed job
failed, which suits a "notify" or "collect logs" step. `cancelled()` is true when
the run was cancelled. `always()` is true whatever happened, even after a
cancellation, so a step that might hang can keep a cancelled run alive. For
"run after failure, but not after cancel", `if: ${{ !cancelled() }}` is the usual
choice. A condition that has no status function gets an implicit `success()`,
which is why `if: github.ref == 'refs/heads/main'` alone does not run after a
failure. The [diagnosis station](10-diagnosis-and-delivery.md) covers `always()`.

</details>

### EXT-03.4 · Which expression functions are commonly useful?

<details>
<summary>Reveal answer and reasoning</summary>

`contains(search, item)` works on strings and arrays, for example
`contains(github.event.pull_request.labels.*.name, 'release')`.
`startsWith(github.ref, 'refs/tags/')` and `endsWith` test strings, and
`format('{0}-{1}', a, b)` builds one. `toJSON(value)` prints a context as JSON for
debugging, but an event payload can hold more than you expect, so think before you
print it. `fromJSON(text)` turns a string into data, which lets one job produce a
JSON matrix as an output and a later job use it with
`matrix: ${{ fromJSON(needs.plan.outputs.matrix) }}`. `hashFiles('**/go.sum')`
returns a hash of matching files, which is a common part of a cache key, so that the
cache changes when the lockfile changes. String comparisons in expressions ignore
case, and an expression is evaluated by GitHub before the shell runs.

</details>

### EXT-03.5 · How do `env`, `vars` and `secrets` differ?

<details>
<summary>Reveal answer and reasoning</summary>

`env:` sets environment variables at the workflow, job or step level, and the
narrowest level wins. The values are plain text in the YAML. **Configuration
variables** are stored in repository, environment or organization settings and
read as `${{ vars.NAME }}`; they are for non-sensitive values that differ between
places, and they are not masked. **Secrets** are encrypted, read as
`${{ secrets.NAME }}` and masked in logs. By default they are not passed to
workflows triggered by a pull request from a fork, and they do not flow into a
reusable workflow unless you pass them explicitly or use `secrets: inherit`.
Masking is a best-effort filter: a value that a step transforms or prints in
pieces can still leak, so never print a secret on purpose. See the
[outputs and reuse station](07-outputs-and-reuse.md) for passing data between
workflows.

</details>

## 04 · Runtime: tokens, logs, containers and runners

Related: [security station](09-security.md),
[artifacts and cache station](08-artifacts-and-cache.md) and
[diagnosis station](10-diagnosis-and-delivery.md).

### EXT-04.1 · What is `GITHUB_TOKEN`, and what are its limits?

<details>
<summary>Reveal answer and reasoning</summary>

`GITHUB_TOKEN` is a token that GitHub creates automatically for each job. You can
read it as `secrets.GITHUB_TOKEN` or `github.token`. It is limited to the
repository that runs the workflow, it expires when the job ends, and its
permissions come from the `permissions:` key, or from the repository's default
setting if you do not write one. Set the smallest permissions you need, as the
[security station](09-security.md) explains. Work done with this token does not
start new workflow runs in most cases, which prevents accidental loops, so a
workflow that must trigger another needs a different design. It cannot reach other
private repositories, and you should never print it.

</details>

### EXT-04.2 · What are workflow commands and the job summary?

<details>
<summary>Reveal answer and reasoning</summary>

A step can write special lines to standard output that the runner interprets.
`::error file=app.go,line=10::message` creates an annotation attached to a file
and line, and `::warning::` and `::notice::` are the milder forms. `::group::TITLE`
and `::endgroup::` fold a part of the log. The `add-mask` command, written with the same two-colon
syntax and followed by the value, hides that value in later log output. Writing Markdown to the file named by `$GITHUB_STEP_SUMMARY`
adds a formatted summary to the run page, and `$GITHUB_OUTPUT`, `$GITHUB_ENV` and
`$GITHUB_PATH` pass values to later steps, replacing the older `set-output`
command. The same syntax can be triggered by untrusted text that a step prints,
which is one more reason not to echo pull request titles or other user input
unchecked, as the [security station](09-security.md) warns.

</details>

### EXT-04.3 · What are service containers and container jobs?

<details>
<summary>Reveal answer and reasoning</summary>

`services:` in a job starts extra containers, such as a database, alongside the
job for its duration, with an optional health check so the job waits until the
service is ready. They need a Linux runner. Where you reach the service depends
on how the job runs. If the job runs directly on the runner, use `localhost` and
the mapped port. If the job itself runs in a container with `container:`, the
steps run inside that image and reach the service by its label as a host name.
Use a throwaway password for a test database, not a real credential.

</details>

### EXT-04.4 · How do GitHub-hosted and self-hosted runners differ?

<details>
<summary>Reveal answer and reasoning</summary>

`runs-on` chooses the runner by label. A **GitHub-hosted** runner is a fresh
virtual machine for each job, with the operating system picked by the label, for
example `ubuntu-latest`. That label is a moving alias, and the image behind it
changes when GitHub updates it, so pin a specific version if you need the same
environment every time. A **self-hosted** runner is a machine that you install,
update and secure, selected with labels such as `[self-hosted, linux]`. It can
keep state between jobs, so a malicious or careless workflow can leave something
behind for the next one. Because code from a pull request can run on it, it
should not serve public repositories that accept pull requests from forks.
Included minutes and pricing depend on the plan, so check the documentation.

</details>

### EXT-04.5 · How can you debug a workflow, and what does a linter like `actionlint` check?

<details>
<summary>Reveal answer and reasoning</summary>

To see more detail after a failure, use "Re-run jobs" with **debug logging**
enabled, or set the secret or variable `ACTIONS_STEP_DEBUG` to `true` (and
`ACTIONS_RUNNER_DEBUG` for runner diagnostics). Debug output can contain more
values than a normal log, so read it before you share it. Before pushing, a static
checker can catch mistakes without running anything. `actionlint` is a
third-party tool that checks workflow syntax, expression types, the names in
`needs`, and can call ShellCheck for `run:` scripts. `yamllint` checks YAML
style only. A local runner such as `act` approximates GitHub's environment but is
not identical. A linter proves that the file is well formed, not that the
workflow does what you want. Use the
[diagnosis station](10-diagnosis-and-delivery.md) approach of finding the first
failing step.

</details>

## Sources

Git: [git-stash](https://git-scm.com/docs/git-stash),
[git-reset](https://git-scm.com/docs/git-reset),
[git-reflog](https://git-scm.com/docs/git-reflog),
[git-cherry-pick](https://git-scm.com/docs/git-cherry-pick),
[git-commit](https://git-scm.com/docs/git-commit),
[githooks](https://git-scm.com/docs/githooks).

GitHub:
[code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners),
[Dependabot for actions](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot),
[push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection),
[SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/about-ssh).

GitHub Actions:
[events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows),
[expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions),
[contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts),
[`GITHUB_TOKEN`](https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication),
[workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands),
[service containers](https://docs.github.com/en/actions/using-containerized-services/about-service-containers),
[self-hosted runners](https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/about-self-hosted-runners),
[debug logging](https://docs.github.com/en/actions/how-tos/monitor-workflows/enable-debug-logging),
[actionlint](https://github.com/rhysd/actionlint).

Links were reachable on 2027-01-01. Use the documentation that matches the
features and plan you actually have.
