# Spec: clustering

## Summary
Given a list of `Member` dataclasses, a list of `GraphEdge` similarity edges,
and a `GroupingPolicy`, produce a list of `Cluster` groupings that respect
every hard rule in `rule_engine.py` and carry explanatory reason codes.

## Non-goals
- Downstream optimization (the stage that follows clustering).
- Scoring the *quality* of the whole plan.
- Persistence.

## Requirements

<!-- REQ-001 -->
### REQ-001: cluster_graph returns clusters sorted by (confidence, size) descending
**Statement.** `cluster_graph(members, edges, policy)` MUST return a list of
`Cluster` objects sorted first by `confidence` descending, then by number of
members descending.

**Acceptance.** `pytest tests/test_clustering.py::test_clusters_sorted -q` passes.

<!-- REQ-002 -->
### REQ-002: Connected components define initial groupings
**Statement.** Two members land in the same initial component IFF there is a
path of `GraphEdge`s between them.

**Acceptance.** `pytest tests/test_clustering.py::test_connected_components -q` passes.

<!-- REQ-003 -->
### REQ-003: Infeasible groups are split by removing the weakest-connected member
**Statement.** When `validate_group(component, policy)` is False for a
multi-member component, clustering MUST remove the member with the lowest
mean edge score to the rest of the component and retry recursively.

**Acceptance.** `pytest tests/test_clustering.py::test_split_infeasible -q` passes.

<!-- REQ-004 -->
### REQ-004: requires_solo singleton gets full confidence
**Statement.** A cluster containing a single member MUST have `confidence = 1.0`
and reason code `SOLO_REQUIRED` IF that member's `requires_solo`
flag is True.

**Acceptance.** `pytest tests/test_clustering.py::test_requires_solo_singleton -q` passes.

<!-- REQ-005 -->
### REQ-005: Compatible singletons are merged
**Statement.** After initial clustering, singletons that share a `GraphEdge`
and satisfy `validate_group` when combined MUST be merged into a single
cluster whose `reason_codes` includes `SINGLETON_MERGED` and whose
`CLUSTER_SINGLETON` reason has been stripped.

**Acceptance.** `pytest tests/test_clustering.py::test_singleton_merge -q` passes.

## Open questions
- (none)
