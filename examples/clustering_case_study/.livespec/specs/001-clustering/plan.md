# Plan: clustering

## Approach
Three stages inside `src/clustering.py`, each a small pure function:

1. Build the neighbor graph and compute connected components.
2. Recursively split infeasible components by removing the weakest member.
3. Merge compatible singletons.

Hard rules live in `src/rule_engine.py` as `evaluate_pair_rules` (per-pair) and
`validate_group` (per-group). Clustering NEVER inlines hard-rule checks.

## Modules & data flow
- `src/models.py` — `Member`, `GraphEdge`, `GroupingPolicy`, `Cluster`,
  `RuleEvaluation` dataclasses.
- `src/rule_engine.py` — `evaluate_pair_rules`, `validate_group`.
- `src/clustering.py` — `cluster_graph` (public) and private helpers
  `_connected_components`, `_split_infeasible`, `_merge_compatible_singletons`.

## Interfaces
| Function | Inputs | Outputs | REQ IDs |
|---|---|---|---|
| `cluster_graph(members, edges, policy)` | list, list, policy | list[Cluster] | REQ-001, REQ-002, REQ-003, REQ-004, REQ-005 |

## Dependencies
Standard library only.

## Rollout / migration
N/A — this example is greenfield within the LiveSpec repo.

## Risks & mitigations
- Recursion depth for large components: bounded by member count; acceptable
  for the demo; splitting already uses an explicit work queue, not recursion.
- Reason-code drift: constitution requires them sorted and deduplicated —
  reviewer persona verifies.
