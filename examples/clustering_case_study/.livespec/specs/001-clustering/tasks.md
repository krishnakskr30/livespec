# Tasks: clustering

- [x] **T-001** — Author `src/models.py` with `Member`, `GraphEdge`, `GroupingPolicy`, `Cluster`, `RuleEvaluation` dataclasses.
- [x] **T-002** — Author `src/rule_engine.py` with `evaluate_pair_rules` and `validate_group`.
- [x] **T-003** — Implement `cluster_graph` sorting (REQ-001) with `livespec: REQ-001` marker.
- [x] **T-004** — Implement `_connected_components` (REQ-002) with `livespec: REQ-002` marker.
- [x] **T-005** — Implement infeasibility splitting (REQ-003) with `livespec: REQ-003` marker.
- [x] **T-006** — Implement requires-solo singleton confidence (REQ-004) with `livespec: REQ-004` marker.
- [ ] **T-007** — Implement compatible-singleton merging (REQ-005) with `livespec: REQ-005` marker.
- [x] **T-008** — Add tests in `tests/test_clustering.py` for every REQ.
- [ ] **T-009** — Run `livespec drift-check --scope specs` and confirm exit 0.

## Definition of done
- All tasks above are checked.
- `pytest -q` is green (including the REQ-005 test — the code works, the
  marker is intentionally missing to demonstrate drift detection).
- `livespec drift-check --scope specs` exits 0.

> **Note.** T-007 and T-009 are intentionally left unchecked in this example
> to seed the drift condition described in `README.md`. In a real project this
> would be a real bug caught by CI, not a demo.
