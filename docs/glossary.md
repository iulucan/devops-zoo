# Glossary

- **TRE** — Trusted Research Environment: an isolated environment where
  sensitive data is processed, with no direct data egress.
- **SPE** — Secure Processing Environment: a related concept, emphasizing
  controlled, auditable compute access to sensitive data.
- **Workspace** — a project boundary within a platform; services and
  permissions are scoped to it.
- **Session** — a running graphical/terminal application instance a user
  launches inside a workspace.
- **Workspace service** — a Helm-chart-based service made available to
  every session within a workspace (e.g. a shared package index or
  orchestration tool).
- **Service values file** — the platform-specific `values.yaml` overlay a
  service's Helm chart needs so it integrates correctly with the platform
  (naming, networking, auth hooks, etc.).
- **Container registry** — a service (e.g. Harbor, Docker Hub) used to
  host and version application images.
- **SATRE** — a public specification framework for assessing secure
  research/compute environments against security and compliance controls.
