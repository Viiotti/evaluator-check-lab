# Evaluator Check Lab

A small synthetic check of evaluator behavior; it tests the evaluator, not a model. The checker accepts only response objects with `decision` and `citations`, decisions `available`, `withdrawn`, or `unconfirmed`, and a list of nonempty string citation IDs.

## Run

```sh
python3 -m unittest discover -v
python3 lab.py
python3 lab.py --json
```

`python3 lab.py` prints each scenario. `--json` emits schema version 1 with fixed scenario expectations/results.

Observed excerpt for the `reversed-citations` case:

```text
reversed-citations: Same citations in reverse order
  expected: {"decision": "available", "citations": ["doc-a", "doc-b"]}
  actual:   {"decision": "available", "citations": ["doc-b", "doc-a"]}
  exact: FAIL — Citation order mismatch under exact policy.
  order_invariant: PASS — Pass: order is irrelevant under the declared order_invariant contract.
```

## What this shows

- `grade(expected, actual, *, policy)` supports `exact` (decision and citation IDs in the same order) and `order_invariant` (same decision and unique citation IDs, irrespective of order).
- `reversed-citations` passes under `order_invariant` and fails under `exact` — a false negative only if citation order has no meaning in the consuming contract.
- Both policies reject malformed input on either side, repeated IDs, missing or unexpected IDs, and decision mismatches; unknown policy names fail closed with an explicit policy error.

## What this does not show

- It does not establish semantic equivalence; order-invariant checking is not appropriate when order communicates priority or otherwise changes meaning.
- No model, judge, network, or external service is involved; fixtures are synthetic and self-contained.

## How it works

`lab.py` grades each scenario in `fixtures/cases.json` under both policies and reports the reason for each verdict. Reasons identify the specific failure category.

## License

- Code (`lab.py`, `test_lab.py`): Apache-2.0 — see [LICENSE](LICENSE).
- README, fixture data and recorded outputs: CC BY 4.0 — see [LICENSE-CONTENT.md](LICENSE-CONTENT.md).

Part of the practical uses on my GitHub profile: https://github.com/Viiotti#-practical-uses-run-locally
