# Evaluator Check Lab

A small synthetic check of evaluator behavior; it tests the evaluator, not a model. The checker accepts only response objects with exactly `decision` and `citations`, decisions `available`, `withdrawn`, or `unconfirmed`, and a list of nonempty string citation IDs.

## Run

```sh
python3 -m unittest discover -v
python3 lab.py
python3 lab.py --json
```

`grade(expected, actual, *, policy)` supports `exact` (decision and citation IDs in the same order) and `order_invariant` (same decision and unique citation IDs, irrespective of order). Both reject malformed input on either side, repeated IDs, missing/unexpected IDs, and decision mismatches. Unknown policy names fail closed with an explicit policy error. Failure reasons identify the specific failure category.

The `reversed-citations` synthetic case fails under `exact` but passes under `order_invariant`: this is a false negative only if citation order has no meaning in the consuming contract. The controls demonstrate that missing, unexpected, duplicate, malformed, or wrong-decision responses still fail under both policies. Order-invariant checking is not appropriate when order communicates priority or otherwise changes meaning; it does not establish semantic equivalence.

`python3 lab.py --json` emits schema version 1 with fixed scenario expectations/results. Fixture content is synthetic and self-contained; no network or model calls are used.
