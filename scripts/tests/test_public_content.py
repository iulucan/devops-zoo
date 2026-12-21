"""Guard the sourced-address policy without publishing private example literals."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_public_content import inspect


class PublicContentTests(unittest.TestCase):
    def test_unapproved_private_address_is_detected_without_echoing_its_value(self):
        value = '.'.join(str(n) for n in (10, 22, 33, 44))
        self.assertEqual(inspect('host=' + value, {}), [('unapproved-address', 1)])

    def test_approved_loopback_and_symbolic_hostname_are_accepted(self):
        self.assertEqual(inspect('http://127.0.0.1:8080/ training-node.example.invalid',
                                 {'127.0.0.1': 'official source'}), [])

    def test_restricted_term_is_reported_as_a_category(self):
        self.assertEqual(inspect('A RestrictedEmployer example', {}, ['restrictedemployer']),
                         [('restricted-term', 0)])

    def test_token_shaped_input_is_reported_without_the_token(self):
        token = 'gh' + 'p_' + 'X' * 30
        self.assertEqual(inspect(token, {}), [('credential-marker', 1)])


if __name__ == '__main__':
    unittest.main()
