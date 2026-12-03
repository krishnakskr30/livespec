# Migration Notes: strengthen-requires-solo

## Preconditions
- [x] `pytest -q` passes on current main (for REQ-001 through REQ-004 and REQ-005).
- [x] `livespec drift-check --scope specs` — expected to fail because of the
  seeded REQ-005 orphan; see the example README.

## Steps
- [ ] Move the `requires_solo` check to the top of `evaluate_pair_rules` in
  `src/rule_engine.py`. Add a `livespec: REQ-006` marker to the function
  docstring.
- [ ] Add `test_requires_solo_short_circuit` in `tests/test_clustering.py`
  asserting that a pair with `requires_solo=True` AND `region_id` mismatch
  returns `["REQUIRES_SOLO"]` (not `["REGION_MISMATCH"]`).
- [ ] Run `livespec sync strengthen-requires-solo` to merge REQ-006 into
  `spec.md`.
- [ ] Run `livespec drift-check --scope all` and confirm REQ-006 is now `ok`
  (the only remaining issue is the intentional REQ-005 orphan documented in
  the example README).

## Rollback
- Revert the sync commit; `spec.md` reverts to the pre-sync state.
- Revert the code and test commits.

## Data / infra changes (if any)
- None.
