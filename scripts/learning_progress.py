#!/usr/bin/env python3
"""Validate personal learning snapshots and calculate explicitly measured scores."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'docs/progress/sessions.json'
PROFILES = {
    'linux': {
        'slug': 'linux', 'folder_id': 'linux',
        'short': 'Linux', 'title': 'Linux foundations', 'folder': 'linux',
        'template': 'linux-session.json', 'page': 'linux.md', 'asset_prefix': 'linux-',
        'stations': ('Distributions', 'Terminal/paths', 'Files/links', 'Text/pipelines',
                     'Permissions', 'Processes', 'Packages', 'Networking', 'Storage', 'Services/logs'),
        'lessons': ('distributions', 'terminal-and-paths', 'files-and-links', 'text-and-pipelines',
                    'permissions', 'processes', 'packages', 'networking', 'storage', 'services-and-logs'),
    },
    '00': {
        'slug': 'docker', 'folder_id': 'docker',
        'short': 'Docker', 'title': 'Docker foundations', 'folder': 'docker',
        'template': 'docker-session.json', 'page': 'docker.md', 'asset_prefix': '',
        'stations': ('Architecture', 'Lifecycle', 'Images/cache', 'Dockerfiles', 'Networking',
                     'Storage', 'Compose', 'Registries', 'Security', 'Troubleshooting'),
        'lessons': ('architecture', 'lifecycle', 'images-and-cache', 'dockerfiles', 'networking',
                    'storage', 'compose', 'registries', 'security', 'troubleshooting'),
    },
    'github-actions': {
        'slug': 'github-actions', 'folder_id': 'github-actions',
        'short': 'GitHub + Actions', 'title': 'GitHub and GitHub Actions',
        'folder': 'github-actions',
        'template': 'github-actions-session.json', 'page': 'github-actions.md',
        'asset_prefix': 'github-actions-',
        'stations': ('Git/staging', 'Branches/recovery', 'PRs/review', 'Jobs/dependencies',
                     'Events/contexts', 'Matrix/design', 'Outputs/reuse', 'Artifacts/cache',
                     'Security', 'Diagnosis/delivery'),
        'lessons': ('git-and-staging', 'branches-and-recovery', 'pull-requests',
                    'jobs-and-dependencies', 'events-and-contexts', 'matrix-and-design',
                    'outputs-and-reuse', 'artifacts-and-cache', 'security', 'diagnosis-and-delivery'),
    },
    'terraform': {
        'slug': 'terraform', 'folder_id': 'terraform', 'short': 'Terraform',
        'title': 'Terraform foundations and installation', 'folder': 'terraform',
        'template': 'terraform-session.json', 'page': 'terraform.md', 'asset_prefix': 'terraform-',
        'stations': ('Installation', 'IaC/providers', 'HCL/expressions', 'Inputs/validation',
                     'Plans/apply', 'State/outputs', 'Resource addresses', 'Modules/reuse',
                     'Bootstrap/install', 'CI/troubleshooting'),
        'lessons': ('installation', 'iac-and-providers', 'hcl-and-expressions',
                    'inputs-and-validation', 'plans-and-apply', 'state-and-outputs',
                    'resource-addresses', 'modules-and-reuse', 'bootstrap-and-installation',
                    'ci-and-troubleshooting'),
    },
    '01': {
        'slug': 'kubernetes', 'folder_id': 'kubernetes',
        'short': 'Kubernetes', 'title': 'Kubernetes fundamentals', 'folder': 'kubernetes',
        'template': 'kubernetes-session.json', 'page': 'kubernetes.md', 'asset_prefix': 'kubernetes-',
        'stations': ('Architecture', 'Pods', 'Controllers', 'Services/DNS', 'Namespaces',
                     'Configuration', 'Storage', 'Health/resources', 'Security', 'Troubleshooting'),
        'lessons': ('architecture', 'pods', 'controllers', 'services', 'namespaces',
                    'configuration', 'storage', 'health-and-resources', 'security', 'troubleshooting'),
    },
}
# Stored keys are historical assessment identities, independent of folder position.
PROJECT_SELECTORS = {'linux': 'linux', 'docker': '00', 'github-actions': 'github-actions', 'terraform': 'terraform',
                     'kubernetes': '01', '00': '00', '01': '01'}
STATIONS = PROFILES['00']['stations']
STATES = ('not_run', 'observed', 'reproduced')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, expected, where):
    expected = tuple(expected)
    require(isinstance(value, dict), f'{where}: expected an object')
    require(set(value) == set(expected), f'{where}: expected keys {sorted(expected)}')


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'duplicate JSON key: {key}')
        result[key] = value
    return result


def validate_session(session):
    """Reject ambiguous scores, unknown topics, unsafe notes and incomplete snapshots."""
    keys(session, ('id', 'date', 'project', 'revision', 'stations', 'capstone', 'note'), 'session')
    require(isinstance(session['id'], str) and
            re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', session['id']), 'invalid session id')
    require(isinstance(session['project'], str) and session['project'] in PROFILES,
            'stored assessment key must be one of: ' + ', '.join(PROFILES))
    require(isinstance(session['date'], str) and
            re.fullmatch(r'\d{4}-\d{2}-\d{2}', session['date']), 'date must be YYYY-MM-DD')
    date.fromisoformat(session['date'])
    revision = session['revision']
    require(revision is None or (isinstance(revision, str) and
            re.fullmatch(r'[0-9a-f]{40}', revision)), 'revision must be null or a full commit SHA')
    note = session['note']
    require(isinstance(note, str) and len(note) <= 280 and
            all(ord(c) >= 32 for c in note), 'note must be plain single-line text, at most 280 characters')
    require(session['capstone'] in STATES, 'invalid capstone state')
    keys(session['stations'], (f'{n:02d}' for n in range(1, 11)), 'stations')
    for station_id, station in session['stations'].items():
        keys(station, ('scores', 'practice'), f'station {station_id}')
        scores = station['scores']
        require(isinstance(scores, list) and len(scores) == 5,
                f'station {station_id}: provide five question scores')
        require(all(s is None or (type(s) is int and 0 <= s <= 2) for s in scores),
                f'station {station_id}: scores must be null, 0, 1 or 2; booleans are invalid')
        require(station['practice'] in STATES, f'station {station_id}: invalid practice state')
    return session


def validate(data):
    keys(data, ('schema_version', 'learner', 'sessions'), 'record')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'unsupported schema_version')
    require(data['learner'] == 'iulucan', 'learner must be iulucan')
    require(isinstance(data['sessions'], list), 'sessions must be a list')
    seen = set()
    previous = {}
    for session in data['sessions']:
        validate_session(session)
        require(session['id'] not in seen, 'duplicate session id: ' + session['id'])
        require(session['date'] >= previous.get(session['project'], ''),
                'sessions must be ordered by date within each project; append newer snapshots last')
        seen.add(session['id'])
        previous[session['project']] = session['date']
    return data


def load(path=DATA):
    return validate(json.loads(Path(path).read_text(), object_pairs_hook=unique_object))


def project_sessions(data, project='00'):
    """Return only one project's snapshots in its recorded order."""
    key = PROJECT_SELECTORS.get(project, project)
    return [session for session in data['sessions'] if session['project'] == key]


def measure(session):
    """Score a complete snapshot; never silently carry answers over from older sessions."""
    scores = [score for station in session['stations'].values() for score in station['scores']]
    answered = [score for score in scores if score is not None]
    return {
        'points': sum(answered), 'answered': len(answered), 'questions': 50, 'maximum': 100,
        'reproduced': sum(s['practice'] == 'reproduced' for s in session['stations'].values()),
        'observed': sum(s['practice'] == 'observed' for s in session['stations'].values()),
        'capstone': session['capstone'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    args = parser.parse_args()
    try:
        data = load(args.data)
    except (ValueError, OSError) as error:
        parser.exit(1, f'Invalid learning record: {error}\n')
    print(f"PASS {len(data['sessions'])} personal learning snapshots for {data['learner']}")
    if data['sessions']:
        for project, profile in PROFILES.items():
            sessions = project_sessions(data, project)
            if sessions:
                print(profile['short'] + ': ' + json.dumps(measure(sessions[-1]), sort_keys=True))
    else:
        print('No assessment recorded. Empty is not a zero score or completed practice.')


if __name__ == '__main__':
    main()
