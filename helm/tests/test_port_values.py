"""Exercise port schema validation through Helm without a Kubernetes cluster."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest


CHART = Path(__file__).resolve().parents[1] / "hello-chart"


class PortValuesTest(unittest.TestCase):
    def check_values(self, values, valid):
        with tempfile.TemporaryDirectory() as directory:
            values_file = Path(directory) / "values.json"
            values_file.write_text(json.dumps(values), encoding="utf-8")
            for command in (
                ["helm", "lint", str(CHART), "--strict"],
                ["helm", "template", "port-test", str(CHART)],
            ):
                with self.subTest(command=command[1], values=values):
                    result = subprocess.run(
                        command + ["-f", str(values_file)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    output = result.stdout + result.stderr
                    if valid:
                        self.assertEqual(result.returncode, 0, output)
                    else:
                        self.assertNotEqual(result.returncode, 0, output)
                        if command[1] == "lint":
                            self.assertIn("[ERROR] values.yaml:", output)
                        else:
                            self.assertIn("schema", output.lower())

    def test_defaults_and_independent_ports(self):
        for values in ({}, {"containerPort": 9090, "service": {"port": 8080}}):
            self.check_values(values, valid=True)

    def test_port_boundaries(self):
        for value in (1, 65535):
            self.check_values(
                {"containerPort": value, "service": {"port": value}}, valid=True
            )

    def test_invalid_ports(self):
        for value in (0, -1, 65536, "8080", 80.5, True, None):
            self.check_values({"containerPort": value}, valid=False)
            self.check_values({"service": {"port": value}}, valid=False)

    def test_invalid_service_object(self):
        for value in (None, "http", []):
            self.check_values({"service": value}, valid=False)


if __name__ == "__main__":
    unittest.main()
