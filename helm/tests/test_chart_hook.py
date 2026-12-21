"""Check that helm test requests the Service's configured port."""

from pathlib import Path
import subprocess
import unittest

import yaml


CHART = Path(__file__).resolve().parents[1] / "hello-chart"


class ChartHookTest(unittest.TestCase):
    def test_http_hook_uses_service_port(self):
        output = subprocess.check_output(
            ["helm", "template", "hook-test", str(CHART),
             "--set", "service.port=8080", "--show-only", "templates/tests/test-connection.yaml"],
            text=True,
        )
        pod = yaml.safe_load(output)
        self.assertEqual(pod["metadata"]["annotations"]["helm.sh/hook"], "test")
        self.assertEqual(pod["spec"]["restartPolicy"], "Never")
        self.assertEqual(pod["spec"]["containers"][0]["args"][-1],
                         "http://hook-test-hello-chart:8080/")


if __name__ == "__main__":
    unittest.main()
