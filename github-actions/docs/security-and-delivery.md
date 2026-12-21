# Security and the delivery boundary

Start with `permissions: contents: read`, SHA-pinned reviewed actions and checkout
`persist-credentials: false`. Grant write scopes only to the job that needs them.
A full SHA fixes a revision, but still requires review and regular security updates.

## Trust the event, source and runner deliberately

| Situation | Practice |
| --- | --- |
| Untrusted PR | Test without publication credentials or privileged infrastructure |
| `pull_request_target` | Understand base-context privileges; never check out/run untrusted PR code with them |
| Script input | Pass event text through environment variables and quote it |
| Self-hosted runner | Isolate/clean the machine; untrusted code can persist beyond a job |
| Third-party action | Review source, pin SHA, minimize its token/secrets |
| Logs/artifacts | Inspect for accidental secrets; masking is not a complete data-loss control |

Fork and Dependabot runs have special token/secret restrictions. Do not solve a
failed secret-dependent PR job by adding a powerful long-lived token to every run.
Environment and organization policies can further restrict execution.

## OIDC: short-lived identity, with an external trust policy

An OIDC deployment job commonly needs `id-token: write` to request a token.
The cloud must also trust the issuer, expected audience and narrowly scoped
subject/repository/ref or environment claims. That permission alone configures
neither a cloud role nor a deployment. Keep the resulting cloud role limited to
its target environment. This lab does **not** authenticate to a cloud provider.

## Delivery versus deployment

A passing candidate is ready for an explicit release decision. Design a deployment
job around an environment such as `staging`, protected branches, scoped credentials
and an immutable artifact identity. Required reviewers and other environment
protection features vary by repository visibility and GitHub plan; check actual
settings rather than assuming every environment name creates an approval gate.

A manual `workflow_dispatch` is not an approval boundary. An `environment` field
also does not create a working deployment command. Verify rollout readiness,
service behavior and recovery separately before marking delivery complete.

For GitOps, CI publishes a verified immutable image and proposes a manifest update.
Argo CD then reconciles that desired state. CI does not need a cluster-admin
kubeconfig to run `kubectl apply`. Protect both application source and desired-
state changes: merging a bad digest can trigger an otherwise correct controller.

References: [secure use](https://docs.github.com/en/actions/reference/security/secure-use),
[OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect),
[environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).
