# Pipeline animation

[Pipeline guide](../../DEVOPS_CICD_PIPELINE.md) ·
[Animated GIF](devops-cicd-pipeline.gif) · [Motion-free SVG](devops-cicd-pipeline.svg)

The animation illustrates the guide's eight release responsibilities. A highlighted
card, moving handoff dot and stage caption guide the eye through the sequence.
Terraform, Linux/VM and Ansible form a separate platform lane; Argo Workflows
receives optional Kubernetes jobs. The registry-to-configuration handoff is a
release PR, not the registry editing Git on its own.

This is a conceptual learning diagram, not a live CI run or completion dashboard.
The guide's text and Mermaid diagrams remain the full explanation. Use the SVG
link above for the same map without motion.

## Regenerate from source

The [renderer](../../scripts/render_pipeline_animation.py) generates both assets
from one code-native vector layout. Prerequisites are Python 3.10+, librsvg's
`rsvg-convert`, FFmpeg, Pillow from [requirements-visuals.txt](../../scripts/requirements-visuals.txt),
and system fonts. It needs no API key or network access.
Run from repository root:

```bash
python3 scripts/render_pipeline_animation.py
```

To preview changes outside the tracked assets, choose an ignored output folder:

```bash
python3 scripts/render_pipeline_animation.py --output-dir .lab-output/pipeline-animation
```

The default output paths are only `docs/assets/devops-cicd-pipeline.svg` and
`docs/assets/devops-cicd-pipeline.gif`. Temporary raster frames are removed after
encoding. FFmpeg builds a shared palette; Pillow reuses indexed frames and keeps
only frame differences, so the diagram stays compact without color flicker.
Fonts and renderer/encoder versions can change the encoded bytes; inspect the
result visually when regenerating rather than assuming a binary checksum match.

## Format and review

- Canvas: **1280 × 860**, matching the SVG viewBox.
- Animation: **128 frames**, **90 ms per frame**, approximately **11.52 seconds**,
  repeating continuously, without flashing or zooming.
- Meaning stays in the text and connectors as well as color: stage numbers,
  labels, supporting lanes and a changing caption remain visible.
- Keep the static alternative, meaningful alt text and source link beside the GIF.
- Inspect the first, middle and final stages and confirm text stays inside cards.
- Check that only generated assets changed, then regenerate the repository indexes
  after staging new files and run the repository checker.

FFmpeg's companion `ffprobe` can inspect the encoded file:

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,nb_frames,duration \
  -of default=noprint_wrappers=1 docs/assets/devops-cicd-pipeline.gif
```

## README cover and supplied illustrations

The [README](../../README.md) displays only the containers-and-tools animation
as its cover. The supplied pipeline doodle remains available as an alternate illustration.

| Asset | Scene | Original format |
| --- | --- | --- |
| [Pipeline doodle](devops-zoo-bw-doodle.gif) | Commit → build → test → deploy → monitor | 900 × 396, 48 frames |
| [Containers and tools](devops-zoo-bw-containers.gif) | Docker, CI/CD, Vault, Ansible and Helm aboard the pipeline ship | 900 × 446, 48 frames |

The GIF bytes are preserved without recompression. The cover keeps its original
aspect ratio. These are conceptual illustrations, not live pipeline
status or proof that every illustrated tool is implemented in this curriculum.

The earlier [Kubernetes sea cover](k8s-zoo-sea.gif) remains available as a supplied
illustration; the root README uses the DevOps containers-and-tools cover.
