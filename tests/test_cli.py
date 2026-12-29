import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def run(*args):
    return subprocess.run([sys.executable, "-m", "cost_guardrails", *args],
                          cwd=ROOT, capture_output=True, text=True)


class TestCli(unittest.TestCase):
    def test_csv_sample(self):
        result = run("sample-data/resources.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("idle-instance", result.stdout)
        self.assertIn("estimated savings", result.stdout)

    def test_json_format(self):
        result = run("sample-data/resources.json", "--format", "json")
        payload = json.loads(result.stdout)
        self.assertGreater(payload["estimated_monthly_savings"], 0)

    def test_fail_over_gate(self):
        result = run("sample-data/resources.csv", "--fail-over", "10")
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
