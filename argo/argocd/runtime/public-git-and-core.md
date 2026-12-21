# Core, public Git and credential boundaries

## Argo CD Core

Core provides the controller and repository rendering path without the full
API-server/UI login flow. Controller reconciliation is separate from user
login, SSO, production tenancy and cloud delivery.
The lab pins its installation manifest and verifies the download digest.

## Public Git source

The only source URL is `https://github.com/iulucan/devops-zoo.git`.
No repository token, deploy key or stored personal access token is required.
The runtime guard accepts only the intended repository and maintainer actor.
The helper rejects a supplied Git token rather than accidentally demonstrating
authenticated access to an already public repository.

A successful fetch demonstrates public Git availability and reconciliation.
It does not demonstrate access control for a private repository. A future
private-source exercise needs a separately scoped fixture and explicit claim.
Never commit a credential or print Secret YAML as a debugging shortcut.

## Project boundaries

The bootstrap AppProject can create Applications only in the controller namespace.
The child AppProject permits only this repository, the owned workload namespace
and the ConfigMap/Deployment/Service resource set. No automatic sync or broad
cluster-resource permission is needed. These are learning boundaries, not a
complete multi-tenant production design.

## Output boundaries

Raw controller events can contain generated addresses and environment details.
Keep them private. Before activating the runtime recipe, export only a reviewed,
small summary of expected outcomes and cleanup; do not upload an entire report directory.
