# Security and public-content policy

This repository contains learning material and disposable lab fixtures.
Use synthetic names and public documentation; keep private organizational
references, environment-specific hostnames, credentials, state and saved plans
out of source and issue/PR examples.

## Address literals

Numeric addresses may be used only when their exact values have a verified
official Kubernetes documentation source. The small explicit
[policy](docs/security/ip-policy.json) currently permits loopback and wildcard
listener values described by the [official kubectl reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/).
Wildcard listeners describe binding behavior, not a destination to contact.
No private-network example address is needed in this curriculum. Use a generic
nonresolving hostname or a clearly named input variable instead.

```bash
python3 scripts/check_public_content.py
```

For a private organizational term list, use `--terms-file` with a file outside
tracked content. The check reports file/category/line, never matched secret
values. It detects selected high-confidence formats and the address policy;
it is not a complete secret scanner or publication approval.

## Report a problem

Use a private reporting channel agreed with the maintainer, or GitHub private
vulnerability reporting when enabled. Do not place credentials or private
environment details into a public issue. Supply the affected path/revision and
a minimal redacted description.

If a real credential is discovered, revoke/rotate it through its owner before
relying on content deletion. Historical commits, tags, issue/PR revisions and
workflow outputs require their own review. See [verification boundaries](docs/lab-evidence.md).
Runtime recipes are kept outside enabled workflows until their output has been reviewed.
