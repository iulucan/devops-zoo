"""Check chart accessibility, honest empty/partial states and reproducible generation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning_progress import ROOT, validate
from render_learning_progress import generated
from test_learning_progress import record, snapshot

SVG = '{http://www.w3.org/2000/svg}'


class DashboardTests(unittest.TestCase):
    def test_empty_dashboard_has_no_fake_history_or_zero_grade(self):
        files = generated(record())
        self.assertIn('No personal assessment recorded yet', files['docker.md'])
        self.assertIn('Not assessed', files['assets/overview.svg'])
        self.assertNotIn('<circle', files['assets/history.svg'])

    def test_partial_scores_show_coverage_and_independent_practice(self):
        session = snapshot()
        session['stations']['01']['scores'] = [2, 1, 0, None, None]
        session['stations']['01']['practice'] = 'observed'
        files = generated(validate(record(session)))
        self.assertIn('| 3/100 | 3/50 | 0/10 | Not run |', files['docker.md'])
        self.assertIn('| 3/10 | 3/5 | Observed |', files['docker.md'])

    def test_fully_assessed_zero_is_a_real_history_point(self):
        session = snapshot()
        for station in session['stations'].values():
            station['scores'] = [0] * 5
        files = generated(validate(record(session)))
        self.assertIn('| 0/100 | 50/50 | 0/10 |', files['docker.md'])
        self.assertEqual(files['assets/history.svg'].count('<circle'), 1)

    def test_history_limit_preserves_latest_twelve_and_leaves_gaps(self):
        sessions = []
        for n in range(14):
            session = snapshot()
            session['id'] = f'session-{n:02d}'
            if n != 7:
                session['stations']['01']['scores'] = [2] * 5
            sessions.append(session)
        files = generated(validate(record(*sessions)))
        self.assertNotIn('| session-00 |', files['docker.md'])
        self.assertIn('| session-13 |', files['docker.md'])
        history = ET.fromstring(files['assets/history.svg'])
        self.assertEqual(len(history.findall(f'.//{SVG}circle')), 11)
        self.assertIn('14 recorded snapshots', files['assets/overview.svg'])

    def test_svg_is_accessible_self_contained_and_deterministic(self):
        data = record(snapshot())
        files = generated(validate(data))
        self.assertEqual(files, generated(data))
        for name, content in files.items():
            if not name.endswith('.svg'):
                continue
            with self.subTest(name=name):
                root = ET.fromstring(content)
                self.assertEqual(root.get('role'), 'img')
                self.assertEqual(root.get('aria-labelledby'), 'title description')
                self.assertTrue(root.find(f'{SVG}title').text)
                self.assertTrue(root.find(f'{SVG}desc').text)
                forbidden = {'script', 'foreignObject', 'image', 'a'}
                self.assertFalse(any(element.tag.split('}')[-1] in forbidden for element in root.iter()))
                self.assertFalse(any(key.endswith('href') or key.lower().startswith('on')
                                     for element in root.iter() for key in element.attrib))

    def test_free_text_notes_do_not_become_markup(self):
        session = snapshot()
        session['note'] = '<script>alert("note")</script> & [link](https://example.test)'
        files = generated(validate(record(session)))
        self.assertFalse(any('<script>' in content or 'example.test' in content for content in files.values()))

    def test_write_then_check_detects_changed_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            data = path / 'sessions.json'
            data.write_text(json.dumps(record()))
            command = [sys.executable, str(ROOT / 'scripts/render_learning_progress.py'),
                       '--data', str(data), '--output', str(path / 'charts')]
            write = subprocess.run(command + ['--write'], capture_output=True, text=True)
            self.assertEqual(write.returncode, 0, write.stderr)
            check = subprocess.run(command + ['--check'], capture_output=True, text=True)
            self.assertEqual(check.returncode, 0, check.stderr)
            data.write_text(json.dumps(record(snapshot())))
            stale = subprocess.run(command + ['--check'], capture_output=True, text=True)
            self.assertEqual(stale.returncode, 1)
            self.assertIn('Stale learning dashboard', stale.stderr)


if __name__ == '__main__':
    unittest.main()
