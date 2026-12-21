#!/usr/bin/env python3
"""Render deterministic, accessible personal progress charts and a GitHub dashboard."""
import argparse
from html import escape
from pathlib import Path

from learning_progress import DATA, PROFILES, ROOT, load, measure, project_sessions

OUTPUT = ROOT / 'docs/progress'
COLORS = {'bg': '#0b1220', 'panel': '#142136', 'text': '#eef5ff',
          'muted': '#a9bbd0', 'track': '#26364d', 'cyan': '#55dcd1',
          'violet': '#b5a4ff', 'gold': '#f2c66d'}
PRACTICE = {'not_run': 'Not run', 'observed': 'Observed', 'reproduced': 'Reproduced'}


def text(x, y, value, size=16, color='text', extra=''):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{COLORS[color]}" '
            f'{extra}>{escape(str(value))}</text>')


def svg(height, title, description, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
            f'height="{height}" viewBox="0 0 1100 {height}" role="img" '
            'aria-labelledby="title description">\n'
            f'<title id="title">{escape(title)}</title>\n'
            f'<desc id="description">{escape(description)}</desc>\n'
            '<g font-family="system-ui, -apple-system, Segoe UI, sans-serif">\n'
            f'<rect width="1100" height="{height}" rx="24" fill="{COLORS["bg"]}"/>\n'
            + '\n'.join(body) + '\n</g>\n</svg>\n')


def overview(data, project='00'):
    profile = PROFILES[project]
    sessions = project_sessions(data, project)
    latest = sessions[-1] if sessions else None
    result = measure(latest) if latest else None
    body = [text(36, 42, 'IULUCAN / PERSONAL LEARNING', 13, 'cyan', 'letter-spacing="2"'),
            text(36, 91, 'My Learning Progress', 36, extra='font-weight="700"'),
            text(36, 124, profile['title'] + ' · self-assessment + independent practice', 17, 'muted'),
            text(36, 158, 'Latest snapshot: ' + latest['date'] if latest else
                 'Ready for your first assessment. No scores have been entered.', 15, 'gold')]
    cards = (
        ('KNOWLEDGE POINTS', f"{result['points']} / 100" if result and result['answered'] else 'Not assessed',
         'Read together with question coverage', 'cyan'),
        ('QUESTION COVERAGE', f"{result['answered']} / 50" if result else '0 / 50',
         'Questions with an explicit 0, 1 or 2', 'violet'),
        ('INDEPENDENT PRACTICE', f"{result['reproduced']} / 10" if result else '0 / 10',
         'Mini challenges marked reproduced', 'gold'),
    )
    for i, (label, value, note, color) in enumerate(cards):
        x = 36 + i * 346
        body.extend([f'<rect x="{x}" y="186" width="336" height="153" rx="16" fill="{COLORS["panel"]}"/>',
                     text(x + 20, 216, label, 12, 'muted', 'letter-spacing="1"'),
                     text(x + 20, 267, value, 30, color, 'font-weight="700"'),
                     text(x + 20, 312, note, 13, 'muted')])
    capstone = PRACTICE[latest['capstone']] if latest else 'Not run'
    body.extend([text(36, 378, f'{len(sessions)} recorded snapshots  ·  Capstone: {capstone}', 15),
                 text(36, 408, 'Personal results only. Repository commits and successful CI do not award learning points.', 14, 'muted')])
    return svg(438, 'My Learning Progress — ' + profile['short'] + ' overview',
               'No assessment recorded.' if not latest else
               f"Latest snapshot {latest['date']}: {result['points']} points, {result['answered']} of 50 questions assessed, "
               f"{result['reproduced']} of 10 mini challenges independently reproduced. Capstone {capstone}.", body)


def topics(data, project='00'):
    profile = PROFILES[project]
    sessions = project_sessions(data, project)
    latest = sessions[-1] if sessions else None
    body = [text(36, 47, 'Your ' + profile['short'] + ' topic map', 27, extra='font-weight="700"'),
            text(36, 78, 'Each bar is out of 10 points. A dash means not assessed; coverage is shown separately.', 15, 'muted'),
            text(36, 117, 'STATION', 12, 'muted'), text(336, 117, 'KNOWLEDGE', 12, 'muted'),
            text(775, 117, 'ASSESSED', 12, 'muted'), text(906, 117, 'PRACTICE', 12, 'muted')]
    descriptions = []
    for i, title in enumerate(profile['stations'], 1):
        station = latest['stations'][f'{i:02d}'] if latest else {'scores': [None] * 5, 'practice': 'not_run'}
        answered = [score for score in station['scores'] if score is not None]
        points = sum(answered)
        y = 153 + (i - 1) * 48
        color = 'cyan' if i % 2 else 'violet'
        body.extend([text(36, y + 8, f'{i:02d}  {title}', 16),
                     f'<rect x="336" y="{y - 8}" width="330" height="14" rx="7" fill="{COLORS["track"]}"/>'])
        if points:
            body.append(f'<rect x="336" y="{y - 8}" width="{points * 33}" height="14" rx="7" fill="{COLORS[color]}"/>')
        score_label = f'{points} / 10' if answered else '— / 10'
        body.extend([text(691, y + 8, score_label, 15, color if answered else 'muted'),
                     text(795, y + 8, f'{len(answered)} / 5', 15, 'muted'),
                     text(906, y + 8, PRACTICE[station['practice']], 14,
                          'gold' if station['practice'] == 'reproduced' else 'muted')])
        descriptions.append(f"{title}: {score_label}, {len(answered)} assessed, {PRACTICE[station['practice']]}")
    body.append(text(36, 657, 'Not run → Observed with guidance → Reproduced independently', 14, 'muted'))
    return svg(684, profile['short'] + ' station scores and practice states', '; '.join(descriptions), body)


def history(data, project='00'):
    profile = PROFILES[project]
    sessions = project_sessions(data, project)[-12:]
    body = [text(36, 47, 'Progress through practice', 27, extra='font-weight="700"'),
            text(36, 78, 'Latest 12 snapshots · fixed 100-point scale · compare question coverage before interpreting a rise', 14, 'muted')]
    for value in (0, 25, 50, 75, 100):
        y = 286 - value * 1.65
        body.extend([text(32, y + 5, value, 12, 'muted'),
                     f'<path d="M76 {y} H1050" stroke="{COLORS["track"]}" fill="none"/>'])
    points = []
    for i, session in enumerate(sessions):
        result = measure(session)
        x = 110 + i * 900 / max(len(sessions) - 1, 1) if len(sessions) > 1 else 550
        body.append(text(round(x, 1), 312, session['date'][5:], 11, 'muted', 'text-anchor="middle"'))
        body.append(text(round(x, 1), 332, f"{result['answered']}/50", 11, 'muted', 'text-anchor="middle"'))
        if result['answered']:
            y = 286 - result['points'] * 1.65
            points.append((x, y, result['points']))
        else:
            points.append(None)
    for before, after in zip(points, points[1:]):
        if before and after:
            body.append(f'<path d="M{before[0]:.1f} {before[1]:.1f} L{after[0]:.1f} {after[1]:.1f}" '
                        f'stroke="{COLORS["cyan"]}" stroke-width="3" fill="none"/>')
    for point in points:
        if point:
            x, y, score = point
            body.extend([f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{COLORS["cyan"]}"/>',
                         text(round(x, 1), round(y - 12, 1), score, 12, 'text', 'text-anchor="middle"')])
    if not any(points):
        body.extend([text(550, 194, 'Your first assessment starts the story.', 21, 'text', 'text-anchor="middle"'),
                     text(550, 225, 'Unassessed snapshots do not become zero-score data points.', 14, 'muted', 'text-anchor="middle"')])
    body.append(text(36, 372, 'Lower labels show assessed questions / 50. Same-day sessions remain separate points.', 13, 'muted'))
    return svg(398, profile['short'] + ' learning history',
               'Last twelve personal snapshots. Unassessed sessions are gaps; the Markdown table provides exact values.', body)


def project_dashboard(data, project='00'):
    profile = PROFILES[project]
    prefix = profile['asset_prefix']
    sessions = project_sessions(data, project)
    latest = sessions[-1] if sessions else None
    result = measure(latest) if latest else None
    lines = ['# ' + profile['short'] + ' · My Learning Progress', '',
             '[All learning progress](README.md) · '
             f"[Start practicing](../../{profile['folder']}/exercises/README.md) · "
             '[Record a session](automation.md) · [Scoring guide](recording.md) · [Source data](sessions.json) · '
             '[All projects](../../PROJECT_INDEX.md)', '',
             f'![Personal learning overview; exact values follow in the tables](assets/{prefix}overview.svg)', '',
             '> **Personal learning, measured honestly.** These are self-assessments supplied by iulucan. '
             'Authored lessons, GitHub contributions and successful CI runs do not award points.', '',
             '## At a glance', '']
    if result:
        points = f"{result['points']}/100" if result['answered'] else 'Not assessed'
        lines += [f"Latest snapshot: **{latest['date']} · {latest['id']}**. "
                  'This replaces older assessments in the topic view; history remains available.', '',
                  '| Knowledge points | Question coverage | Independent mini challenges | Capstone |',
                  '| --- | --- | --- | --- |',
                  f"| {points} | {result['answered']}/50 | {result['reproduced']}/10 | {PRACTICE[result['capstone']]} |", '']
    else:
        lines += ['**No personal assessment recorded yet.** The charts intentionally start empty. '
                  'This means “not measured”, not “failed” or “completed”.', '']
    lines += ['## ' + profile['short'] + ' · topic map', '',
              f"![Ten {profile['short']} stations, with separate knowledge and hands-on columns](assets/{prefix}topics.svg)", '',
              '| Station | Points | Questions assessed | Mini challenge |', '| --- | --- | --- | --- |']
    for i, (name, slug) in enumerate(zip(profile['stations'], profile['lessons']), 1):
        station = latest['stations'][f'{i:02d}'] if latest else {'scores': [None] * 5, 'practice': 'not_run'}
        answered = [s for s in station['scores'] if s is not None]
        score = f'{sum(answered)}/10' if answered else 'Not assessed'
        lines.append(f"| [{i:02d} · {name}](../../{profile['folder']}/exercises/{i:02d}-{slug}.md) | "
                     f"{score} | {len(answered)}/5 | {PRACTICE[station['practice']]} |")
    lines += ['', '**Read both columns:** 6/10 points with 3/5 questions assessed means two questions '
              'remain unmeasured. It is not a 60% score on a completed station. '
              'Practice states are independent of question scores.', '',
              '## Your practice history', '',
              f'![Learning points over the latest twelve snapshots; coverage is printed under each date](assets/{prefix}history.svg)', '',
              '| Date | Session | Points / 100 | Questions / 50 | Reproduced / 10 |',
              '| --- | --- | --- | --- | --- |']
    for session in sessions[-12:]:
        score = measure(session)
        points = str(score['points']) if score['answered'] else 'Not assessed'
        lines.append(f"| {session['date']} | {session['id']} | {points} | {score['answered']} | {score['reproduced']} |")
    if not sessions:
        lines.append('| — | No sessions yet | — | — | — |')
    lines += ['', 'The chart and table show the last 12 snapshots; the JSON retains the full history. '
              'A drop can reflect harder reassessment or different coverage. Unassessed sessions form '
              'gaps, not zero-score points. Notes remain in the source record.', '',
              '## Make your first entry', '',
              '1. Answer a station’s questions before opening its explanations.',
              '2. Record each score as `null` (unassessed), `0`, `1` or `2`; mark actual command practice separately.',
              '3. Use the [draft and recording helper](automation.md) to save a snapshot and refresh the dashboard together. '
              'For direct JSON edits, validate and regenerate:', '',
              '```bash', 'python3 scripts/learning_progress.py',
              'python3 scripts/render_learning_progress.py --write',
              'python3 scripts/render_learning_progress.py --check', '```', '',
              'Review the changed record and charts in a focused PR. '
              '[GitHub Actions](automation.md#what-github-actions-does) checks freshness and supplies downloadable previews; '
              'it does not commit or award scores. The learning hub lists the available scored workbooks; '
              'other projects have no exercise-based personal score yet. '
              'GitHub activity is separate and is not aggregated into this learning score.', '',
              '---', '', 'Generated from [sessions.json](sessions.json) by '
              '[render_learning_progress.py](../../scripts/render_learning_progress.py). '
              'SVG charts contain no scripts, external fonts or external services.', '']
    return '\n'.join(lines)


def dashboard(data):
    lines = ['# My Learning Progress', '',
             '[Record a session](automation.md) · [Scoring guide](recording.md) · '
             '[Source data](sessions.json) · [All projects](../../PROJECT_INDEX.md)', '',
             '**Independent learning paths, separate evidence.** Pick a project to see its station bars, '
             'question coverage and practice history. Scores are self-assessments supplied by iulucan; '
             'authored lessons, CI and GitHub contributions do not award points.', '',
             '## Choose your learning path', '',
             '| Project | Knowledge points | Question coverage | Independent mini challenges | Capstone | Latest session |',
             '| --- | --- | --- | --- | --- | --- |']
    for project, profile in PROFILES.items():
        sessions = project_sessions(data, project)
        if sessions:
            latest = sessions[-1]
            result = measure(latest)
            points = f"{result['points']}/100" if result['answered'] else 'Not assessed'
            values = f"{points} | {result['answered']}/50 | {result['reproduced']}/10 | {PRACTICE[result['capstone']]} | {latest['date']}"
        else:
            values = 'Not assessed | 0/50 | 0/10 | Not run | —'
        lines.append(f"| [{profile['folder_id']} · {profile['title']}]({profile['page']}) | {values} |")
    if not data['sessions']:
        lines += ['', '**No personal assessment recorded yet.** Empty means unmeasured, not failed or completed.']
    lines += ['', 'Each project has its own latest snapshot and last-twelve-session history. '
              'An assessment never replaces another topic’s scores or copies them implicitly. '
              'There is no combined mastery percentage across topics.', '']
    for profile in PROFILES.values():
        lines += ['## ' + profile['short'], '',
                  f"[Open {profile['short']} topic scores and history]({profile['page']}) · "
                  f"[Practice workbook](../../{profile['folder']}/exercises/README.md)", '',
                  f"![{profile['short']} personal assessment overview](assets/{profile['asset_prefix']}overview.svg)", '']
    lines += ['## Record actual progress', '',
              'Use the [draft → edit → record guide](automation.md). Select `linux`, `docker`, '
              '`github-actions`, `terraform` or `kubernetes`. The recording command validates the snapshot and refreshes '
              'all project pages and charts together. Docker remains the default. Legacy numeric selectors keep their original assessment topics.', '',
              'Read points together with assessed-question coverage. Track hands-on work as '
              '**not run → observed → reproduced independently**. The projects listed above have '
              'scored workbooks today; other project scores remain unmeasured.', '',
              'Generated from [sessions.json](sessions.json) by '
              '[render_learning_progress.py](../../scripts/render_learning_progress.py). '
              'GitHub Actions checks freshness and supplies previews; it does not write commits or grade learners.', '']
    return '\n'.join(lines)


def generated(data):
    files = {'README.md': dashboard(data)}
    for project, profile in PROFILES.items():
        prefix = profile['asset_prefix']
        files[profile['page']] = project_dashboard(data, project)
        files[f'assets/{prefix}overview.svg'] = overview(data, project)
        files[f'assets/{prefix}topics.svg'] = topics(data, project)
        files[f'assets/{prefix}history.svg'] = history(data, project)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        rendered = generated(load(args.data))
        stale = []
        for name, content in rendered.items():
            path = args.output / name
            if args.write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            elif not path.is_file() or path.read_text() != content:
                stale.append(name)
        if stale:
            parser.exit(1, 'Stale learning dashboard: ' + ', '.join(stale) +
                        '; run python3 scripts/render_learning_progress.py --write\n')
    except (ValueError, OSError) as error:
        parser.exit(1, f'Cannot render learning progress: {error}\n')
    print('PASS personal progress dashboard ' + ('generated' if args.write else 'is current'))


if __name__ == '__main__':
    main()
