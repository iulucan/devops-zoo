# Terraform · quick recall

[Workbook](README.md) · [Capstone](capstone.md)

Ten extra scenarios outside the fifty scored questions.

## 01 · Installation and toolchain

init works in one terminal but terraform is missing in another. What do you inspect?

<details>
<summary>Compare your reasoning</summary>

Compare executable lookup, PATH, aliases/version-manager shims and shell sessions. init prepares a project; it does not install the CLI.

[Revisit the station](01-installation.md).

</details>

## 02 · IaC, providers and resource boundaries

A state record contains replicas=3. Where is the evidence for three running containers?

<details>
<summary>Compare your reasoning</summary>

There is none in this built-in metadata fixture. A real provider/runtime and health checks are separate evidence.

[Revisit the station](02-iac-and-providers.md).

</details>

## 03 · HCL, locals and expressions

You rename two .tf files. Should this reorder resource execution?

<details>
<summary>Compare your reasoning</summary>

No. Dependencies come from the combined configuration graph, not filename order.

[Revisit the station](03-hcl-and-expressions.md).

</details>

## 04 · Inputs, types and validation

Your override map contains api only. Will the default worker entry be retained?

<details>
<summary>Compare your reasoning</summary>

No. The supplied map replaces the default input. Review the full desired set before applying against existing state.

[Revisit the station](04-inputs-and-validation.md).

</details>

## 05 · Plans, apply and exit codes

The CI plan step returns 2. Should it be retried as an error?

<details>
<summary>Compare your reasoning</summary>

With detailed-exitcode, two means a successful changed plan. Review its proposal; distinguish it from error code one.

[Revisit the station](05-plans-and-apply.md).

</details>

## 06 · State, outputs and cleanup

A real cloud object still exists after its state file was removed. Why?

<details>
<summary>Compare your reasoning</summary>

Deleting tracking metadata does not delete infrastructure. Recover/manage the state deliberately rather than repeating blind applies.

[Revisit the station](06-state-and-outputs.md).

</details>

## 07 · for_each and stable addresses

A map key was renamed merely for readability. Why did the plan show delete/create?

<details>
<summary>Compare your reasoning</summary>

The key is part of the resource address. Use deliberate state-address migration when preserving an existing object.

[Revisit the station](07-resource-addresses.md).

</details>

## 08 · Modules and interfaces

A child module cannot see var.environment from the root. What is missing?

<details>
<summary>Compare your reasoning</summary>

Declare the child input and pass it explicitly through the module block; root variable values are not arbitrary inherited globals.

[Revisit the station](08-modules-and-reuse.md).

</details>

## 09 · Bootstrap and software installation

VM creation is green but the website is unavailable. What remains to check?

<details>
<summary>Compare your reasoning</summary>

Guest bootstrap completion/logs, package/service state, listening endpoint and network path. Terraform creation alone is not application health.

[Revisit the station](09-bootstrap-and-installation.md).

</details>

## 10 · CI, security and troubleshooting

A value is sensitive in the CLI. Can its plan JSON be posted publicly?

<details>
<summary>Compare your reasoning</summary>

No. Sensitive display controls do not encrypt normal state or saved plans; JSON inspection can reveal values.

[Revisit the station](10-ci-and-troubleshooting.md).

</details>
