# Capstone · a successful recipe is not a running website

[Workbook](README.md) · [Installation use case](../use-cases/02-nginx-cloud-init.md) · [Worksheet](progress-template.md)

> Terraform applied successfully, yet no Nginx process is running on your
> workstation. Is the provider broken, or did the apply manage a different thing?

## Predict before running

Read [bootstrap/main.tf](../use-cases/bootstrap/main.tf) and explain:

1. Which provider/resource/address will appear in the plan?
2. Does an invalid title such as `bad<title>` fail validation or install anything?
3. What will `packages: [nginx]` mean in a state-backed YAML string?
4. Will changing the title replace this built-in record or update it in place?
5. Which observations would establish an actual guest installation instead?

<details>
<summary>Reveal the reasoning</summary>

The plan manages **terraform_data.bootstrap** with the built-in Terraform
provider. The invalid title is rejected before apply. A valid package list is
installation intent in a recipe; it is not a package operation. Changing this
record's input updates it in place with its ID preserved. A real VM/cloud-init
execution, successful package/service state and an actual HTTP response are
different evidence. No such VM or service is created by this local lab.

</details>

## Run the repeatable check

From repository root, with Python 3.10+ and a compatible Terraform CLI:

```bash
python3 terraform/use-cases/verify_bootstrap.py
cat .lab-output/terraform/bootstrap-summary.json
```

The driver checks the exact invalid-input error, expected provider/address/actions
before each apply, complete decoded recipe, two no-change plans with exit 0,
stable identity across the title update, destroy, empty state and owned directory
cleanup. It keeps only a small nonsecret summary in ignored lab output.

| Claim | Required observation |
| --- | --- |
| Intended validation failed | Exit 1 and the specific title validation message |
| Local recipe applied | One built-in record; decoded configuration matches contract |
| No change | Detailed plan status 0 with the same chosen input |
| Update in place | One update action and identical before/after record ID |
| Clean completion | Destroy action, empty state list, temporary directory absent |
| Nginx installed on a real VM | Separate guest bootstrap/package/service/HTTP evidence |

## Independent round

Use the [manual temporary recipe workflow](../use-cases/02-nginx-cloud-init.md#inspect-the-rendered-recipe-yourself)
to inspect the output yourself. Predict the effects of a title change before
planning it. Do not modify an expected value merely to accept an unintended
plan. Keep these two statements distinct in your note:

- “Terraform rendered and stored an Nginx installation recipe.”
- “An owned VM booted, installed Nginx and returned the expected HTTP page.”

Only the first is proven here. The VM reference shows how to obtain the second
when you have an appropriate reviewed environment. A cloud-init schema check,
when available, also remains distinct from boot/runtime success.

Mark `observed` after following the solution; mark `reproduced` after explaining
and repeating independently. Neither a CI pass nor reading this answer sets
your personal score. [Record your assessment](../../docs/progress/automation.md#terraform-example).
