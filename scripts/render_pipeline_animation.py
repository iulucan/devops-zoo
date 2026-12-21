#!/usr/bin/env python3
"""Render the CI/CD learning diagram as a motion-free SVG and a looping GIF."""
import argparse
from html import escape
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1280, 860
FRAMES_PER_STAGE, DURATION_MS = 16, 90
STAGES = (
    ('Git / GitHub', 'Branch, issue and pull request', 'Review the source change', 'git'),
    ('CI', 'GitHub Actions / Jenkins', 'Test, lint and validate', 'checks'),
    ('Docker', 'Build and exercise the image', 'Record the tested candidate', 'boxes'),
    ('Registry', 'Store the release artifact', 'Keep its verified identity', 'registry'),
    ('GitOps / Helm', 'Review chart and values', 'Select the release in Git', 'document'),
    ('Argo CD', 'Reconcile desired resources', 'Observe sync and drift', 'sync'),
    ('Kubernetes', 'Run and reconcile workloads', 'Check readiness and HTTP', 'cluster'),
    ('Observe', 'Prometheus + Grafana', 'Use evidence to decide', 'metrics'),
)
POSITIONS = [(44 + i * 310, 176) for i in range(4)] + [(974 - i * 310, 385) for i in range(4)]
EDGES = (
    ((304, 242), (354, 242)), ((614, 242), (664, 242)), ((924, 242), (974, 242)),
    ((1104, 308), (1104, 385)), ((974, 451), (924, 451)),
    ((664, 451), (614, 451)), ((354, 451), (304, 451)),
)
COLORS = {'bg': '#0b1220', 'panel': '#142136', 'edge': '#344d70', 'text': '#eef5ff',
          'muted': '#a9bbd0', 'cyan': '#55dcd1', 'violet': '#b5a4ff', 'gold': '#f2c66d'}


def text(x, y, value, size=16, color='text', extra=''):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{COLORS[color]}" '
            f'{extra}>{escape(value)}</text>')


def icon(name, x, y, color):
    common = f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    shapes = {
        'git': '<path d="M7 7V27Q7 33 15 33H28M7 17Q26 17 26 7"/><circle cx="7" cy="5" r="3"/><circle cx="26" cy="5" r="3"/><circle cx="30" cy="33" r="3"/>',
        'checks': '<path d="m2 8 3 3 5-6M15 8H34m-32 13 3 3 5-6m5 3H34m-32 13 3 3 5-6m5 3H34"/>',
        'boxes': '<rect x="1" y="21" width="10" height="10" rx="2"/><rect x="14" y="21" width="10" height="10" rx="2"/><rect x="27" y="21" width="10" height="10" rx="2"/><rect x="14" y="8" width="10" height="10" rx="2"/><rect x="27" y="8" width="10" height="10" rx="2"/>',
        'registry': '<ellipse cx="19" cy="7" rx="17" ry="6"/><path d="M2 7v24c0 8 34 8 34 0V7M2 19c0 8 34 8 34 0"/>',
        'document': '<path d="M6 2h20l8 8v27H6ZM26 2v9h8M12 18h15M12 25h15M12 32h8"/>',
        'sync': '<path d="M33 14A15 15 0 0 0 7 8l-4 6M3 4v10h10M5 25a15 15 0 0 0 26 6l4-6M35 35V25H25"/>',
        'cluster': '<path d="m19 1 16 9v18l-16 9-16-9V10ZM19 1v36M3 10l32 18M35 10 3 28"/><circle cx="19" cy="19" r="6" fill="#142136"/>',
        'metrics': '<rect x="1" y="3" width="37" height="29" rx="4"/><path d="m5 24 7-7 6 4 7-11 8 5M14 38h12M20 32v6"/>',
    }
    return f'<g transform="translate({x} {y}) scale(.8)" {common}>{shapes[name]}</g>'


def diagram(frame=None):
    active = frame // FRAMES_PER_STAGE if frame is not None else None
    phase = (frame % FRAMES_PER_STAGE) / FRAMES_PER_STAGE if frame is not None else 0
    b = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="860" viewBox="0 0 1280 860" '
         'role="img" aria-labelledby="title description">',
         '<title id="title">Our DevOps CI/CD learning pipeline</title>',
         '<desc id="description">Git and GitHub to CI, Docker, registry, reviewed GitOps and Helm configuration, '
         'Argo CD, Kubernetes and observation. Terraform and Ansible prepare owned Linux/VM infrastructure. '
         'Argo Workflows runs optional task Pods on Kubernetes. This is a conceptual learning diagram, not live run status.</desc>',
         '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse">'
         '<path d="M0 0 8 4 0 8Z" fill="#55dcd1"/></marker>'
         '<marker id="mutedArrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse">'
         '<path d="M0 0 8 4 0 8Z" fill="#a9bbd0"/></marker></defs>',
         '<g font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
         '<rect width="1280" height="860" rx="24" fill="#0b1220"/>',
         text(44, 43, 'DEVOPS PROJECTS / FROM CODE TO OPERATIONS', 13, 'cyan', 'letter-spacing="2"'),
         text(44, 91, 'Our CI/CD learning pipeline', 38, extra='font-weight="700"'),
         text(44, 125, 'Build once. Review the desired state. Reconcile and observe.', 17, 'muted'),
         '<rect x="1002" y="25" width="234" height="32" rx="16" fill="#142136"/>',
         text(1119, 46, 'CONCEPTUAL FLOW', 12, 'muted', 'text-anchor="middle" letter-spacing="1"')]
    for i, (start, end) in enumerate(EDGES):
        x1, y1 = start; x2, y2 = end
        current = active == i
        b.append(f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{COLORS["cyan" if current else "edge"]}" '
                 f'stroke-width="{3 if current else 2}" marker-end="url(#{"arrow" if current else "mutedArrow"})"/>')
        if current:
            t = .5 - .5 * math.cos(math.pi * phase)
            b.append(f'<circle cx="{x1 + (x2-x1)*t:.2f}" cy="{y1 + (y2-y1)*t:.2f}" r="5" fill="#f2c66d"/>')
    b.append(text(1118, 349, 'Release PR', 12, 'muted'))
    for i, ((title, subtitle, detail, symbol), (x, y)) in enumerate(zip(STAGES, POSITIONS)):
        is_active = active == i
        color = 'cyan' if i < 4 else 'violet'
        if is_active:
            b.append(f'<rect x="{x-5}" y="{y-5}" width="270" height="142" rx="20" fill="{COLORS[color]}" opacity=".14"/>')
        b.append(f'<rect x="{x}" y="{y}" width="260" height="132" rx="16" fill="#142136" '
                 f'stroke="{COLORS[color] if is_active else COLORS["edge"]}" stroke-width="{2.5 if is_active else 1}"/>')
        b += [icon(symbol, x+20, y+17, COLORS[color]),
              text(x+238, y+34, f'{i+1:02d}', 13, color, 'text-anchor="end"'),
              text(x+20, y+75, title, 22, extra='font-weight="600"'),
              text(x+20, y+101, subtitle, 14, 'muted'),
              text(x+20, y+121, detail, 12, color if is_active else 'muted')]
    b += [text(44, 552, 'SUPPORTING PLATFORM', 12, 'gold', 'letter-spacing="1.5"'),
          text(974, 552, 'KUBERNETES JOBS', 12, 'violet', 'letter-spacing="1.5"'),
          '<path d="M424 625V517" fill="none" stroke="#a9bbd0" stroke-width="1.5" stroke-dasharray="5 5" marker-end="url(#mutedArrow)"/>',
          '<path d="M544 517V580H1104V625" fill="none" stroke="#b5a4ff" stroke-width="1.5" stroke-dasharray="5 5" marker-end="url(#mutedArrow)"/>',
          text(650, 572, 'Optional task execution on the platform', 12, 'muted'),
          '<path d="M304 683H354" fill="none" stroke="#a9bbd0" stroke-width="1.5" marker-end="url(#mutedArrow)"/>',
          '<path d="M664 683H614" fill="none" stroke="#a9bbd0" stroke-width="1.5" marker-end="url(#mutedArrow)"/>']
    support = [('Terraform', 'Infrastructure plan and state', 'Provision when needed'),
               ('Linux / VM', 'Compute, networking, runtime', 'The owned host foundation'),
               ('Ansible', 'Host configuration and drift', 'Configure what you operate'),
               ('Argo Workflows', 'Steps, DAGs and task Pods', 'Jobs with explicit outcomes')]
    for i, (title, subtitle, detail) in enumerate(support):
        x = 44 + i * 310
        b += [f'<rect x="{x}" y="625" width="260" height="118" rx="16" fill="#101b2d" stroke="#344d70"/>',
              text(x+18, 663, title, 21, 'violet' if i == 3 else 'gold', 'font-weight="600"'),
              text(x+18, 694, subtitle, 14, 'muted'), text(x+18, 719, detail, 12, 'muted')]
    if active is None:
        caption = 'Follow the arrows: a release change moves through eight connected responsibilities.'
    else:
        caption = f'{active+1:02d} / 08  {STAGES[active][0]}  —  {STAGES[active][2]}'
    b += [text(44, 788, caption, 17, 'text'),
          '<rect x="44" y="810" width="1192" height="4" rx="2" fill="#26364d"/>']
    if frame is not None:
        amount = (frame + 1) / (len(STAGES) * FRAMES_PER_STAGE)
        b.append(f'<rect x="44" y="810" width="{1192*amount:.2f}" height="4" rx="2" fill="#55dcd1"/>')
    b += [text(44, 841, 'Observe → review → improve     •     Supporting tools have their own change lifecycles.', 13, 'muted'),
          '</g></svg>']
    return '\n'.join(b) + '\n'


def render_png(svg, output):
    subprocess.run(['rsvg-convert', '--format=png', '--output', str(output)],
                   input=svg.encode(), check=True, capture_output=True)


def optimize_gif(source, target):
    """Keep the shared indexed palette while encoding only frame differences."""
    from PIL import GifImagePlugin, Image
    previous = GifImagePlugin.LOADING_STRATEGY
    GifImagePlugin.LOADING_STRATEGY = GifImagePlugin.LoadingStrategy.RGB_AFTER_DIFFERENT_PALETTE_ONLY
    try:
        with Image.open(source) as image:
            frames = []
            for index in range(image.n_frames):
                image.seek(index)
                frames.append(image.copy())
        frames[0].save(target, save_all=True, append_images=frames[1:],
                       duration=DURATION_MS, loop=0, optimize=True, disposal=1)
    finally:
        GifImagePlugin.LOADING_STRATEGY = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'docs/assets')
    args = parser.parse_args()
    for program in ('rsvg-convert', 'ffmpeg'):
        if not shutil.which(program):
            parser.exit(1, f'Install {program} to regenerate the diagram and GIF.\n')
    try:
        import PIL  # noqa: F401 - fail before rendering if the optional encoder is absent.
    except ImportError:
        parser.exit(1, 'Install scripts/requirements-visuals.txt to optimize the GIF.\n')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    poster = args.output_dir / 'devops-cicd-pipeline.svg'
    poster.write_text(diagram())
    with tempfile.TemporaryDirectory(prefix='pipeline-animation-') as folder:
        directory = Path(folder)
        count = len(STAGES) * FRAMES_PER_STAGE
        for frame in range(count):
            render_png(diagram(frame), directory / f'{frame:03d}.png')
            if (frame + 1) % 32 == 0:
                print(f'Rendered {frame+1}/{count} vector frames', flush=True)
        target = args.output_dir / 'devops-cicd-pipeline.gif'
        encoded = directory / 'encoded.gif'
        # One shared palette prevents frame-to-frame color flicker. Rectangle
        # differencing keeps the repeated diagram compact; no image service is used.
        subprocess.run([
            'ffmpeg', '-v', 'error', '-y', '-framerate', f'1000/{DURATION_MS}',
            '-i', str(directory / '%03d.png'), '-filter_complex_threads', '1',
            '-filter_complex',
            '[0:v]split[a][b];[a]palettegen=max_colors=192:stats_mode=diff[p];'
            '[b][p]paletteuse=dither=none:diff_mode=rectangle',
            '-frames:v', str(count), '-loop', '0', str(encoded),
        ], check=True)
        optimize_gif(encoded, target)
    print(f'Generated {poster.name} and {target.name}: {WIDTH}x{HEIGHT}, '
          f'{count} frames, {count*DURATION_MS/1000:.2f}s loop, {target.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
