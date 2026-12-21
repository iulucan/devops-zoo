# Our DevOps CI/CD pipeline and learning path

<p align="center">
  <img src="docs/assets/devops-cicd-pipeline.gif" width="1100" alt="Animated learning pipeline: Git and GitHub, CI, Docker, registry, reviewed GitOps and Helm configuration, Argo CD, Kubernetes, and observation; separate infrastructure and workflow lanes below" />
</p>

[Motion-free diagram](docs/assets/devops-cicd-pipeline.svg) ·
[Open the GIF](docs/assets/devops-cicd-pipeline.gif) ·
[Animation source and regeneration](docs/assets/README.md)

[Start here](README.md) · [Ordered project index](PROJECT_INDEX.md) ·
[Personal learning progress](docs/progress/README.md)

**Decision:** learn the foundations first, then connect them through a repeatable
release pipeline. Use **GitHub Actions as the primary CI route**, compare the same
responsibilities in **Jenkins**, and use **Argo CD for Kubernetes GitOps delivery**.
Use **Argo Workflows for explicit Kubernetes jobs and DAGs** when that work is needed.

This is the reference architecture and curriculum for this repository. Existing
labs demonstrate individual parts; a complete production pipeline is a future
integration goal. The supplied local pipeline guide informed this document; its
examples have been adapted to the actual repository and the boundaries below.

## 1 · The release pipeline

```mermaid
flowchart LR
    Dev[Developer] --> Git[Git branch and GitHub PR]
    Git --> Check[CI checks: Actions or Jenkins]
    Check --> Build[Docker image build and runtime test]
    Build --> Gate[Release checks and artifact evidence]
    Gate --> Registry[(Container registry)]
    Registry -->|Verified image reference| Change[GitOps configuration PR]
    Change -->|Reviewed merge| Desired[Helm chart and environment values in Git]
    Desired --> Argo[Argo CD reconciliation]
    Argo --> K8s[Kubernetes workloads]
    K8s --> Smoke[HTTP and application acceptance checks]
    K8s --> Prom[Prometheus metrics and alerts]
    Prom --> Grafana[Grafana dashboards]
    Smoke --> Decision[Keep release or recover]
    Grafana --> Decision
    Decision -->|Reviewed configuration revert| Change
```

**Who updates GitOps configuration?** A release job or a human proposes the change.
The registry stores artifacts; it does not edit Helm values by itself. In this
learning repository, changes use the authorized `iulucan` workflow. Diagram arrows
express data/control flow, not automatic permission to publish images or deploy.

### Supporting infrastructure and job execution

```mermaid
flowchart LR
    TF[Terraform: reviewed infrastructure plan] --> Infra[VMs, networks or managed Kubernetes]
    Infra --> OS[Linux host and runtime prerequisites]
    Ansible[Ansible: host configuration] --> OS
    OS --> Cluster[Kubernetes platform]
    Managed[Managed service: provider owns selected platform tasks] --> Cluster
    Helm[Helm: render Kubernetes manifests] --> CD[Argo CD: reconcile desired resources]
    CD --> Cluster
    Submit[Authorized job submission or CronWorkflow] --> AW[Argo Workflows controller]
    AW --> Jobs[Workflow task Pods on Kubernetes]
    Cluster --> Jobs
```

Infrastructure changes have their own plan/review/apply lifecycle. They happen
when the platform changes, not on every application commit. Managed Kubernetes
can remove the need to configure its control-plane hosts yourself. Ansible remains
useful for machines and services that you actually administer.

Argo Workflows runs **on** Kubernetes and can also implement CI jobs. Here we first
learn it as a separate task-orchestration path; it is not a mandatory hop between
Argo CD and every application release. Kubernetes workload controllers maintain
Pod state; Argo CD reconciles declared Kubernetes resources.

## 2 · Tool responsibilities and handoffs

| Layer | Tools | Responsibility | Output / handoff |
| --- | --- | --- | --- |
| Operating system | Linux: Ubuntu/Debian and shell | Files, permissions, processes, services, logs and networking | A host you can operate and diagnose |
| Compute | VM / hypervisor / cloud instance | Isolated machines, CPU/RAM/disk, snapshots and network adapters | Linux machines or a disposable lab environment |
| Version control | Git | Commit history, branches, diffs, merge and revert | Reviewed source and configuration revisions |
| Collaboration | GitHub | Repository, issues, PRs, review, checks and artifacts | Accepted changes with traceable evidence |
| CI | GitHub Actions; Jenkins as an alternative | Test, lint, build, validate and package | Tested candidate plus logs and reports |
| Packaging | Docker / BuildKit | Build and exercise an application image | Image identity, metadata and runtime evidence |
| Artifact distribution | Registry: Docker Hub, GHCR, Harbor or local lab registry | Store/retrieve OCI images; compatible registries can also store Helm charts | Pullable references and artifact digests |
| Provisioning | Terraform | Declare and manage provider-backed infrastructure with state | Reviewed infrastructure changes and nonsecret outputs |
| Host configuration | Ansible | Idempotent package, file, user and service configuration | Configured owned hosts and change evidence |
| Workload orchestration | Kubernetes | Schedule Pods, reconcile replicas, expose Services and enforce configured policies | Observable application runtime |
| Manifest packaging | Helm | Parameterize, render and package Kubernetes resources | Chart plus explicit environment values |
| GitOps delivery | Argo CD | Observe Git and reconcile declared resources | Sync/health/drift status and deployed revisions |
| Job orchestration | Argo Workflows | Run container tasks with steps/DAGs, retries and artifacts | Task outcomes and output artifacts |
| Observation | Prometheus, Grafana, Alertmanager | Metrics, queries, dashboards and alert routing | Release and incident evidence |
| Availability checks | Centreon, where applicable | Host/service availability and infrastructure checks | Complementary operational signals |
| Maintenance | Dependabot / Renovate, as a later addition | Propose dependency updates through reviewed changes | Update PRs subject to the same gates |

Git and GitHub are distinct. A VM is a compute boundary; a container is a process
isolation/packaging boundary. Docker-built compatible images can run on Kubernetes
with CRI runtimes such as containerd; installing Docker Engine is not a universal
Kubernetes node requirement.

## 3 · Gates from change to release

| Stage | Input | Checks / action | Exit evidence |
| --- | --- | --- | --- |
| 00 · Prepare platform | Infrastructure/configuration changes | Terraform validation/plan and reviewed apply; Ansible checks and verified changes as applicable | Known target, state ownership and configured platform |
| 01 · Propose | Git branch and issue | Focused diff, clear acceptance and PR | Identified source commit |
| 02 · Verify | PR source | Unit tests, lint, schema checks, chart rendering and relevant runtime lab | All required checks pass at the reviewed head |
| 03 · Package | Tested source | Build image, run it with expected restrictions; define scan/SBOM policy for the eventual release pipeline | Candidate identity and recorded results |
| 04 · Publish | Trusted accepted release | Scoped registry credentials and allowed destination | Published digest; publication is separate from PR validation |
| 05 · Propose deployment | Verified image reference | Update GitOps chart/values, render and review the environment diff | Accepted desired-state commit |
| 06 · Reconcile | Accepted Git state | Argo CD sync under explicit policies and permissions | Expected resources, sync state and workload health |
| 07 · Verify service | Running release | HTTP checks, domain-specific acceptance and relevant metrics | Evidence that the application actually works |
| 08 · Promote or recover | Release evidence | Promote the same verified artifact, or revert desired configuration | Traceable environment change and verified recovery |

### Release identity

Track **source commit**, **image digest**, **chart version** and **GitOps commit**
separately. A commit-shaped tag is convenient but still a mutable registry tag
unless registry policy prevents reassignment. For promotion, reuse the tested
artifact instead of rebuilding a different image for each environment.

Digest-based deployment needs chart/manifests that support that reference; adding
support is part of the eventual release integration, not a claim about every chart
already present. A digest identifies content; it does not by itself establish
security, provenance or a successful application test.

### CI and CD ownership

- PR validation runs with minimal permissions. Untrusted PR code does not receive
  publication or deployment credentials. Review changes to workflow code too.
- A trusted release job publishes only to the intended registry destination.
- A reviewed GitOps configuration change selects what an environment should run.
- For an Argo CD-managed application, Argo CD owns reconciliation. Avoid having
  Jenkins, Actions and an independent Helm release all mutate the same resources.
- Helm is used by Argo CD to render templates; this is not the same lifecycle as
  an independently installed `helm install` release.
- Keep rollback intent in Git. A manual `helm rollback` or `kubectl rollout undo`
  can conflict with GitOps reconciliation. Database migrations may require a
  separate compatibility/recovery plan; reverting an image is not a database undo.

## 4 · Our environment strategy

| Environment | Purpose | Suggested gate | Evidence to retain |
| --- | --- | --- | --- |
| Disposable lab | Learn one bounded behavior | Explicit context/namespace and owned cleanup | Expected failure, recovery and cleanup |
| Development | Integrate accepted changes | Automatic sync after accepted configuration change, if configured | Sync, health and HTTP result |
| Staging | Verify release candidate behavior | Same artifact identity and environment acceptance | Application checks and observation window |
| Production, future | Operate a real service | Explicit promotion policy, appropriate review and recovery readiness | Release identity, operational signals and recovery result |

These are design choices, not environments provisioned by this document. Keep
state, kubeconfigs, credentials and private runtime output outside source control.
Observe throughout implementation; Prometheus/Grafana are not merely a final box
that makes a release correct after the fact.

## 5 · Learning order: foundations before applied projects

The [project index](PROJECT_INDEX.md) and root README follow the canonical order
in [projects.json](docs/structure/projects.json). Folders use stable lowercase topic names; learning order is recorded in the catalogue.
The **step number** is one-based; saved personal assessment keys are independent.

### Foundation bridge before the full CI lessons

Start with Linux, VM/networking concepts and the introductory
[Git](github-actions/docs/git-and-repository-basics.md) and
[GitHub collaboration](github-actions/docs/github-collaboration.md) pages.
Return to the complete Actions project after Docker basics. Understand IP/DNS,
ports, SSH keys, services and ownership before treating a remote VM as a lab target.

| Step | Study block | Existing entry | Outcome |
| --- | --- | --- | --- |
| 01 | Linux + VM/networking foundations; Git/GitHub introduction | [Linux](linux/README.md) and the bridge above | Operate an environment and review a Git diff |
| 02 | Docker fundamentals, including image/registry vocabulary | [Docker](docker/README.md) | Explain image, container, network, storage and registry |
| 03 | GitHub Actions and CI design | [GitHub/Actions](github-actions/README.md) | Connect events, tests, artifacts and failure gates |
| 04 | Terraform and infrastructure lifecycle | [Terraform](terraform/README.md) | Explain plan/apply/state/change/destroy |
| 05 | Ansible and configuration lifecycle | [Ansible](ansible/README.md) | Explain inventory, roles, idempotence and drift |
| 06 | Kubernetes foundations | [Kubernetes](kubernetes/README.md) | Explain Pods, controllers, Services and health |
| 07 | Helm | [Helm](helm/README.md) | Render and verify environment-specific manifests |
| 08 | Jenkins comparison | [Jenkins](jenkins/README.md) | Reproduce CI responsibilities with controller/agent separation |
| 09 | Argo CD, then Argo Workflows | [Argo](argo/README.md) | Separate continuous reconciliation from task execution |
| 10 | Observability and diagnosis | [Monitoring](monitoring/README.md) | Query signals, explain dashboards and test alert recovery |
| Practice | Go and multi-stage builds within Docker | [Multi-stage lab](docker/labs/multi-stage-builds/README.md) | Build and verify the supplied Go service |

The registry and voting application projects are no longer separate course
folders. Registry concepts remain in Docker documentation. Core CI/Kubernetes
labs reuse the supplied Go fixture from the nested Docker lab.

## 6 · Folder organization approach

Use three clear navigation layers with stable topic folders:

| Layer | Entry | Purpose |
| --- | --- | --- |
| Pipeline and sequence | This document | How the tools connect and why the study order exists |
| Ordered project catalogue | [PROJECT_INDEX.md](PROJECT_INDEX.md) | Study step, stable topic path, lab and verification scope |
| Project-local structure | Each project README | Concepts, reference, examples, exercises and runtime evidence |

For topic content, use the existing descriptive roles: `concepts/` or `docs/`,
`reference/`, `examples/`, `exercises/` and a tool-appropriate lab directory.
Create those folders when they have real content; avoid empty cosmetic skeletons.
The shared [progress dashboard](docs/progress/README.md) keeps topic identities
separate from the order in which lessons are studied.

The physical migration updates imports, build contexts, Compose mounts, workflow
filters, current Helm/GitOps source paths, catalogue/migration maps, progress
links and active documentation together. Historical Git SHA/path pairs and archive
tags retain their original trees, especially the Argo recovery drill. Use the
[path migration guide](docs/structure/README.md) for old folder bookmarks.
Saved assessment keys and question IDs retain their original topic meanings; new
recording commands use `docker` and `kubernetes` rather than folder numbers.

## 7 · What is implemented and what comes next

| Capability | Current repository evidence | Remaining integration |
| --- | --- | --- |
| Linux operations | [Linux labs](linux/README.md) | Dedicated VM provisioning and remote administration curriculum |
| Git/CI collaboration | [Actions](github-actions/README.md), [Jenkins](jenkins/README.md) | One coherent release pipeline and a measured comparison |
| Images and runtime | [Docker](docker/README.md), [Go build/runtime](docker/labs/multi-stage-builds/README.md) | Registry publication, scan/SBOM policy and artifact promotion integration |
| Infrastructure | [Terraform](terraform/README.md) uses local terraform_data/state | Provider-backed VM/network/cluster lab with explicit lifecycle |
| Configuration | [Ansible](ansible/README.md) targets localhost | An authorized disposable remote VM exercise |
| Kubernetes and Helm | [Operations](kubernetes/operations/README.md), [Helm lifecycle](helm/docs/release-lifecycle.md) | Connect the same release identity across environments |
| GitOps and workflows | [Argo labs](argo/README.md) | Connect release proposals, deployment checks and selected workflow jobs |
| Observation | [Prometheus/Grafana lab](monitoring/README.md) | Application-specific service objectives and sustained release observation |
| Multi-service application | [Voting reference](kubernetes/README.md) | Complete application data-path verification, not just schema validity |

A passing component lab is evidence for that lab. It does not establish a complete
production platform or personal mastery. Record actual learner assessments in
[My Learning Progress](docs/progress/README.md); keep GitHub activity separate.

## 8 · Official references

Reviewed on 2026-11-08. These sources explain tool behavior; the concrete sequence
and ownership choices above are our repository's learning design.

- [Git documentation](https://git-scm.com/doc) and [GitHub Actions concepts](https://docs.github.com/en/actions/about-github-actions/understanding-github-actions).
- [Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/) and [Docker build concepts](https://docs.docker.com/build/concepts/overview/).
- [Terraform overview](https://developer.hashicorp.com/terraform/intro) and [configuration-management boundary](https://developer.hashicorp.com/terraform/intro/vs/chef-puppet).
- [Ansible introduction](https://docs.ansible.com/projects/ansible/latest/getting_started/introduction.html).
- [Kubernetes container runtimes](https://kubernetes.io/docs/setup/production-environment/container-runtimes/) and [workload controllers](https://kubernetes.io/docs/concepts/workloads/controllers/).
- [Helm OCI registries](https://helm.sh/docs/topics/registries/); follow the tool version used by each lab.
- [Argo CD with Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/) and [automated sync/recovery behavior](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/).
- [Argo Workflows](https://argo-workflows.readthedocs.io/en/latest/), including CI/CD use cases.
- [Prometheus overview](https://prometheus.io/docs/introduction/overview/), [Grafana dashboards](https://grafana.com/docs/grafana/latest/dashboards/) and [Centreon documentation](https://docs.centreon.com/).
- [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).
