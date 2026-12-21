# 09 · RBAC and workload security

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Distinguish API authorization, admission and runtime restrictions.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-09.1 · Does running a container as non-root grant or remove Kubernetes API permissions?

<details>
<summary>Reveal explained answer</summary>

Not by itself. Linux UID/runtime settings and Kubernetes authentication/authorization operate at different layers. A non-root process can still misuse a mounted powerful token; a root process does not automatically possess an API identity.

</details>

### K01-09.2 · Why disable automountServiceAccountToken for this application?

<details>
<summary>Reveal explained answer</summary>

The fixture has no need to call the Kubernetes API, so it avoids that credential mount. This reduces unnecessary exposure. It does not create network isolation or replace RBAC for workloads that genuinely need API access.

</details>

### K01-09.3 · What do Role and RoleBinding do compared with ClusterRoleBinding?

<details>
<summary>Reveal explained answer</summary>

A Role grants permissions within its namespace; a RoleBinding grants a Role or a ClusterRole within the binding’s namespace. A ClusterRoleBinding grants cluster-wide. Use least privilege and avoid cluster-admin for ordinary application work.

</details>

### K01-09.4 · Does readOnlyRootFilesystem mean every mount is read-only?

<details>
<summary>Reveal explained answer</summary>

No. A separately mounted writable volume can still allow writes. Dropping capabilities, blocking privilege escalation, using seccomp and choosing a non-root UID address other concerns. Inspect the entire Pod spec rather than treating one field as complete security.

</details>

### K01-09.5 · Should a new guide create PodSecurityPolicy objects?

<details>
<summary>Reveal explained answer</summary>

No. PodSecurityPolicy was removed in v1.25. Use supported mechanisms such as Pod Security Admission/Standards and appropriate policy tooling. Admission restrictions do not replace RBAC or a network policy implementation.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k auth can-i get pods
k get deployment hello -o jsonpath='{.spec.template.spec.automountServiceAccountToken}{"\n"}'
k get deployment hello -o jsonpath='{.spec.template.spec.securityContext}{"\n"}'
k get deployment hello -o jsonpath='{.spec.template.spec.containers[0].securityContext}{"\n"}'
```

<details>
<summary>Expected observation and cleanup</summary>

Observe authorization for your current client identity, then inspect the workload’s runtime settings. Explain why these are different subjects. Do not impersonate other accounts, create permissions or print credentials.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> Use auth can-i to diagnose a specific verb/resource/namespace. A successful read does not imply permission to create, delete or read Secrets.

## Official references

- [Rbac](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Pod security standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Deprecation guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)

[← Station 08](08-health-and-resources.md) · [Hub](README.md) · [Station 10 →](10-troubleshooting.md)
