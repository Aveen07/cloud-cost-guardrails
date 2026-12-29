import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cost_guardrails.rules import evaluate, evaluate_all

TAGGED = {"owner": "api", "env": "prod"}


def inst(cpu, cost=200.0, tags=TAGGED):
    return {"id": "i-1", "type": "instance", "monthly_cost": cost,
            "cpu_p95": cpu, "tags": tags}


class TestRules(unittest.TestCase):
    def test_idle_saves_full_cost(self):
        findings = evaluate(inst(2.0))
        self.assertEqual(findings[0].rule, "idle-instance")
        self.assertEqual(findings[0].monthly_savings, 200.0)

    def test_oversized_saves_half(self):
        findings = evaluate(inst(12.0))
        self.assertEqual(findings[0].rule, "oversized-instance")
        self.assertEqual(findings[0].monthly_savings, 100.0)

    def test_busy_instance_clean(self):
        self.assertEqual(evaluate(inst(70.0)), [])

    def test_threshold_boundary_not_idle(self):
        rules = [f.rule for f in evaluate(inst(5.0))]
        self.assertNotIn("idle-instance", rules)

    def test_unattached_volume(self):
        findings = evaluate({"id": "v1", "type": "volume", "monthly_cost": 40,
                             "attached": "false", "tags": TAGGED})
        self.assertEqual(findings[0].rule, "unattached-volume")
        self.assertEqual(findings[0].monthly_savings, 40.0)

    def test_attached_volume_clean(self):
        self.assertEqual(evaluate({"id": "v1", "type": "volume", "monthly_cost": 40,
                                   "attached": True, "tags": TAGGED}), [])

    def test_untagged_flagged_no_savings(self):
        findings = evaluate(inst(70.0, tags={}))
        self.assertEqual(findings[0].rule, "untagged-resource")
        self.assertEqual(findings[0].monthly_savings, 0.0)

    def test_csv_string_tags_parsed(self):
        self.assertEqual(evaluate(inst(70.0, tags="owner=api;env=prod")), [])

    def test_ranked_by_savings(self):
        findings = evaluate_all([inst(12.0, cost=100), inst(1.0, cost=500)])
        self.assertGreater(findings[0].monthly_savings, findings[1].monthly_savings)


if __name__ == "__main__":
    unittest.main()
