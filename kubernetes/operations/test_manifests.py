"""Check cross-resource contracts before running the operations lab."""

from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parent


class ManifestContractTest(unittest.TestCase):
    def setUp(self):
        self.deployment = yaml.safe_load((ROOT / "deployment.yaml").read_text())
        self.service = yaml.safe_load((ROOT / "service.yaml").read_text())
        self.pod = self.deployment["spec"]["template"]
        self.container = self.pod["spec"]["containers"][0]

    def test_selectors_match_pod_labels(self):
        for selector in (self.service["spec"]["selector"], self.deployment["spec"]["selector"]["matchLabels"]):
            for key, value in selector.items():
                self.assertEqual(self.pod["metadata"]["labels"][key], value)

    def test_service_and_probes_reference_a_real_container_port(self):
        ports = {port["name"]: port["containerPort"] for port in self.container["ports"]}
        self.assertEqual(ports[self.service["spec"]["ports"][0]["targetPort"]], 8080)
        for probe in ("startupProbe", "readinessProbe", "livenessProbe"):
            request = self.container[probe]["httpGet"]
            self.assertIn(request["port"], ports)
            self.assertEqual(request["path"], "/healthz")

    def test_namespace_is_selected_by_the_caller(self):
        self.assertNotIn("namespace", self.deployment["metadata"])
        self.assertNotIn("namespace", self.service["metadata"])
        self.assertEqual(self.service["spec"]["type"], "ClusterIP")
        self.assertNotIn("nodePort", self.service["spec"]["ports"][0])


if __name__ == "__main__":
    unittest.main()
