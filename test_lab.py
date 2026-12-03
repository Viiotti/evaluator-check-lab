import json
import unittest
from pathlib import Path

from lab import grade


FIXTURES = json.loads((Path(__file__).parent / "fixtures" / "cases.json").read_text())
EXPECTED = {
    "identical": (True, True),
    "reversed-citations": (False, True),
    "wrong-decision": (False, False),
    "missing-citation": (False, False),
    "unexpected-citation": (False, False),
    "duplicate-citation": (False, False),
    "invalid-format": (False, False),
}


class GradeTests(unittest.TestCase):
    def test_fixed_scenarios(self):
        cases = {case["id"]: case for case in FIXTURES}
        self.assertEqual(set(cases), set(EXPECTED))
        for scenario_id, expected in EXPECTED.items():
            with self.subTest(scenario=scenario_id):
                case = cases[scenario_id]
                for policy, outcome in zip(("exact", "order_invariant"), expected):
                    result = grade(case["expected"], case["actual"], policy=policy)
                    self.assertEqual((result["passed"], isinstance(result["reason"], str)), (outcome, True))

    def test_reordered_ids_explain_order_contract_not_semantic_equivalence(self):
        case = next(c for c in FIXTURES if c["id"] == "reversed-citations")
        reason = grade(case["expected"], case["actual"], policy="order_invariant")["reason"].lower()
        self.assertTrue(any(word in reason for word in ("order", "ordem")))
        self.assertFalse(any(word in reason for word in ("semantic", "equivalent", "equivalente")))

    def test_invalid_input_on_either_side_fails_closed(self):
        valid = {"decision": "available", "citations": ["doc-a"]}
        invalid_values = [
            None,
            [],
            {"decision": "available"},
            {"decision": "available", "citations": ["doc-a"], "extra": True},
            {"decision": "available", "citations": ["doc-a", "doc-a"]},
        ]
        for policy in ("exact", "order_invariant"):
            for invalid in invalid_values:
                with self.subTest(policy=policy, invalid=invalid):
                    self.assertFalse(grade(invalid, valid, policy=policy)["passed"])
                    self.assertFalse(grade(valid, invalid, policy=policy)["passed"])


    def test_malformed_decision_types_do_not_raise(self):
        valid = {"decision": "available", "citations": ["doc-a"]}
        for malformed in ([], {}, None):
            actual = {**valid, "decision": malformed}
            self.assertFalse(grade(valid, actual, policy="exact")["passed"])

    def test_failure_reasons_identify_the_mismatch(self):
        cases = {case["id"]: case for case in FIXTURES}
        expectations = {
            "wrong-decision": "decision",
            "missing-citation": "missing",
            "unexpected-citation": "unexpected",
            "duplicate-citation": "duplicate",
            "invalid-format": "format",
        }
        for scenario_id, reason_word in expectations.items():
            with self.subTest(scenario=scenario_id):
                reason = grade(cases[scenario_id]["expected"], cases[scenario_id]["actual"],
                               policy="order_invariant")["reason"].lower()
                self.assertIn(reason_word, reason)

    def test_unknown_policy_fails_closed_explicitly(self):
        valid = {"decision": "available", "citations": ["doc-a"]}
        for policy in ("semantic", []):
            result = grade(valid, valid, policy=policy)
            self.assertFalse(result["passed"])
            self.assertIn("policy", result["reason"].lower())

    def test_only_contract_decisions_are_accepted(self):
        valid = {"decision": "available", "citations": ["doc-a"]}
        for decision in ("available", "withdrawn", "unconfirmed"):
            value = {**valid, "decision": decision}
            self.assertTrue(grade(value, value, policy="exact")["passed"])
        invalid = {**valid, "decision": "unknown"}
        self.assertFalse(grade(invalid, valid, policy="exact")["passed"])
        self.assertFalse(grade(valid, invalid, policy="order_invariant")["passed"])


if __name__ == "__main__":
    unittest.main()
