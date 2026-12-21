"""Test conditional resources, Secret references, and configuration rollouts."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml


CHART = Path(__file__).resolve().parents[1] / "hello-chart"


def render(values):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "values.json"
        path.write_text(json.dumps(values), encoding="utf-8")
        result = subprocess.run(
            ["helm", "template", "config-test", str(CHART), "-f", str(path)],
            capture_output=True, text=True, check=False,
        )
        return result


def documents(values):
    result = render(values)
    if result.returncode:
        raise AssertionError(result.stderr)
    return {item["kind"]: item for item in yaml.safe_load_all(result.stdout) if item}


def pod_template(resources):
    return resources["Deployment"]["spec"]["template"]


class ConfigurationTest(unittest.TestCase):
    def test_defaults_have_no_config_or_references(self):
        result = documents({})
        self.assertNotIn("ConfigMap", result)
        self.assertNotIn("Secret", result)
        self.assertNotIn("envFrom", pod_template(result)["spec"]["containers"][0])

    def test_configmap_data_and_reference(self):
        config = {"LAB_STAGE": "dev", "BOOL_TEXT": "true", "NUMBER_TEXT": "123"}
        result = documents({"config": config})
        self.assertEqual(result["ConfigMap"]["data"], config)
        references = pod_template(result)["spec"]["containers"][0]["envFrom"]
        self.assertEqual(references, [{"configMapRef": {"name": result["ConfigMap"]["metadata"]["name"]}}])

    def test_secret_reference_without_managed_secret(self):
        result = documents({"existingSecret": "lab-secret"})
        self.assertNotIn("ConfigMap", result)
        self.assertNotIn("Secret", result)
        self.assertEqual(pod_template(result)["spec"]["containers"][0]["envFrom"],
                         [{"secretRef": {"name": "lab-secret"}}])

    def test_both_sources_are_present(self):
        result = documents({"config": {"LAB_STAGE": "dev"}, "existingSecret": "lab-secret"})
        references = pod_template(result)["spec"]["containers"][0]["envFrom"]
        self.assertIn("configMapRef", references[0])
        self.assertEqual(references[1], {"secretRef": {"name": "lab-secret"}})
        self.assertNotIn("Secret", result)

    def test_checksum_changes_with_config_and_preserves_annotations(self):
        values = {"config": {"LAB_STAGE": "dev"},
                  "podAnnotations": {"example.com/note": "keep", "checksum/config": "stale"}}
        first = pod_template(documents(values))["metadata"]["annotations"]
        values["config"]["LAB_STAGE"] = "staging"
        second = pod_template(documents(values))["metadata"]["annotations"]
        self.assertEqual(first["example.com/note"], "keep")
        self.assertRegex(first["checksum/config"], r"^[a-f0-9]{64}$")
        self.assertNotEqual(first["checksum/config"], second["checksum/config"])

    def test_invalid_config_is_rejected(self):
        for config in ({"LAB_STAGE": True}, {"LAB_STAGE": 123}, {"bad-key": "value"}, []):
            with self.subTest(config=config):
                result = render({"config": config})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("schema", result.stderr.lower())

    def test_invalid_secret_name_is_rejected(self):
        for name in (True, "UPPERCASE", "bad/name", "a" * 254):
            with self.subTest(name=name):
                result = render({"existingSecret": name})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("schema", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
