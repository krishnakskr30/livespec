# Delta Spec: strengthen-requires-solo

## ADD REQ-006: evaluate_pair_rules short-circuits on requires_solo
**Statement.** `evaluate_pair_rules(a, b, policy)` MUST return
`RuleEvaluation(False, ["REQUIRES_SOLO"])` as its FIRST rejection check
whenever `a.requires_solo` or `b.requires_solo` is True, before any other
rule is evaluated (region, category, schedule, size, etc.).

**Acceptance.** `pytest tests/test_clustering.py::test_requires_solo_short_circuit -q`
passes.

**Notes.** This makes the reason code deterministic even when the pair also
violates other rules (e.g. region mismatch AND requires_solo). Downstream
review tools rely on `REQUIRES_SOLO` appearing whenever it is applicable.
