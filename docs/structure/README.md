# Repository structure

[Topic catalogue](../../PROJECT_INDEX.md) · [Every file](file-index.md)

The ten core topics use stable lowercase names. Multi-stage builds live under
`docker/labs/multi-stage-builds/`; structured Kubernetes material is in
`kubernetes/`. The `devops-hands-on/` scratchpad is for exploratory practice; `k8s-certifications/` points to k8s-yaml-zoo.

Use `01-topic.md` for ordered lesson series. Tool entry names remain standard:
Dockerfile, Jenkinsfile, Chart.yaml, main.tf and go.mod.

[projects.json](projects.json) defines the learning order, entry points and
verification scope. The root learning table, project index and complete file
index are generated from that catalogue and the tracked tree.

```bash
git add path/to/changed/files
python3 scripts/repository_index.py --write
python3 scripts/check_repository.py
python3 scripts/check_public_content.py
```

`.github/workflows/` contains enabled public checks. Runtime reference recipes
are in `github-actions/workflow-examples/`; they require output review before activation.
Local `.lab-output/`, state, plans, caches and credentials are excluded.
See [SECURITY.md](../../SECURITY.md) and [verification boundaries](../lab-evidence.md).
