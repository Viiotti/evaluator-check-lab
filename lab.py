import argparse
import json
from pathlib import Path


DECISIONS = {"available", "withdrawn", "unconfirmed"}
POLICIES = {"exact", "order_invariant"}
FIXTURE_PATH = Path(__file__).parent / "fixtures" / "cases.json"


def _valid(value):
    return (
        isinstance(value, dict)
        and set(value) == {"decision", "citations"}
        and isinstance(value["decision"], str)
        and value["decision"] in DECISIONS
        and isinstance(value["citations"], list)
        and all(isinstance(item, str) and item.strip() for item in value["citations"])
    )


def grade(expected, actual, *, policy):
    def fail(reason):
        return {"passed": False, "reason": reason}

    if not isinstance(policy, str) or policy not in POLICIES:
        return fail(f"Unknown policy: {policy!r}.")
    if not _valid(expected):
        return fail("Invalid expected response format.")
    if not _valid(actual):
        return fail("Invalid actual response format.")
    if expected["decision"] != actual["decision"]:
        return fail("Decision mismatch.")
    if len(expected["citations"]) != len(set(expected["citations"])):
        return fail("Duplicate citation ID in expected response.")
    if len(actual["citations"]) != len(set(actual["citations"])):
        return fail("Duplicate citation ID in actual response.")

    expected_ids, actual_ids = set(expected["citations"]), set(actual["citations"])
    if expected_ids - actual_ids:
        return fail("Missing citation ID.")
    if actual_ids - expected_ids:
        return fail("Unexpected citation ID.")
    if policy == "exact" and expected["citations"] != actual["citations"]:
        return fail("Citation order mismatch under exact policy.")
    if policy == "order_invariant" and expected["citations"] != actual["citations"]:
        return {"passed": True, "reason": "Pass: order is irrelevant under the declared order_invariant contract."}
    return {"passed": True, "reason": "Pass: response matches the contract."}


def scenarios():
    cases = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return [
        {
            **case,
            "exact": grade(case["expected"], case["actual"], policy="exact"),
            "order_invariant": grade(case["expected"], case["actual"], policy="order_invariant"),
        }
        for case in cases
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="emit deterministic schema-v1 JSON")
    args = parser.parse_args()
    cases = scenarios()
    if args.json:
        print(json.dumps({"schema_version": 1, "lab": "evaluator-check-lab", "scenarios": cases}, indent=2, ensure_ascii=False))
        return
    for case in cases:
        print(f"{case['id']}: {case['question']}")
        print(f"  expected: {json.dumps(case['expected'], ensure_ascii=False)}")
        print(f"  actual:   {json.dumps(case['actual'], ensure_ascii=False)}")
        for policy in ("exact", "order_invariant"):
            result = case[policy]
            print(f"  {policy}: {'PASS' if result['passed'] else 'FAIL'} — {result['reason']}")


if __name__ == "__main__":
    main()
