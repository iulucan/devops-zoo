#!/usr/bin/env python3
"""Build the project catalogue and complete tracked-file index deterministically."""
import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / 'docs/structure/projects.json'
OUTPUTS = ('PROJECT_INDEX.md', 'docs/structure/file-index.md', 'README.md')
ORDER_START = '<!-- learning-order:start -->'
ORDER_END = '<!-- learning-order:end -->'


def tracked_files():
    names = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    return sorted(name for name in names if name and (ROOT / name).is_file())


def projects():
    return json.loads(CATALOGUE.read_text())['projects']



def learning_projects():
    data = json.loads(CATALOGUE.read_text())
    catalogue = {item['id']: item for item in data['projects']}
    order = data.get('learning_order')
    if (not isinstance(order, list) or any(not isinstance(item, str) for item in order)
            or len(order) != len(catalogue) or set(order) != set(catalogue)):
        raise ValueError('learning_order must contain every project ID exactly once')
    if order != [item['id'] for item in data['projects']]:
        raise ValueError('learning_order must match the catalogue sequence')
    return [catalogue[project_id] for project_id in order]


def render_readme():
    original = (ROOT / 'README.md').read_text()
    if original.count(ORDER_START) != 1 or original.count(ORDER_END) != 1:
        raise ValueError('README must contain exactly one learning-order marker pair')
    start = original.index(ORDER_START) + len(ORDER_START)
    end = original.index(ORDER_END)
    if end < start:
        raise ValueError('README learning-order markers are reversed')
    columns = ('Step', 'Topic', 'What you will find')
    lines = ['', '', '| ' + ' | '.join(columns) + ' |',
             '| ' + ' | '.join('---' for _ in columns) + ' |']
    for step, item in enumerate(learning_projects(), 1):
        lines.append(f"| {step:02d} | [{item['title']}]({item['path']}/{item['start']}) | {item['summary']} |")
    return original[:start] + '\n'.join(lines) + '\n\n' + original[end:]


def clean(text):
    return re.sub(r'\s+', ' ', text).replace('|', '\\|').strip()[:150]


def purpose(name):
    known = {'PROJECT_INDEX.md':'Generated project catalogue and learning entry points',
             'docs/structure/file-index.md':'Generated complete tracked-file catalogue',
             'docs/structure/projects.json':'Canonical project metadata used by the index builder',
             'docs/structure/migration.json':'Old-to-current project and file path mapping',
             '.gitignore':'Ignored generated state, caches and local evidence'}
    if name in known:
        return known[name]
    path = ROOT / name
    if path.suffix == '.gif': return 'Animated learning illustration; binary asset'
    if path.suffix == '.pdf': return 'Certificate document; binary asset'
    if path.suffix == '.svg': return 'Repo-native SVG learning illustration'
    text = path.read_text()
    if path.suffix == '.md':
        heading = next((line.lstrip('# ').strip() for line in text.splitlines() if line.startswith('# ')), '')
        description = re.search(r'^description:\s*(.+)$', text, re.M)
        return clean(heading or (description.group(1) if description else 'Markdown documentation'))
    if name.startswith('.github/workflows/'):
        match = re.search(r'^name:\s*(.+)$', text, re.M)
        return 'CI workflow: ' + clean(match.group(1) if match else path.stem)
    if path.name.startswith('Dockerfile'): return 'Container build recipe'
    if path.name in ('compose.yaml','compose.yml'): return 'Compose service, network and storage definition'
    if path.suffix == '.py':
        doc = ast.get_docstring(ast.parse(text))
        if doc: return clean(doc.split('\n')[0])
        if path.name.startswith('test_'): return 'Python regression tests'
        if path.name.startswith('verify_'): return 'Behavioral lab verifier and evidence checks'
        if path.name == 'app.py': return 'Sample HTTP application'
        return 'Python application or lab support'
    if path.suffix == '.sh':
        comment = next((line.lstrip('# ').strip() for line in text.splitlines()[1:8] if line.startswith('# ') and not line.startswith('# Usage:')), '')
        return clean(comment or 'Shell lab runner or owned-resource helper')
    if path.name == 'Jenkinsfile': return 'Declarative Jenkins build, test and evidence pipeline'
    if path.suffix == '.groovy': return 'Jenkins controller bootstrap configuration'
    if path.suffix in ('.yaml','.yml'):
        kinds = list(dict.fromkeys(re.findall(r'^kind:\s*(\S+)',text,re.M)))
        if kinds:return 'Kubernetes resource: ' + ', '.join(kinds)
        if 'templates/' in name:return 'Helm-rendered Kubernetes template'
        if 'prometheus/' in name:return 'Prometheus scrape, alert or rule-test configuration'
        if 'grafana/' in name:return 'Grafana dashboard/datasource provisioning'
        if 'ansible/' in name:return 'Ansible inventory, playbook, role or handler configuration'
        return 'YAML configuration or environment values'
    if path.suffix == '.json':
        if path.name.endswith('schema.json'):return 'JSON Schema for configuration validation'
        if 'dashboards/' in name:return 'Provisioned Grafana dashboard'
        return 'Structured configuration, source revisions or toolchain lock'
    if path.suffix == '.tf':return 'Terraform configuration: '+path.stem
    if path.suffix == '.tfvars':return 'Nonsecret example Terraform inputs'
    if path.suffix == '.j2':return 'Ansible-rendered application configuration template'
    if path.suffix == '.tpl':return 'Helm naming and reusable template helpers'
    if path.name.startswith('requirements'):return 'Python dependency requirements or lock'
    if path.name == 'plugins.txt':return 'Jenkins plugin versions'
    if path.name == 'go.mod':return 'Go module and toolchain declaration'
    if path.suffix == '.go':return 'Go HTTP service tests' if path.stem.endswith('_test') else 'Go HTTP service implementation'
    if path.suffix in ('.service','.timer'):return 'Offline systemd '+path.suffix[1:]+' example'
    if path.name == 'ssh_config':return 'Offline SSH client policy example'
    if path.name.startswith('.dockerignore'):return 'Container build-context exclusions'
    if path.name == '.helmignore':return 'Helm packaging exclusions'
    return 'Project configuration, fixture or supporting source'


def render_project_index():
    lines = ['# Project index', '',
        'Stable topic names identify folders; the table records the suggested learning order.',
        'For every tracked source file, use the [file index](docs/structure/file-index.md).',
        '[Pipeline and learning path](DEVOPS_CICD_PIPELINE.md) · [Repository map](docs/structure/README.md) · [Cheat sheets](CHEATSHEET.md) · [Evidence](docs/lab-evidence.md)', '',
        '| Step | Project | Summary | Verification scope |', '| --- | --- | --- | --- |']
    for step, item in enumerate(learning_projects(), 1):
        lines.append(f"| {step:02d} | [{item['title']}]({item['path']}/{item['start']}) | {item['summary']} | {item['verification']} |")
    lines += ['', '## Suggested starting routes', '',
        '- Start with Linux, VM/networking vocabulary and the Git/GitHub introduction; see the pipeline guide for the bridge.',
        '- Follow the ordered table for Docker, CI, infrastructure/configuration, Kubernetes/Helm, Jenkins, Argo and observation.',
        '- Explore Go and multi-stage builds inside the Docker labs after the foundations.',
        '- CI and Kubernetes labs reuse the supplied Go application from docker/labs/multi-stage-builds.', '',
        'Runtime CI evidence applies to its named lab, not every reference manifest in a project.',
        'Learner repetition is tracked separately in the [learning plan](docs/learning-plan.md).']
    for item in learning_projects():
        base=item['path']
        lines += ['', f"## {item['id']} · {item['title']}", '', item['summary'], '',
                  f"- Folder: [{base}]({base}/README.md)",
                  f"- Prerequisites: {item['prerequisites']}.",
                  f"- Practice: [{item['lab']}]({base}/{item['lab']})"]
        if item.get('exercises'):lines.append(f"- Questions and answers: [practice workbook]({base}/{item['exercises']}).")
        if item.get('reference'):lines.append(f"- Quick access: [reference]({base}/{item['reference']}).")
        lines.append(f"- Verification: {item['verification']}.")
        if item.get('workflow'):lines.append(f"- Workflow: [{Path(item['workflow']).name}]({item['workflow']}).")
        lines.append('- Cleanup: follow the owning lab guide; remove only resources that exercise created.')
    lines += ['', 'Generated from [projects.json](docs/structure/projects.json).',
              'After editing the catalogue, run `python3 scripts/repository_index.py --write`.', '']
    return '\n'.join(lines)


def render_file_index():
    groups = defaultdict(list)
    files=tracked_files()
    for name in files:
        groups[name.split('/')[0] if '/' in name else 'Root files'].append(name)
    lines=['# Complete tracked-file index','',
           'Every versioned file is listed below, including CI, topic guides and shared assets.',
           'Local `.git/`, `.lab-output/`, ignored caches and credentials are excluded.',
           f'Total tracked files: **{len(files)}**.', '',
           '[Project catalogue](../../PROJECT_INDEX.md) · [Structure conventions](README.md) · [Verification scope](../lab-evidence.md)', '']
    for group in sorted(groups):
        lines += ['## '+group, '', '| File | Purpose |', '| --- | --- |']
        for name in groups[group]:
            label = name.split('/',1)[1] if group != 'Root files' else name
            lines.append(f'| [{label}](../../{quote(name,safe="/._-")}) | {purpose(name)} |')
        lines.append('')
    lines += ['Generated by `python3 scripts/repository_index.py --write` from the Git index.',
              'Stage new files before generating; run `--check` in CI to detect stale indexes.', '']
    return '\n'.join(lines)


def generated():
    return dict(zip(OUTPUTS,(render_project_index(),render_file_index(),render_readme())))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',action='store_true');mode.add_argument('--check',action='store_true')
    args=parser.parse_args()
    stale=[]
    try:
        outputs = generated()
    except ValueError as error:
        parser.exit(1, f'Invalid catalogue/navigation: {error}\n')
    for name,text in outputs.items():
        path=ROOT/name
        if args.write:path.write_text(text)
        elif not path.exists() or path.read_text()!=text:stale.append(name)
    if stale:parser.exit(1,'Stale indexes: '+', '.join(stale)+'; run --write after staging new files.\n')
    print('PASS project and complete-file indexes '+('generated' if args.write else 'are current'))


if __name__=='__main__':main()
