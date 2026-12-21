"""Verify values precedence and the Kubernetes resources produced by each profile."""

from pathlib import Path
import subprocess
import unittest

import yaml


PROJECT = Path(__file__).resolve().parents[1]
CHART = PROJECT / "hello-chart"


def render(*profiles, extra=()):
    arguments = []
    for profile in profiles:
        arguments += ["-f", str(PROJECT / "environments" / f"{profile}.yaml")]
    arguments += list(extra)
    subprocess.run(
        ["helm", "lint", str(CHART), "--strict", *arguments],
        check=True, capture_output=True, text=True,
    )
    output = subprocess.check_output(
        ["helm", "template", "profile-test", str(CHART), *arguments], text=True
    )
    return {item["kind"]: item for item in yaml.safe_load_all(output) if item}


class EnvironmentValuesTest(unittest.TestCase):
    def test_environment_resources(self):
        expected = {
            "dev": (1, 8080, "50m", "64Mi", "250m", "128Mi"),
            "staging": (2, 80, "100m", "64Mi", "500m", "128Mi"),
            "prod": (3, 80, "200m", "128Mi", "1", "256Mi"),
        }
        for profile, (replicas, port, cpu, memory, cpu_limit, memory_limit) in expected.items():
            with self.subTest(profile=profile):
                resources = render(profile)
                deployment = resources["Deployment"]
                service = resources["Service"]
                container = deployment["spec"]["template"]["spec"]["containers"][0]
                self.assertEqual(deployment["spec"]["replicas"], replicas)
                self.assertEqual(container["image"], "nginxdemos/hello:0.4")
                self.assertEqual(container["resources"], {
                    "requests": {"cpu": cpu, "memory": memory},
                    "limits": {"cpu": cpu_limit, "memory": memory_limit},
                })
                self.assertEqual(container["ports"][0]["containerPort"], 80)
                self.assertEqual(service["spec"]["ports"][0]["port"], port)
                self.assertEqual(service["spec"]["ports"][0]["targetPort"], "http")
                for probe in ("readinessProbe", "livenessProbe"):
                    self.assertEqual(container[probe]["httpGet"]["port"], "http")
                labels = deployment["spec"]["template"]["metadata"]["labels"]
                for key, value in service["spec"]["selector"].items():
                    self.assertEqual(labels[key], value)

    def test_last_file_wins(self):
        for first, last, expected in (("dev", "prod", 3), ("prod", "dev", 1)):
            with self.subTest(last=last):
                self.assertEqual(render(first, last)["Deployment"]["spec"]["replicas"], expected)

    def test_command_line_override_wins(self):
        resources = render("prod", extra=("--set", "replicaCount=4"))
        self.assertEqual(resources["Deployment"]["spec"]["replicas"], 4)

    def test_invalid_replica_count(self):
        for value in ("-1", "1.5", "true", "null"):
            with self.subTest(value=value):
                result = subprocess.run(
                    ["helm", "template", "profile-test", str(CHART),
                     "--set", f"replicaCount={value}"],
                    capture_output=True, text=True, check=False,
                )
                # Null removes the default value, so require replicaCount too.
                self.assertNotEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
