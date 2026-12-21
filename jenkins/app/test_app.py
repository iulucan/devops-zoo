import os
import unittest

from app import build_metadata, normalize_environment


class MetadataTests(unittest.TestCase):
    def test_normalizes_whitespace_and_case(self):
        self.assertEqual(normalize_environment(" Staging "), "staging")

    def test_rejects_unknown_environment(self):
        with self.assertRaisesRegex(ValueError, "environment must be"):
            normalize_environment("unknown")

    def test_metadata_contract(self):
        # Controlled learning fault: the application's behavior is unchanged.
        service = "intentionally-wrong" if os.environ.get("INJECT_FAILURE") == "true" else "jenkins-demo"
        self.assertEqual(build_metadata("dev"), {"environment": "dev", "service": service, "schema_version": 1})
