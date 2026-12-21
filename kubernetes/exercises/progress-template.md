# Kubernetes practice · personal progress sheet

[Practice studio](https://github.com/iulucan/devops-zoo/blob/main/kubernetes/exercises/README.md) ·
[Capstone](https://github.com/iulucan/devops-zoo/blob/main/kubernetes/exercises/capstone.md) ·
[My Learning Progress](https://github.com/iulucan/devops-zoo/blob/main/docs/progress/README.md)

Copy this sheet into an ignored local note or a practice issue; empty fields are
not completion. From repository root:

```bash
mkdir -p .lab-output/kubernetes-practice
cp kubernetes/exercises/progress-template.md \
  ".lab-output/kubernetes-practice/session-$(date +%Y%m%d-%H%M%S)-$$.md"
```

For published charts, use the [recording helper](https://github.com/iulucan/devops-zoo/blob/main/docs/progress/automation.md)
with `prepare --project kubernetes`. This worksheet remains a private note unless you
choose to share it; the charts read the separately saved JSON record.

## Session

- Date and goal:
- Source revision, optionally `git rev-parse HEAD`:
- Route: question-only / manual commands / capstone:
- Actual lab context and namespace, if used:
- kubectl/server version, if commands were run:

## Knowledge and hands-on evidence

Each station has five questions worth 0–2 points each. Leave unassessed answers
blank/`null`; zero means assessed but unable to explain. Quick recall is unscored.

| Station | Core points | Assessed questions | Mini challenge | Observation to revisit |
| --- | --- | --- | --- | --- |
| 01 · Architecture | /10 | /5 | not run | |
| 02 · Pods | /10 | /5 | not run | |
| 03 · Controllers | /10 | /5 | not run | |
| 04 · Services | /10 | /5 | not run | |
| 05 · Namespaces | /10 | /5 | not run | |
| 06 · Configuration | /10 | /5 | not run | |
| 07 · Storage | /10 | /5 | not run | |
| 08 · Health/resources | /10 | /5 | not run | |
| 09 · Security | /10 | /5 | not run | |
| 10 · Troubleshooting | /10 | /5 | not run | |
| **Total** | **/100** | **/50** | | |

Practice states: **not run → observed with guidance → reproduced independently**.
A schema inspection can complete its mini challenge without claiming live volume
provisioning or policy enforcement. Describe what you actually did.

## Capstone reasoning

- My prediction before the fault:
- Bad selector evidence:
- Why ready endpoints on 8081 still failed HTTP:
- Evidence of recovered HTTP and unchanged application Pod UIDs:
- Capstone: not run / observed / reproduced:
- Owned cleanup result:

## Before finishing

- [ ] I distinguished knowledge points from assessed-question coverage.
- [ ] I recorded my own observations rather than claiming CI as personal completion.
- [ ] I removed only resources this exercise created; I checked the namespace target.
- [ ] I kept tokens, kubeconfig contents and Secret data out of shared notes.
- [ ] I can explain one corrected misconception without opening the answer.

This local worksheet does not itself update JSON-driven charts. The shared
learning dashboard records personal assessments separately from authored material
and runtime CI. Link only nonsecret evidence you intend to publish.
