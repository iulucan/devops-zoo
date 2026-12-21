#!/usr/bin/env python3
"""Prepare a private assessment draft or record a filled session and refresh charts."""
import argparse
import copy
import json
from pathlib import Path
import sys

from learning_progress import DATA, PROFILES, PROJECT_SELECTORS, ROOT, load, project_sessions, unique_object, validate, validate_session
from render_learning_progress import OUTPUT, generated


def prepare(data, session_id, session_date, copy_latest=False, project='00'):
    project = PROJECT_SELECTORS.get(project)
    if project is None:
        raise ValueError('select linux, docker, github-actions, terraform or kubernetes (legacy 00/01 accepted)')
    sessions = project_sessions(data, project)
    if copy_latest:
        if not sessions:
            raise ValueError('no previous session to copy; omit --copy-latest for a blank draft')
        session = copy.deepcopy(sessions[-1])
    else:
        session = json.loads((ROOT / 'docs/progress/templates' / PROFILES[project]['template']).read_text())
    session.update(id=session_id, date=session_date, revision=None, note='')
    validate_session(session)
    validate({**data, 'sessions': data['sessions'] + [session]})
    return session


def append(data, session):
    return validate({**data, 'sessions': data['sessions'] + [session]})


def write_atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    try:
        temporary.write_text(content)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    commands = parser.add_subparsers(dest='command', required=True)
    draft = commands.add_parser('prepare', help='create a fresh ignored draft; does not publish progress')
    draft.add_argument('--id', required=True)
    draft.add_argument('--project', choices=PROJECT_SELECTORS, default='docker',
                       help='linux, docker (default), github-actions, terraform or kubernetes; legacy 00/01 accepted')
    draft.add_argument('--date', required=True, help='actual session date in YYYY-MM-DD format')
    draft.add_argument('--copy-latest', action='store_true', help='explicitly carry over the latest assessment')
    draft.add_argument('--draft-dir', type=Path, default=ROOT / '.lab-output/learning-progress')
    save = commands.add_parser('record', help='append a filled draft and regenerate the dashboard')
    save.add_argument('session_file', type=Path)
    args = parser.parse_args()
    try:
        data = load(args.data)
        if args.command == 'prepare':
            if args.project in ('00', '01'):
                profile = PROFILES[args.project]
                print(f"Legacy assessment selector {args.project} means {profile['short']}; "
                      f"its current folder is {profile['folder']}. Prefer --project {profile['slug']}.",
                      file=sys.stderr)
            session = prepare(data, args.id, args.date, args.copy_latest, args.project)
            path = args.draft_dir / (session['id'] + '.json')
            path.parent.mkdir(parents=True, exist_ok=True)
            # An existing draft may contain unsaved personal observations.
            with path.open('x') as stream:
                stream.write(json.dumps(session, indent=2) + '\n')
            print(f'Draft: {path}')
            print('Edit the draft with your actual scores and practice states; nothing has been recorded yet.')
        else:
            session = json.loads(args.session_file.read_text(), object_pairs_hook=unique_object)
            updated = append(data, session)
            # Validate and render everything before changing any published file.
            rendered = generated(updated)
            for name, content in rendered.items():
                write_atomic(args.output / name, content)
            write_atomic(args.data, json.dumps(updated, indent=2) + '\n')
            print(f"Recorded {session['id']}; project dashboards and all charts refreshed.")
            print('Review git diff, then commit the record and generated files together in your PR.')
    except (ValueError, OSError) as error:
        parser.exit(1, f'Cannot record learning session: {error}\n')


if __name__ == '__main__':
    main()
