"""Regression cases for truthful personal assessment records."""
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning_progress import ROOT, load, measure, unique_object, validate, validate_session


def snapshot():
    return json.loads((ROOT / 'docs/progress/templates/docker-session.json').read_text())


def record(*sessions):
    return {'schema_version': 1, 'learner': 'iulucan', 'sessions': list(sessions)}


class RecordTests(unittest.TestCase):
    def test_empty_record_does_not_invent_a_session(self):
        self.assertEqual(validate(record())['sessions'], [])

    def test_null_and_zero_have_different_coverage(self):
        session = snapshot()
        self.assertEqual(measure(session)['answered'], 0)
        session['stations']['01']['scores'] = [0, 1, 2, None, None]
        result = measure(validate_session(session))
        self.assertEqual((result['points'], result['answered'], result['maximum']), (3, 3, 100))

    def test_theory_does_not_mark_practice_complete(self):
        session = snapshot()
        for station in session['stations'].values():
            station['scores'] = [2] * 5
        result = measure(validate_session(session))
        self.assertEqual((result['points'], result['answered'], result['reproduced']), (100, 50, 0))
        self.assertEqual(result['capstone'], 'not_run')

    def test_latest_snapshot_does_not_inherit_old_answers(self):
        first = snapshot()
        first['stations']['01']['scores'] = [2] * 5
        second = snapshot()
        second['id'] = 'second'
        data = validate(record(first, second))
        self.assertEqual(measure(data['sessions'][-1])['answered'], 0)

    def test_invalid_scores_are_rejected(self):
        for score in (True, False, -1, 3, 1.0, '2', [], {}):
            with self.subTest(score=score):
                session = snapshot()
                session['stations']['01']['scores'][0] = score
                with self.assertRaises(ValueError):
                    validate_session(session)

    def test_snapshot_contract_rejects_malformed_fields(self):
        changes = (
            ('date', '2026-02-30'), ('date', '20261107'), ('id', '../oops'),
            ('project', '99'), ('revision', 'main'), ('note', 'line\nbreak'),
            ('note', 'x' * 281), ('capstone', 'done'), ('stations', {}),
        )
        for field, value in changes:
            with self.subTest(field=field, value=value):
                session = snapshot()
                session[field] = value
                with self.assertRaises(ValueError):
                    validate_session(session)

    def test_question_counts_and_practice_states_are_strict(self):
        for value in ({'scores': [None], 'practice': 'not_run'},
                      {'scores': [None] * 5, 'practice': 'done'},
                      {'scores': [None] * 5, 'practice': 'not_run', 'extra': 1}):
            session = snapshot()
            session['stations']['01'] = value
            with self.assertRaises(ValueError):
                validate_session(session)

    def test_duplicate_ids_and_reversed_dates_are_rejected(self):
        first = snapshot()
        with self.assertRaises(ValueError):
            validate(record(first, copy.deepcopy(first)))
        second = snapshot()
        second.update(id='earlier', date='2026-11-06')
        with self.assertRaises(ValueError):
            validate(record(first, second))

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            json.loads('{"learner":"iulucan","learner":"another"}', object_pairs_hook=unique_object)

    def test_repository_record_is_valid(self):
        self.assertEqual(load()['learner'], 'iulucan')


if __name__ == '__main__':
    unittest.main()
