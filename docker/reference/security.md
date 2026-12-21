# Security and practical habits

This local training fixture demonstrates a few runtime controls; it is not a
production deployment template or vulnerability assessment.

- Run the application as a non-root UID. Drop unnecessary capabilities and
  request `no-new-privileges`. A non-root container alone does not make daemon
  access safe: controlling a rootful Engine or mounting its socket can grant
  extensive host access. Avoid privileged mode and socket mounts for this lab.
- Use a read-only root filesystem and deliberately scoped writable mounts.
  The lab proves writes to its rootfs are rejected while tmpfs and its data
  volume work. This does not prove every possible host path is read-only.
- Bind lab ports to loopback. Restrict network exposure and choose explicit
  resource limits for real workloads. For example, `--memory 128m --cpus 0.5
  --pids-limit 64` is a starting experiment, not measured sizing for this app.
- Review image provenance, dependencies and updates. Pinning an image digest
  provides a repeatable input; it does not supply future fixes automatically.
  Use scanning/SBOM/signature tooling appropriate to your delivery process and
  verify provenance separately from byte identity.
- Keep secrets out of `ARG`, `ENV`, copied files, Git and image layers. For build
  credentials use BuildKit secret mounts; for runtime credentials use an
  appropriate secret store/mount. A Compose secret can be a plain local file;
  declaring it does not encrypt that source file.
- Avoid logging credentials or uploading daemon config, Docker credentials,
  home directories or application data as CI evidence. This workflow retains
  only its outcome summary and nonsecret fixture runtime log.
- Volumes require deliberate backup/restore and retention. A restart policy,
  healthcheck or volume declaration does not provide a backup or disaster recovery.
- Prefer application logs to stdout/stderr; inspect log rotation for long-lived
  workloads. Define readiness/restart behavior in the deployment environment.

[Engine security](https://docs.docker.com/engine/security/) ·
[Rootless mode](https://docs.docker.com/engine/security/rootless/) ·
[Build secrets](https://docs.docker.com/build/building/secrets/) ·
[Compose secrets](https://docs.docker.com/compose/how-tos/use-secrets/) ·
[Runtime limits](https://docs.docker.com/engine/containers/resource_constraints/).

Rootless Engine and a non-root application user are different controls; rootless
mode also changes how the daemon runs. This project does not reconfigure your
Engine, enable rootless mode, add users to a group or disable TLS verification.
